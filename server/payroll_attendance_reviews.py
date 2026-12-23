"""HR-only attendance and payroll evidence reviews; no automatic payroll mutations."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, field_validator, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause, leave_today
from personnel_review_workflows import Body, employee, now, pending

base='/api/personnel-reviews'
class Dated(Body):
    @field_validator('*')
    @classmethod
    def date_range(cls,v):
        if isinstance(v,date) and v.year<1000: raise ValueError('Invalid date year')
        return v
class Overtime(Dated):
    work_day:date
    minutes_requested:int=Field(ge=1,le=1440,strict=True)
    reason:str=Field(min_length=1,max_length=1000)
class OvertimeDecision(Body):
    status:Literal['Approved','Rejected','Cancelled']
    review_note:str=Field(min_length=1,max_length=500)

def past_day(c,day):
    if day>leave_today(c): raise HTTPException(422,'Work day cannot be in the future')
def duplicate(c,sql,params):
    if c.execute(sql+lock_clause(DB_ENGINE),params).fetchone(): raise HTTPException(409,'An unresolved record already exists for this period')

@app.get(base+'/overtime/{eid}')
def list_overtime(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,work_day,minutes_requested,reason,status,reviewed_by,reviewed_at,review_note FROM attendance_overtime_requests WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/overtime/{eid}',status_code=201)
def create_overtime(eid:int,body:Overtime,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        past_day(c,body.work_day)
        duplicate(c,"SELECT id FROM attendance_overtime_requests WHERE employee_id=? AND work_day=? AND status='Pending'",(eid,str(body.work_day)))
        rid=c.execute('INSERT INTO attendance_overtime_requests(employee_id,work_day,minutes_requested,reason) VALUES(?,?,?,?)',(eid,str(body.work_day),body.minutes_requested,body.reason)).lastrowid
        audit(c,user['id'],'review.overtime.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/overtime/{eid}/{rid}')
def decide_overtime(eid:int,rid:int,body:OvertimeDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        old=c.execute('SELECT status FROM attendance_overtime_requests WHERE id=? AND employee_id=?'+lock_clause(DB_ENGINE),(rid,eid)).fetchone()
        pending(old,'status','Pending')
        # Finalize evidence only.
        c.execute('UPDATE attendance_overtime_requests SET status=?,review_note=?,reviewed_by=?,reviewed_at=? WHERE id=? AND employee_id=?',(body.status,body.review_note,user['id'],now(),rid,eid))
        audit(c,user['id'],'review.overtime.finalized',f'{eid}:{rid}',body.status);return {'id':rid}





@app.on_event('startup')
def init_review_schema():
    if DB_ENGINE!='sqlite':return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS attendance_overtime_requests (
 id INTEGER PRIMARY KEY,
 employee_id BIGINT NOT NULL,
 work_day DATE NOT NULL,
 minutes_requested INT NOT NULL CHECK (minutes_requested > 0 AND minutes_requested <= 1440),
 reason VARCHAR(1000) NOT NULL,
 status VARCHAR(24) NOT NULL DEFAULT 'Pending',
 requested_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 reviewed_by BIGINT NULL,
 reviewed_at TEXT NULL,
 review_note VARCHAR(500) NOT NULL DEFAULT '',
 FOREIGN KEY (employee_id) REFERENCES employees(id),
 FOREIGN KEY (reviewed_by) REFERENCES employees(id)
);
''')
