"""Employee shift requests and HR publication markers; no historical roster edits."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field
from main import app, db, DB_ENGINE, current_user, require_hr, rows, audit
from personnel_review_workflows import Body, now, pending
from leave_rules import write_lock, lock_clause
from enterprise import check_shift_assignment

BASE='/api/shift-operations'
class Change(Body):
    effective_on:date
    requested_shift_id:int=Field(gt=0,strict=True)
    reason:str=Field(min_length=3,max_length=1000)
class Decision(Body):
    status:Literal['Approved','Rejected','Cancelled']
    note:str=Field(min_length=3,max_length=500)
class Publication(Body):
    shift_id:int=Field(gt=0,strict=True)
    roster_day:date
    location_code:str=Field(default='',max_length=100)
class PublicationDecision(Body):
    status:Literal['Published','Cancelled']
    note:str=Field(min_length=3,max_length=500)

def future(day):
    if day<=date.today():raise HTTPException(422,'Only future roster dates are eligible')
def active_employee(c,eid):
    r=c.execute('SELECT id,account_active,account_deleted_at FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(eid,)).fetchone()
    if not r or not r['account_active'] or r['account_deleted_at']:raise HTTPException(409,'Employee account is unavailable')
def shift(c,sid):
    r=c.execute('SELECT id FROM shifts WHERE id=?'+lock_clause(DB_ENGINE),(sid,)).fetchone()
    if not r:raise HTTPException(404,'Shift template not found')
def assigned(c,eid,day):
    return c.execute('SELECT id,shift_id FROM shift_assignments WHERE employee_id=? AND work_day=?'+lock_clause(DB_ENGINE),(eid,str(day))).fetchone()

@app.get(BASE+'/changes')
def changes(offset:int=Query(0,ge=0),user=Depends(current_user)):
    where='' if user['role']=='admin' else ' WHERE r.employee_id=?'
    params=() if user['role']=='admin' else (user['id'],)
    with db() as c:return rows(c.execute('SELECT r.id,r.employee_id,e.name AS employee_name,r.current_shift_id,s.name AS current_shift,r.requested_shift_id,t.name AS requested_shift,r.effective_on,r.reason,r.status,r.reviewer_id,r.reviewed_at,r.created_at FROM attendance_shift_change_requests r JOIN employees e ON e.id=r.employee_id JOIN shifts s ON s.id=r.current_shift_id JOIN shifts t ON t.id=r.requested_shift_id'+where+' ORDER BY r.id DESC LIMIT 101 OFFSET ?',params+(offset,)))

@app.post(BASE+'/changes',status_code=201)
def create_change(body:Change,user=Depends(current_user)):
    future(body.effective_on);eid=user['id']
    with db() as c:
        write_lock(c,DB_ENGINE);active_employee(c,eid);a=assigned(c,eid,body.effective_on)
        if not a:raise HTTPException(409,'No existing shift for that date')
        if a['shift_id']==body.requested_shift_id:raise HTTPException(422,'Requested shift must be different')
        shift(c,body.requested_shift_id)
        check_shift_assignment(c,eid,body.requested_shift_id,body.effective_on,a['id'])
        if c.execute("SELECT id FROM attendance_shift_change_requests WHERE employee_id=? AND effective_on=? AND status='Pending'"+lock_clause(DB_ENGINE),(eid,str(body.effective_on))).fetchone():raise HTTPException(409,'Pending change already exists for this date')
        rid=c.execute('INSERT INTO attendance_shift_change_requests(employee_id,current_shift_id,requested_shift_id,effective_on,reason) VALUES(?,?,?,?,?)',(eid,a['shift_id'],body.requested_shift_id,str(body.effective_on),body.reason)).lastrowid
        audit(c,eid,'phase40.shift.requested',str(rid));return {'id':rid}

@app.patch(BASE+'/changes/{rid}')
def decide_change(rid:int,body:Decision,user=Depends(current_user)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        hint=c.execute('SELECT employee_id FROM attendance_shift_change_requests WHERE id=?',(rid,)).fetchone()
        if not hint:raise HTTPException(404,'Request not found')
        eid=hint['employee_id']
        if body.status=='Cancelled':
            if user['id']!=eid:raise HTTPException(403,'Only requester may cancel')
        elif user['role']!='admin' or user['id']==eid:raise HTTPException(403,'Independent HR decision required')
        # Serialize requests and approvals for the same employee.
        if body.status=='Approved':active_employee(c,eid)
        else:c.execute('SELECT id FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(eid,)).fetchone()
        r=c.execute('SELECT * FROM attendance_shift_change_requests WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone();pending(r,'status','Pending')
        if body.status=='Approved':
            day=date.fromisoformat(str(r['effective_on']));future(day);a=assigned(c,eid,day)
            if not a or a['shift_id']!=r['current_shift_id']:raise HTTPException(409,'Original roster changed; cancel or reject and submit a new request')
            shift(c,r['requested_shift_id']);check_shift_assignment(c,eid,r['requested_shift_id'],day,a['id'])
            c.execute('UPDATE shift_assignments SET shift_id=? WHERE id=? AND employee_id=? AND shift_id=?',(r['requested_shift_id'],a['id'],eid,r['current_shift_id']))
        c.execute('UPDATE attendance_shift_change_requests SET status=?,reviewer_id=?,reviewed_at=? WHERE id=?',(body.status,user['id'],now(),rid))
        audit(c,user['id'],'phase40.shift.'+body.status.lower(),str(rid),body.note);return {'id':rid}

@app.get(BASE+'/publications')
def publications(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute('SELECT p.id,p.shift_id,s.name AS shift_name,p.roster_day,p.location_code,p.publication_status,p.prepared_by,p.approved_by,p.approved_at,p.created_at FROM attendance_roster_publications p JOIN shifts s ON s.id=p.shift_id ORDER BY p.id DESC LIMIT 101 OFFSET ?',(offset,)))

def has_roster(c,sid,day):
    if not c.execute('SELECT id FROM shift_assignments WHERE shift_id=? AND work_day=? LIMIT 1'+lock_clause(DB_ENGINE),(sid,str(day))).fetchone():raise HTTPException(409,'No assignments for this shift and date')

@app.post(BASE+'/publications',status_code=201)
def create_publication(body:Publication,user=Depends(require_hr)):
    future(body.roster_day)
    with db() as c:
        write_lock(c,DB_ENGINE);shift(c,body.shift_id);has_roster(c,body.shift_id,body.roster_day)
        if c.execute("SELECT id FROM attendance_roster_publications WHERE shift_id=? AND roster_day=? AND publication_status IN ('Draft','Published')"+lock_clause(DB_ENGINE),(body.shift_id,str(body.roster_day))).fetchone():raise HTTPException(409,'A draft or published marker already exists for this shift and day')
        rid=c.execute('INSERT INTO attendance_roster_publications(shift_id,roster_day,location_code,prepared_by) VALUES(?,?,?,?)',(body.shift_id,str(body.roster_day),body.location_code,user['id'])).lastrowid
        audit(c,user['id'],'phase40.roster.draft',str(rid));return {'id':rid}

@app.patch(BASE+'/publications/{rid}')
def decide_publication(rid:int,body:PublicationDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        hint=c.execute('SELECT shift_id FROM attendance_roster_publications WHERE id=?',(rid,)).fetchone()
        if not hint:raise HTTPException(404,'Publication not found')
        shift(c,hint['shift_id'])
        r=c.execute('SELECT * FROM attendance_roster_publications WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone();pending(r,'publication_status','Draft')
        if body.status=='Published':
            if user['id']==r['prepared_by']:raise HTTPException(403,'Independent HR publication decision required')
            future(date.fromisoformat(str(r['roster_day'])));has_roster(c,r['shift_id'],r['roster_day'])
        elif user['id']!=r['prepared_by']:raise HTTPException(403,'Only preparer may cancel draft')
        c.execute('UPDATE attendance_roster_publications SET publication_status=?,approved_by=?,approved_at=? WHERE id=?',(body.status,user['id'],now(),rid))
        audit(c,user['id'],'phase40.roster.'+body.status.lower(),str(rid),body.note);return {'id':rid}

@app.on_event('startup')
def init_phase40():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS attendance_shift_change_requests(id INTEGER PRIMARY KEY,employee_id BIGINT NOT NULL REFERENCES employees(id),current_shift_id BIGINT NOT NULL REFERENCES shifts(id),requested_shift_id BIGINT NOT NULL REFERENCES shifts(id),effective_on DATE NOT NULL,reason VARCHAR(1000) NOT NULL,status VARCHAR(24) NOT NULL DEFAULT 'Pending',reviewer_id BIGINT REFERENCES employees(id),reviewed_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS attendance_roster_publications(id INTEGER PRIMARY KEY,shift_id BIGINT NOT NULL REFERENCES shifts(id),roster_day DATE NOT NULL,location_code VARCHAR(100) NOT NULL DEFAULT '',publication_status VARCHAR(24) NOT NULL DEFAULT 'Draft',prepared_by BIGINT NOT NULL REFERENCES employees(id),approved_by BIGINT REFERENCES employees(id),approved_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
