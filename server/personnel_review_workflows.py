"""HR-only personnel and interview records. Explicit SQL; no generic database editor."""
from datetime import date, datetime, timezone
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import lock_clause, write_lock

base='/api/personnel-reviews'
class Body(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
class Feedback(Body):
    rating:int=Field(ge=1,le=5,strict=True)
    recommendation:Literal['Proceed','Hold','Reject']
    feedback:str=Field(min_length=1,max_length=2000)

def now(): return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
def employee(c,eid,write=False):
    r=c.execute('SELECT id,account_deleted_at FROM employees WHERE id=?'+(lock_clause(DB_ENGINE) if write else ''),(eid,)).fetchone()
    if not r or r['account_deleted_at']: raise HTTPException(404,'Current employee not found')
def interview(c,iid,write=False):
    r=c.execute('SELECT id,status FROM interviews WHERE id=?'+(lock_clause(DB_ENGINE) if write else ''),(iid,)).fetchone()
    if not r: raise HTTPException(404,'Interview not found')
    return r

def pending(r,state,expected):
    if not r: raise HTTPException(404,'Record not found')
    if r[state]!=expected: raise HTTPException(409,'Finalized records cannot be changed')

@app.get(base+'/parents/{kind}')
def parents(kind:Literal['employees','interviews'],search:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    term='%'+search+'%'
    with db() as c:
        if kind=='employees':
            return rows(c.execute('''SELECT id,name,code FROM employees WHERE account_deleted_at IS NULL AND (name LIKE ? OR code LIKE ?) ORDER BY name,id LIMIT 101 OFFSET ?''',(term,term,offset)))
        return rows(c.execute('''SELECT i.id,c.name,i.scheduled_at AS code FROM interviews i JOIN candidates c ON c.id=i.candidate_id WHERE c.name LIKE ? ORDER BY i.scheduled_at DESC,i.id DESC LIMIT 101 OFFSET ?''',(term,offset)))





@app.get(base+'/feedback/{iid}')
def feedback(iid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        interview(c,iid)
        return rows(c.execute('''SELECT f.id,f.rating,f.recommendation,f.feedback,f.submitted_at,e.name AS reviewer FROM candidate_interview_feedback f JOIN employees e ON e.id=f.reviewer_id WHERE f.interview_id=? ORDER BY f.id DESC LIMIT 101 OFFSET ?''',(iid,offset)))
@app.post(base+'/feedback/{iid}',status_code=201)
def create_feedback(iid:int,body:Feedback,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE); item=interview(c,iid,True)
        if str(item['status']).casefold() in ('cancelled','canceled'): raise HTTPException(409,'Cancelled interview cannot receive feedback')
        if c.execute('SELECT id FROM candidate_interview_feedback WHERE interview_id=? AND reviewer_id=?'+lock_clause(DB_ENGINE),(iid,user['id'])).fetchone(): raise HTTPException(409,'You already submitted feedback for this interview')
        rid=c.execute('INSERT INTO candidate_interview_feedback(interview_id,reviewer_id,rating,recommendation,feedback) VALUES(?,?,?,?,?)',(iid,user['id'],body.rating,body.recommendation,body.feedback)).lastrowid
        audit(c,user['id'],'recruitment.interview.feedback',f'{iid}:{rid}')
        return {'id':rid}

@app.on_event('startup')
def init_personnel_test_schema():
    # MySQL uses the already-installed canonical schema; this DDL is test-only.
    if DB_ENGINE!='sqlite': return
    with db() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS candidate_interview_feedback (id INTEGER PRIMARY KEY, interview_id INTEGER NOT NULL REFERENCES interviews(id), reviewer_id INTEGER NOT NULL REFERENCES employees(id), rating INTEGER CHECK(rating BETWEEN 1 AND 5), recommendation TEXT NOT NULL DEFAULT 'Pending', feedback TEXT NOT NULL DEFAULT '', submitted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(interview_id,reviewer_id));
        ''')
