"""Phase 31: HR attendance break and roster proposal evidence; no schedule/payroll mutation."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from personnel_review_workflows import Body, employee, pending, now
from payroll_attendance_reviews import Dated, duplicate, past_day
from attendance_evidence_reviews import linked, independent
from leave_rules import write_lock, lock_clause

base='/api/personnel-reviews'
class BreakCase(Body):
    attendance_id:int=Field(gt=0,strict=True)
    start_time:str=Field(pattern=r'^(?:[01][0-9]|2[0-3]):[0-5][0-9]$')
    end_time:str=Field(pattern=r'^(?:[01][0-9]|2[0-3]):[0-5][0-9]$')
    break_category:Literal['Rest','Meal','Other']
    @model_validator(mode='after')
    def validate_interval(self):
        if self.end_time<=self.start_time:raise ValueError('End must be after start on the same work day')
        return self
class Decision(Body):
    review_status:Literal['Approved','Rejected','Cancelled']




@app.get(base+'/break-reviews/{eid}')
def breaks(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,attendance_id,break_start,break_end,break_category,entry_source,recorded_by,review_status,created_at FROM attendance_break_logs WHERE employee_id=? ORDER BY break_start DESC,id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/break-reviews/{eid}',status_code=201)
def create_break(eid:int,body:BreakCase,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True);a=linked(c,eid,body.attendance_id)
        day=date.fromisoformat(str(a['day']));past_day(c,day)
        start=f'{day} {body.start_time}:00';end=f'{day} {body.end_time}:00'
        duplicate(c,"SELECT id FROM attendance_break_logs WHERE employee_id=? AND review_status IN ('Pending','Approved') AND break_start<? AND (break_end IS NULL OR break_end>?)",(eid,end,start))
        rid=c.execute('INSERT INTO attendance_break_logs(employee_id,attendance_id,break_start,break_end,break_category,entry_source,recorded_by) VALUES(?,?,?,?,?,?,?)',(eid,body.attendance_id,start,end,body.break_category,'Manual',user['id'])).lastrowid
        audit(c,user['id'],'phase31.break.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/break-reviews/{eid}/{rid}')
def decide_break(eid:int,rid:int,body:Decision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=c.execute('SELECT attendance_id,recorded_by,review_status FROM attendance_break_logs WHERE id=? AND employee_id=?'+lock_clause(DB_ENGINE),(rid,eid)).fetchone();pending(r,'review_status','Pending')
        if body.review_status!='Cancelled':independent(user,eid,r['recorded_by']);linked(c,eid,r['attendance_id'])
        c.execute('UPDATE attendance_break_logs SET review_status=? WHERE id=? AND employee_id=?',(body.review_status,rid,eid))
        audit(c,user['id'],'phase31.break.finalized',f'{eid}:{rid}',body.review_status);return {'id':rid}


@app.on_event('startup')
def initialize_phase31():
    if DB_ENGINE!='sqlite':return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS attendance_break_logs(id INTEGER PRIMARY KEY,employee_id BIGINT NOT NULL REFERENCES employees(id),attendance_id BIGINT REFERENCES attendance(id),break_start TEXT NOT NULL,break_end TEXT,break_category VARCHAR(30) NOT NULL DEFAULT 'Rest',entry_source VARCHAR(30) NOT NULL DEFAULT 'Manual',recorded_by BIGINT NOT NULL REFERENCES employees(id),review_status VARCHAR(24) NOT NULL DEFAULT 'Pending',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,CHECK(break_end IS NULL OR break_end>=break_start));
''')
