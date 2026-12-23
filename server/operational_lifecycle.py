"""HR-only operational lifecycle; explicit, atomic department transfer and contract records."""
from datetime import date, timedelta
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, field_validator, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause, leave_today
from personnel_review_workflows import Body, employee, now, pending
from payroll_attendance_reviews import Dated, duplicate
from followup_review_workflows import leave_parent

base='/api/personnel-reviews'

def staff(c,eid):
    employee(c,eid,True)
    return c.execute('SELECT id,role,department,designation FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(eid,)).fetchone()








class Remote(Dated):
    work_day:date
    work_location:str=Field(min_length=1,max_length=191)
    reason:str=Field(min_length=1,max_length=1000)
class RemoteDecision(Body):
    review_status:Literal['Approved','Rejected','Cancelled']
@app.get(base+'/remote-work/{eid}')
def remote_work(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,work_day,work_location,reason,review_status,reviewer_id,reviewed_at FROM attendance_remote_work_reviews WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/remote-work/{eid}',status_code=201)
def create_remote(eid:int,body:Remote,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        duplicate(c,"SELECT id FROM attendance_remote_work_reviews WHERE employee_id=? AND work_day=? AND review_status IN ('Pending','Approved')",(eid,str(body.work_day)))
        rid=c.execute('INSERT INTO attendance_remote_work_reviews(employee_id,work_day,work_location,reason,review_status) VALUES(?,?,?,?,?)',(eid,str(body.work_day),body.work_location,body.reason,'Pending')).lastrowid
        audit(c,user['id'],'remote_work.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/remote-work/{eid}/{rid}')
def decide_remote(eid:int,rid:int,body:RemoteDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        pending(c.execute('SELECT review_status FROM attendance_remote_work_reviews WHERE employee_id=? AND id=?'+lock_clause(DB_ENGINE),(eid,rid)).fetchone(),'review_status','Pending')
        c.execute('UPDATE attendance_remote_work_reviews SET review_status=?,reviewer_id=?,reviewed_at=? WHERE employee_id=? AND id=?',(body.review_status,user['id'],now(),eid,rid))
        audit(c,user['id'],'remote_work.finalized',f'{eid}:{rid}',body.review_status);return {'id':rid}

class LeaveDocument(Body):
    document_type:str=Field(min_length=1,max_length=80)
    secure_document_reference:str=Field(min_length=1,max_length=191)
class LeaveDocumentDecision(Body):
    verification_status:Literal['Verified','Rejected','Cancelled']
@app.get(base+'/leave-document-parents')
def leave_document_parents(search:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    term='%'+search+'%'
    with db() as c:
        return rows(c.execute('''SELECT l.id,e.name,l.start_date AS code FROM leave_requests l JOIN employees e ON e.id=l.employee_id WHERE e.account_deleted_at IS NULL AND (e.name LIKE ? OR e.code LIKE ?) ORDER BY l.id DESC LIMIT 101 OFFSET ?''',(term,term,offset)))
@app.get(base+'/leave-documents/{p}')
def leave_documents(p:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        leave_parent(c,p)
        return rows(c.execute('SELECT id,document_type,secure_document_reference,verification_status,reviewed_by,reviewed_at FROM leave_supporting_document_reviews WHERE leave_request_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(p,offset)))
@app.post(base+'/leave-documents/{p}',status_code=201)
def create_leave_document(p:int,body:LeaveDocument,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);leave_parent(c,p,True)
        duplicate(c,"SELECT id FROM leave_supporting_document_reviews WHERE leave_request_id=? AND LOWER(document_type)=LOWER(?) AND LOWER(secure_document_reference)=LOWER(?) AND verification_status IN ('Pending','Verified')",(p,body.document_type,body.secure_document_reference))
        rid=c.execute('INSERT INTO leave_supporting_document_reviews(leave_request_id,document_type,secure_document_reference,verification_status) VALUES(?,?,?,?)',(p,body.document_type,body.secure_document_reference,'Pending')).lastrowid
        audit(c,user['id'],'leave_document.created',f'{p}:{rid}');return {'id':rid}
@app.put(base+'/leave-documents/{p}/{rid}')
def decide_leave_document(p:int,rid:int,body:LeaveDocumentDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);leave_parent(c,p,True)
        pending(c.execute('SELECT verification_status FROM leave_supporting_document_reviews WHERE leave_request_id=? AND id=?'+lock_clause(DB_ENGINE),(p,rid)).fetchone(),'verification_status','Pending')
        c.execute('UPDATE leave_supporting_document_reviews SET verification_status=?,reviewed_by=?,reviewed_at=? WHERE leave_request_id=? AND id=?',(body.verification_status,user['id'],now(),p,rid))
        audit(c,user['id'],'leave_document.finalized',f'{p}:{rid}',body.verification_status);return {'id':rid}


@app.on_event("startup")
def initialize_operational_lifecycle():
    if DB_ENGINE != "sqlite": return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS attendance_remote_work_reviews (
id INTEGER PRIMARY KEY,
 employee_id BIGINT NOT NULL,
 work_day DATE NOT NULL,
 work_location VARCHAR(191) NOT NULL DEFAULT 'Remote',
 reason VARCHAR(1000) NOT NULL DEFAULT '',
 review_status VARCHAR(24) NOT NULL DEFAULT 'Pending',
 reviewer_id BIGINT NULL,
 reviewed_at TEXT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (employee_id) REFERENCES employees(id),
 FOREIGN KEY (reviewer_id) REFERENCES employees(id)
);
CREATE TABLE IF NOT EXISTS leave_supporting_document_reviews (
  id INTEGER PRIMARY KEY,
  leave_request_id BIGINT NOT NULL,
  document_type VARCHAR(80) NOT NULL,
  secure_document_reference VARCHAR(191) NOT NULL,
  verification_status VARCHAR(24) NOT NULL DEFAULT 'Pending',
  reviewed_by BIGINT NULL,
  reviewed_at TEXT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (leave_request_id) REFERENCES leave_requests(id),
  FOREIGN KEY (reviewed_by) REFERENCES employees(id)
);
''')
