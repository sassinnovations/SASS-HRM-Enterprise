"""Phase 36: personal due-report plans and accountable schema remediation tasks.
No mail, background worker, arbitrary SQL, or schema modifications are performed.
"""
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, field_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause
from personnel_review_workflows import Body, now

base='/api/report-schedule'
fix='/api/database-remediation'
class Action(Body):
    finding_id:int=Field(gt=0)
    action_title:str=Field(min_length=3,max_length=191)
    due_date:date
    @field_validator('due_date')
    @classmethod
    def future_due(cls,v):
        if v<datetime.now(timezone.utc).date() or v.year>9998:raise ValueError('Due date must be today or later')
        return v
class Decision(Body):
    resolution_status:Literal['resolved','waived']
    note:str=Field(min_length=3,max_length=600)




@app.get(fix+'/findings')
def findings(offset:int=Query(0,ge=0),run_id:int|None=Query(None,gt=0),user=Depends(require_hr)):
    with db() as c:
        if run_id is None:
            return rows(c.execute('SELECT id,run_id,finding_type,object_name,checked_at FROM database_verification_findings ORDER BY id DESC LIMIT 101 OFFSET ?',(offset,)))
        return rows(c.execute('SELECT id,run_id,finding_type,object_name,checked_at FROM database_verification_findings WHERE run_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(run_id,offset)))
@app.get(fix+'/actions')
def actions(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute('''SELECT a.id,a.finding_id,a.owner_id,a.action_title,a.due_date,a.resolution_status,a.resolved_at,f.object_name,f.finding_type,e.name AS owner_name FROM database_finding_remediation_actions a LEFT JOIN database_verification_findings f ON f.id=a.finding_id LEFT JOIN employees e ON e.id=a.owner_id ORDER BY a.id DESC LIMIT 101 OFFSET ?''',(offset,)))
@app.post(fix+'/actions',status_code=201)
def create_action(body:Action,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        if not c.execute('SELECT id FROM database_verification_findings WHERE id=?'+lock_clause(DB_ENGINE),(body.finding_id,)).fetchone():raise HTTPException(404,'Finding not found')
        if c.execute("SELECT id FROM database_finding_remediation_actions WHERE finding_id=? AND resolution_status='open'"+lock_clause(DB_ENGINE),(body.finding_id,)).fetchone():raise HTTPException(409,'This finding already has an open action')
        aid=c.execute('INSERT INTO database_finding_remediation_actions(finding_id,owner_id,action_title,due_date,resolution_status) VALUES(?,?,?,?,?)',(body.finding_id,user['id'],body.action_title,body.due_date.isoformat(),'open')).lastrowid
        audit(c,user['id'],'phase36.remediation.created',str(aid),str(body.finding_id));return {'id':aid}
@app.patch(fix+'/actions/{aid}')
def decide_action(aid:int,body:Decision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        r=c.execute('SELECT id,owner_id,resolution_status FROM database_finding_remediation_actions WHERE id=?'+lock_clause(DB_ENGINE),(aid,)).fetchone()
        if not r:raise HTTPException(404,'Action not found')
        if r['owner_id']!=user['id']:raise HTTPException(403,'Only the assigned HR owner can finalize this action')
        if r['resolution_status']!='open':raise HTTPException(409,'Action already finalized')
        c.execute('UPDATE database_finding_remediation_actions SET resolution_status=?,resolved_at=? WHERE id=?',(body.resolution_status,now(),aid))
        audit(c,user['id'],'phase36.remediation.'+body.resolution_status,str(aid),body.note);return {'id':aid}

@app.on_event('startup')
def initialize_phase36():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''CREATE TABLE IF NOT EXISTS database_finding_remediation_actions(id INTEGER PRIMARY KEY,finding_id BIGINT REFERENCES database_verification_findings(id) ON DELETE SET NULL,owner_id BIGINT REFERENCES employees(id) ON DELETE SET NULL,action_title VARCHAR(191) NOT NULL,due_date DATE,resolution_status VARCHAR(12) NOT NULL DEFAULT 'open',resolved_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);''')
