"""HR workforce planning and requisition draft management; no automatic staffing changes."""
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field
from main import app, db, DB_ENGINE, require_hr, rows, audit
from personnel_review_workflows import Body, now
from leave_rules import lock_clause, write_lock
from interview_management import tagged, token
from payroll_component_management import term

LOCK=lock_clause(DB_ENGINE)
H=('id','department_id','planning_period','approved_positions','planned_positions','justification','review_status','prepared_by','approved_by')
R=('id','job_id','requested_title','openings_requested','business_justification','approval_status','requested_by','approved_by','approved_at')
class Plan(Body):
    department_id:int=Field(gt=0)
    planning_period:str=Field(pattern=r'^[1-9][0-9]{3}-(0[1-9]|1[0-2])$')
    approved_positions:int=Field(ge=0,le=1000000)
    planned_positions:int=Field(ge=0,le=1000000)
    justification:str=Field(min_length=5,max_length=1000)
class PlanEdit(Plan):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
class Requisition(Body):
    job_id:int|None=Field(default=None,gt=0)
    requested_title:str=Field(min_length=1,max_length=191)
    openings_requested:int=Field(gt=0,le=1000000)
    business_justification:str=Field(min_length=5,max_length=1200)
class RequisitionEdit(Requisition):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
class Decision(Body):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
    status:Literal['Approved','Rejected','Cancelled']

def dep(c,did):
    if not c.execute('SELECT id FROM departments WHERE id=?'+LOCK,(did,)).fetchone():raise HTTPException(422,'Select an existing department')
def job(c,jid):
    if jid is not None and not c.execute('SELECT id FROM jobs WHERE id=?'+LOCK,(jid,)).fetchone():raise HTTPException(422,'Select an existing vacancy')
def plan_record(c,rid,expected):
    r=c.execute('SELECT * FROM workforce_headcount_plans WHERE id=?'+LOCK,(rid,)).fetchone()
    if not r:raise HTTPException(404,'Plan not found')
    if token(r,H)!=expected:raise HTTPException(409,'Plan changed; refresh before retrying')
    if r['review_status']!='Draft':raise HTTPException(409,'Finalized plans are protected')
    return r
def req_record(c,rid,expected):
    r=c.execute('SELECT * FROM recruitment_requisition_requests WHERE id=?'+LOCK,(rid,)).fetchone()
    if not r:raise HTTPException(404,'Requisition not found')
    if token(r,R)!=expected:raise HTTPException(409,'Requisition changed; refresh before retrying')
    if r['approval_status']!='Draft':raise HTTPException(409,'Finalized requisitions are protected')
    return r
def owner(r,key,user):
    if r[key]!=user['id']:raise HTTPException(403,'Only the draft owner can make this change')
def decide(r,key,user,status):
    if status=='Cancelled':owner(r,key,user)
    elif r[key]==user['id']:raise HTTPException(403,'Independent HR review required')
def unique_plan(c,b,rid=0):
    if c.execute("SELECT id FROM workforce_headcount_plans WHERE department_id=? AND planning_period=? AND id<>? AND review_status IN ('Draft','Approved')"+LOCK,(b.department_id,b.planning_period,rid)).fetchone():raise HTTPException(409,'An active plan already exists for this department and period')

@app.get('/api/workforce-planning/departments')
def departments(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute("SELECT id,name,location FROM departments WHERE name LIKE ? ESCAPE '!' ORDER BY name,id LIMIT 101 OFFSET ?",(term(q),offset)))
@app.get('/api/workforce-planning/jobs')
def jobs(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute("SELECT id,title,department,status FROM jobs WHERE (title LIKE ? ESCAPE '!' OR department LIKE ? ESCAPE '!') ORDER BY title,id LIMIT 101 OFFSET ?",(term(q),term(q),offset)))
@app.get('/api/workforce-planning/headcount')
def plans(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return [tagged(r,H) for r in c.execute("SELECT p.*,d.name AS department_name FROM workforce_headcount_plans p JOIN departments d ON d.id=p.department_id WHERE (d.name LIKE ? ESCAPE '!' OR p.planning_period LIKE ? ESCAPE '!') ORDER BY p.id DESC LIMIT 101 OFFSET ?",(term(q),term(q),offset)).fetchall()]
@app.post('/api/workforce-planning/headcount',status_code=201)
def create_plan(b:Plan,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);dep(c,b.department_id);unique_plan(c,b)
        rid=c.execute("INSERT INTO workforce_headcount_plans(department_id,planning_period,approved_positions,planned_positions,justification,review_status,prepared_by) VALUES(?,?,?,?,?,'Draft',?)",(b.department_id,b.planning_period,b.approved_positions,b.planned_positions,b.justification,user['id'])).lastrowid
        audit(c,user['id'],'workforce.plan.created',str(rid));return {'id':rid}
@app.patch('/api/workforce-planning/headcount/{rid}')
def edit_plan(rid:int,b:PlanEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);dep(c,b.department_id);r=plan_record(c,rid,b.expected);owner(r,'prepared_by',user);unique_plan(c,b,rid)
        c.execute('UPDATE workforce_headcount_plans SET department_id=?,planning_period=?,approved_positions=?,planned_positions=?,justification=? WHERE id=?',(b.department_id,b.planning_period,b.approved_positions,b.planned_positions,b.justification,rid));audit(c,user['id'],'workforce.plan.edited',str(rid));return {'id':rid}
@app.delete('/api/workforce-planning/headcount/{rid}')
def delete_plan(rid:int,expected:str=Query(pattern=r'^[0-9a-f]{64}$'),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=plan_record(c,rid,expected);owner(r,'prepared_by',user)
        c.execute('DELETE FROM workforce_headcount_plans WHERE id=?',(rid,));audit(c,user['id'],'workforce.plan.deleted',str(rid));return {'id':rid}
@app.post('/api/workforce-planning/headcount/{rid}/decision')
def plan_decision(rid:int,b:Decision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=plan_record(c,rid,b.expected);decide(r,'prepared_by',user,b.status)
        c.execute('UPDATE workforce_headcount_plans SET review_status=?,approved_by=? WHERE id=?',(b.status,user['id'] if b.status=='Approved' else None,rid));audit(c,user['id'],'workforce.plan.'+b.status.lower(),str(rid));return {'id':rid}
@app.get('/api/workforce-planning/requisitions')
def requisitions(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return [tagged(r,R) for r in c.execute("SELECT r.*,j.title AS vacancy_title FROM recruitment_requisition_requests r LEFT JOIN jobs j ON j.id=r.job_id WHERE (r.requested_title LIKE ? ESCAPE '!' OR j.title LIKE ? ESCAPE '!') ORDER BY r.id DESC LIMIT 101 OFFSET ?",(term(q),term(q),offset)).fetchall()]
@app.post('/api/workforce-planning/requisitions',status_code=201)
def create_req(b:Requisition,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);job(c,b.job_id)
        rid=c.execute("INSERT INTO recruitment_requisition_requests(job_id,requested_title,openings_requested,business_justification,approval_status,requested_by) VALUES(?,?,?,?,'Draft',?)",(b.job_id,b.requested_title,b.openings_requested,b.business_justification,user['id'])).lastrowid
        audit(c,user['id'],'recruitment.requisition.created',str(rid));return {'id':rid}
@app.patch('/api/workforce-planning/requisitions/{rid}')
def edit_req(rid:int,b:RequisitionEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);job(c,b.job_id);r=req_record(c,rid,b.expected);owner(r,'requested_by',user)
        c.execute('UPDATE recruitment_requisition_requests SET job_id=?,requested_title=?,openings_requested=?,business_justification=? WHERE id=?',(b.job_id,b.requested_title,b.openings_requested,b.business_justification,rid));audit(c,user['id'],'recruitment.requisition.edited',str(rid));return {'id':rid}
@app.delete('/api/workforce-planning/requisitions/{rid}')
def delete_req(rid:int,expected:str=Query(pattern=r'^[0-9a-f]{64}$'),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=req_record(c,rid,expected);owner(r,'requested_by',user)
        c.execute('DELETE FROM recruitment_requisition_requests WHERE id=?',(rid,));audit(c,user['id'],'recruitment.requisition.deleted',str(rid));return {'id':rid}
@app.post('/api/workforce-planning/requisitions/{rid}/decision')
def req_decision(rid:int,b:Decision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=req_record(c,rid,b.expected);decide(r,'requested_by',user,b.status)
        c.execute('UPDATE recruitment_requisition_requests SET approval_status=?,approved_by=?,approved_at=? WHERE id=?',(b.status,user['id'] if b.status=='Approved' else None,now() if b.status=='Approved' else None,rid));audit(c,user['id'],'recruitment.requisition.'+b.status.lower(),str(rid));return {'id':rid}
@app.on_event('startup')
def sqlite_schema():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS workforce_headcount_plans(id INTEGER PRIMARY KEY,department_id INTEGER NOT NULL REFERENCES departments(id),planning_period TEXT NOT NULL,approved_positions INTEGER NOT NULL DEFAULT 0 CHECK(approved_positions>=0),planned_positions INTEGER NOT NULL DEFAULT 0 CHECK(planned_positions>=0),justification TEXT NOT NULL DEFAULT '',review_status TEXT NOT NULL DEFAULT 'Draft',prepared_by INTEGER NOT NULL REFERENCES employees(id),approved_by INTEGER REFERENCES employees(id),created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS recruitment_requisition_requests(id INTEGER PRIMARY KEY,job_id INTEGER REFERENCES jobs(id),requested_title TEXT NOT NULL,openings_requested INTEGER NOT NULL DEFAULT 1 CHECK(openings_requested>0),business_justification TEXT NOT NULL,approval_status TEXT NOT NULL DEFAULT 'Pending',requested_by INTEGER NOT NULL REFERENCES employees(id),approved_by INTEGER REFERENCES employees(id),approved_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
