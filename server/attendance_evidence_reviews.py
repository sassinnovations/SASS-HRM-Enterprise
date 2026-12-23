"""Phase 30: attendance evidence review only; never rewrites time records or payroll."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause
from personnel_review_workflows import Body, employee, pending, now
from payroll_attendance_reviews import Dated, duplicate, past_day

base='/api/personnel-reviews'
class Linked(Body):
    attendance_id:int=Field(gt=0,strict=True)
class ExceptionCase(Linked):
    case_type:Literal['Missing time','Late arrival','Early departure','Incorrect status','Other']
    review_note:str=Field(min_length=1,max_length=1000)
class ExceptionDecision(Body):
    status:Literal['Resolved','Dismissed']
    review_note:str=Field(min_length=1,max_length=1000)
class LocationCase(Linked):
    site_code:str=Field(min_length=1,max_length=80)
    exception_reason:str=Field(min_length=1,max_length=600)
class LocationDecision(Body):
    review_status:Literal['Approved','Rejected','Cancelled']

def linked(c,eid,aid):
    r=c.execute('SELECT id,day FROM attendance WHERE id=? AND employee_id=?'+lock_clause(DB_ENGINE),(aid,eid)).fetchone()
    if not r:raise HTTPException(422,'Attendance record not found for employee')
    return r

def independent(user,eid,requester=None):
    if user['id'] in (eid,requester):raise HTTPException(403,'An independent HR reviewer is required')

@app.get(base+'/attendance-evidence-parents/{eid}')
def attendance_parents(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,day AS name,status AS code FROM attendance WHERE employee_id=? ORDER BY day DESC,id DESC LIMIT 101 OFFSET ?',(eid,offset)))

@app.get(base+'/attendance-exceptions/{eid}')
def list_exceptions(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT r.id,r.attendance_id,a.day,r.case_type,r.status,r.review_note,r.reviewer_id,r.resolved_at,r.opened_at FROM attendance_exception_reviews r JOIN attendance a ON a.id=r.attendance_id WHERE a.employee_id=? ORDER BY r.id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/attendance-exceptions/{eid}',status_code=201)
def create_exception(eid:int,body:ExceptionCase,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True);linked(c,eid,body.attendance_id)
        duplicate(c,"SELECT id FROM attendance_exception_reviews WHERE attendance_id=? AND case_type=? AND status='Open'",(body.attendance_id,body.case_type))
        rid=c.execute('INSERT INTO attendance_exception_reviews(attendance_id,case_type,review_note) VALUES(?,?,?)',(body.attendance_id,body.case_type,body.review_note)).lastrowid
        audit(c,user['id'],'phase30.exception.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/attendance-exceptions/{eid}/{rid}')
def decide_exception(eid:int,rid:int,body:ExceptionDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=c.execute('SELECT r.status FROM attendance_exception_reviews r JOIN attendance a ON a.id=r.attendance_id WHERE r.id=? AND a.employee_id=?'+lock_clause(DB_ENGINE),(rid,eid)).fetchone();pending(r,'status','Open');independent(user,eid)
        c.execute('UPDATE attendance_exception_reviews SET status=?,review_note=?,reviewer_id=?,resolved_at=? WHERE id=?',(body.status,body.review_note,user['id'],now(),rid))
        audit(c,user['id'],'phase30.exception.finalized',f'{eid}:{rid}',body.status);return {'id':rid}

@app.get(base+'/location-exceptions/{eid}')
def list_locations(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT r.id,r.attendance_id,a.day,r.site_code,r.exception_reason,r.review_status,r.requested_by,r.reviewed_by,r.created_at FROM attendance_location_exception_reviews r LEFT JOIN attendance a ON a.id=r.attendance_id AND a.employee_id=r.employee_id WHERE r.employee_id=? ORDER BY r.id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/location-exceptions/{eid}',status_code=201)
def create_location(eid:int,body:LocationCase,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True);linked(c,eid,body.attendance_id)
        duplicate(c,"SELECT id FROM attendance_location_exception_reviews WHERE employee_id=? AND attendance_id=? AND review_status='Pending'",(eid,body.attendance_id))
        rid=c.execute('INSERT INTO attendance_location_exception_reviews(employee_id,attendance_id,site_code,exception_reason,requested_by) VALUES(?,?,?,?,?)',(eid,body.attendance_id,body.site_code,body.exception_reason,user['id'])).lastrowid
        audit(c,user['id'],'phase30.location.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/location-exceptions/{eid}/{rid}')
def decide_location(eid:int,rid:int,body:LocationDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=c.execute('SELECT attendance_id,review_status,requested_by FROM attendance_location_exception_reviews WHERE id=? AND employee_id=?'+lock_clause(DB_ENGINE),(rid,eid)).fetchone();pending(r,'review_status','Pending')
        if body.review_status!='Cancelled':independent(user,eid,r['requested_by']);linked(c,eid,r['attendance_id'])
        c.execute('UPDATE attendance_location_exception_reviews SET review_status=?,reviewed_by=? WHERE id=? AND employee_id=?',(body.review_status,user['id'],rid,eid))
        audit(c,user['id'],'phase30.location.finalized',f'{eid}:{rid}',body.review_status);return {'id':rid}


@app.on_event('startup')
def initialize_phase30():
    if DB_ENGINE!='sqlite':return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS attendance_exception_reviews(id INTEGER PRIMARY KEY,attendance_id BIGINT NOT NULL REFERENCES attendance(id),case_type VARCHAR(64) NOT NULL,status VARCHAR(24) NOT NULL DEFAULT 'Open',review_note VARCHAR(1000) NOT NULL DEFAULT '',reviewer_id BIGINT REFERENCES employees(id),resolved_at TEXT,opened_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS attendance_location_exception_reviews(id INTEGER PRIMARY KEY,attendance_id BIGINT REFERENCES attendance(id) ON DELETE SET NULL,employee_id BIGINT NOT NULL REFERENCES employees(id),site_code VARCHAR(80) NOT NULL DEFAULT '',exception_reason VARCHAR(600) NOT NULL,review_status VARCHAR(24) NOT NULL DEFAULT 'Pending',requested_by BIGINT NOT NULL REFERENCES employees(id),reviewed_by BIGINT REFERENCES employees(id),created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
