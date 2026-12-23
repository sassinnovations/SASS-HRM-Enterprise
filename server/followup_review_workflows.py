"""Explicit HR follow-up registers using canonical MySQL tables, not arbitrary CRUD."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, field_validator, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause, leave_today
from personnel_review_workflows import Body, employee, now, pending

base='/api/personnel-reviews'
class Assessment(Body):
    assessment_type:str=Field(min_length=1,max_length=100)
class AssessmentDecision(Body):
    result_status:Literal['Passed','Failed','Cancelled']
    score_percent:int=Field(ge=0,le=100,strict=True)
    evaluation_note:str=Field(min_length=1,max_length=1000)
class Reference(Body):
    review_method:Literal['Employer reference','Professional reference','Other']
class ReferenceDecision(Body):
    review_status:Literal['Verified','Concern recorded','Cancelled']
    review_summary:str=Field(min_length=1,max_length=1200)
class ReturnPlan(Body):
    expected_return_on:date
    @field_validator('expected_return_on')
    @classmethod
    def valid_date(cls,v):
        if v.year<1000: raise ValueError('Invalid date year')
        return v
class ReturnDecision(Body):
    confirmation_status:Literal['Confirmed','Cancelled']
    actual_return_on:str=Field(default='',max_length=10)
    followup_reference:str=Field(default='',max_length=191)
    @model_validator(mode='after')
    def validate_date(self):
        if self.confirmation_status=='Confirmed':
            try: d=date.fromisoformat(self.actual_return_on)
            except ValueError: raise ValueError('Actual return date is required')
            if d.year<1000 or d.isoformat()!=self.actual_return_on: raise ValueError('Invalid date')
        elif self.actual_return_on: raise ValueError('Leave actual return date blank when cancelling')
        return self

def candidate(c,p,write=False):
    if not c.execute('SELECT id FROM candidates WHERE id=?'+(lock_clause(DB_ENGINE) if write else ''),(p,)).fetchone(): raise HTTPException(404,'Candidate not found')

def leave_parent(c,p,write=False):
    # Match leave_rules.request_for_write: lock request, then its employee.
    r=c.execute('SELECT employee_id,status,start_date,end_date FROM leave_requests WHERE id=?'+(lock_clause(DB_ENGINE) if write else ''),(p,)).fetchone()
    if not r: raise HTTPException(404,'Leave request not found')
    employee(c,r['employee_id'],write)
    return r

def get_date(s):
    try: return date.fromisoformat(str(s))
    except ValueError: raise HTTPException(409,'Parent leave dates need correction')

@app.get(base+'/followup-parents/{kind}')
def parents(kind:Literal['candidates','leave'],search:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    term='%'+search+'%'
    with db() as c:
        if kind=='candidates': return rows(c.execute('SELECT id,name,job_title AS code FROM candidates WHERE name LIKE ? OR job_title LIKE ? ORDER BY name,id LIMIT 101 OFFSET ?',(term,term,offset)))
        return rows(c.execute('''SELECT l.id,e.name,l.end_date AS code FROM leave_requests l JOIN employees e ON e.id=l.employee_id WHERE e.account_deleted_at IS NULL AND (l.status='Approved' OR EXISTS(SELECT 1 FROM leave_return_to_work_confirmations r WHERE r.leave_request_id=l.id)) AND (e.name LIKE ? OR e.code LIKE ?) ORDER BY l.end_date DESC,l.id DESC LIMIT 101 OFFSET ?''',(term,term,offset)))

@app.get(base+'/assessments/{p}')
def assessments(p:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        candidate(c,p)
        return rows(c.execute('SELECT id,assessment_type,score_percent,result_status,evaluation_note,evaluated_by,evaluated_at FROM candidate_assessment_results WHERE candidate_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(p,offset)))
@app.post(base+'/assessments/{p}',status_code=201)
def create_assessment(p:int,body:Assessment,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);candidate(c,p,True)
        if c.execute("SELECT id FROM candidate_assessment_results WHERE candidate_id=? AND LOWER(assessment_type)=LOWER(?) AND result_status='Pending'"+lock_clause(DB_ENGINE),(p,body.assessment_type)).fetchone(): raise HTTPException(409,'Finalize existing assessment first')
        rid=c.execute('INSERT INTO candidate_assessment_results(candidate_id,assessment_type) VALUES(?,?)',(p,body.assessment_type)).lastrowid
        audit(c,user['id'],'followup.assessment.created',f'{p}:{rid}');return {'id':rid}
@app.put(base+'/assessments/{p}/{rid}')
def decide_assessment(p:int,rid:int,body:AssessmentDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);candidate(c,p,True)
        pending(c.execute('SELECT result_status FROM candidate_assessment_results WHERE id=? AND candidate_id=?'+lock_clause(DB_ENGINE),(rid,p)).fetchone(),'result_status','Pending')
        c.execute('UPDATE candidate_assessment_results SET result_status=?,score_percent=?,evaluation_note=?,evaluated_by=?,evaluated_at=? WHERE id=?',(body.result_status,None if body.result_status=='Cancelled' else body.score_percent,body.evaluation_note,user['id'],now(),rid))
        audit(c,user['id'],'followup.assessment.finalized',f'{p}:{rid}',body.result_status);return {'id':rid}
@app.get(base+'/references/{p}')
def references(p:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        candidate(c,p)
        return rows(c.execute('SELECT id,review_method,review_status,review_summary,reviewer_id,completed_at FROM candidate_reference_check_reviews WHERE candidate_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(p,offset)))
@app.post(base+'/references/{p}',status_code=201)
def create_reference(p:int,body:Reference,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);candidate(c,p,True)
        if c.execute("SELECT id FROM candidate_reference_check_reviews WHERE candidate_id=? AND review_method=? AND review_status='Pending'"+lock_clause(DB_ENGINE),(p,body.review_method)).fetchone(): raise HTTPException(409,'Finalize existing reference check first')
        rid=c.execute('INSERT INTO candidate_reference_check_reviews(candidate_id,review_method) VALUES(?,?)',(p,body.review_method)).lastrowid
        audit(c,user['id'],'followup.reference.created',f'{p}:{rid}');return {'id':rid}
@app.put(base+'/references/{p}/{rid}')
def decide_reference(p:int,rid:int,body:ReferenceDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);candidate(c,p,True)
        pending(c.execute('SELECT review_status FROM candidate_reference_check_reviews WHERE id=? AND candidate_id=?'+lock_clause(DB_ENGINE),(rid,p)).fetchone(),'review_status','Pending')
        c.execute('UPDATE candidate_reference_check_reviews SET review_status=?,review_summary=?,reviewer_id=?,completed_at=? WHERE id=?',(body.review_status,body.review_summary,user['id'],now(),rid))
        audit(c,user['id'],'followup.reference.finalized',f'{p}:{rid}',body.review_status);return {'id':rid}
@app.get(base+'/return-to-work/{p}')
def returns(p:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        leave_parent(c,p)
        return rows(c.execute('SELECT id,expected_return_on,actual_return_on,confirmation_status,confirmed_by,confirmed_at,followup_reference FROM leave_return_to_work_confirmations WHERE leave_request_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(p,offset)))
@app.post(base+'/return-to-work/{p}',status_code=201)
def create_return(p:int,body:ReturnPlan,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=leave_parent(c,p,True)
        if r['status']!='Approved': raise HTTPException(409,'Approved leave is required')
        if body.expected_return_on<=get_date(r['end_date']): raise HTTPException(422,'Expected return must be after leave end date')
        if c.execute("SELECT id FROM leave_return_to_work_confirmations WHERE leave_request_id=? AND confirmation_status IN ('Pending','Confirmed')"+lock_clause(DB_ENGINE),(p,)).fetchone(): raise HTTPException(409,'Return already scheduled or confirmed')
        rid=c.execute('INSERT INTO leave_return_to_work_confirmations(leave_request_id,employee_id,expected_return_on) VALUES(?,?,?)',(p,r['employee_id'],str(body.expected_return_on))).lastrowid
        audit(c,user['id'],'followup.return.created',f'{p}:{rid}');return {'id':rid}
@app.put(base+'/return-to-work/{p}/{rid}')
def decide_return(p:int,rid:int,body:ReturnDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=leave_parent(c,p,True)
        pending(c.execute('SELECT confirmation_status FROM leave_return_to_work_confirmations WHERE id=? AND leave_request_id=?'+lock_clause(DB_ENGINE),(rid,p)).fetchone(),'confirmation_status','Pending')
        if body.confirmation_status=='Confirmed':
            if r['status']!='Approved': raise HTTPException(409,'Leave is no longer approved')
            if get_date(body.actual_return_on)<=get_date(r['end_date']): raise HTTPException(422,'Actual return must be after leave end; correct leave first if returning early')
            if get_date(body.actual_return_on)>leave_today(c): raise HTTPException(422,'Actual return cannot be in the future')
        c.execute('UPDATE leave_return_to_work_confirmations SET confirmation_status=?,actual_return_on=?,confirmed_by=?,confirmed_at=?,followup_reference=? WHERE id=?',(body.confirmation_status,body.actual_return_on or None,user['id'],now(),body.followup_reference or None,rid))
        audit(c,user['id'],'followup.return.finalized',f'{p}:{rid}',body.confirmation_status);return {'id':rid}

@app.on_event('startup')
def init_followup_test_schema():
    if DB_ENGINE!='sqlite':return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS candidate_assessment_results(id INTEGER PRIMARY KEY,candidate_id INTEGER NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,job_id INTEGER REFERENCES jobs(id),assessment_type TEXT NOT NULL,score_percent NUMERIC CHECK(score_percent BETWEEN 0 AND 100),result_status TEXT NOT NULL DEFAULT 'Pending',evaluation_note TEXT NOT NULL DEFAULT '',evaluated_by INTEGER REFERENCES employees(id),evaluated_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS candidate_reference_check_reviews(id INTEGER PRIMARY KEY,candidate_id INTEGER NOT NULL REFERENCES candidates(id),job_id INTEGER REFERENCES jobs(id),review_method TEXT NOT NULL,review_status TEXT NOT NULL DEFAULT 'Pending',review_summary TEXT NOT NULL DEFAULT '',reviewer_id INTEGER REFERENCES employees(id),completed_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS leave_return_to_work_confirmations(id INTEGER PRIMARY KEY,leave_request_id INTEGER NOT NULL REFERENCES leave_requests(id),employee_id INTEGER NOT NULL REFERENCES employees(id),expected_return_on TEXT NOT NULL,actual_return_on TEXT,confirmation_status TEXT NOT NULL DEFAULT 'Pending',confirmed_by INTEGER REFERENCES employees(id),confirmed_at TEXT,followup_reference TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
