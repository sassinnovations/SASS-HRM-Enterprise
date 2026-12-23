"""HR offer review and externally reported acceptance evidence. No offer delivery or hiring automation."""
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field
from main import app, db, DB_ENGINE, require_hr, rows, audit
from personnel_review_workflows import Body, now
from leave_rules import lock_clause, write_lock
from interview_management import tagged, token, check_job
from payroll_component_management import term

LOCK=lock_clause(DB_ENGINE)
FIELDS=('id','candidate_id','job_id','approval_level','decision','requested_by','approver_id','decision_note','decided_at')
class Draft(Body):
    candidate_id:int=Field(gt=0)
    job_id:int=Field(gt=0)
    approval_level:Literal['HR','Finance','Management']='HR'
    decision_note:str=Field(min_length=5,max_length=1000)
class Edit(Draft):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
class Decision(Body):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
    decision:Literal['Approved','Rejected','Cancelled']
    decision_note:str=Field(min_length=5,max_length=1000)
class Evidence(Body):
    approval_id:int=Field(gt=0)
    event_type:Literal['Accepted','Declined']
    secure_offer_reference:str=Field(min_length=1,max_length=191,pattern=r'^[A-Za-z0-9][A-Za-z0-9_.:/ -]*$')

def candidate(c,cid):
    r=c.execute('SELECT id,job_title FROM candidates WHERE id=?'+LOCK,(cid,)).fetchone()
    if not r:raise HTTPException(404,'Candidate not found')
    return r

def parents(c,b):
    check_job(c,candidate(c,b.candidate_id),b.job_id)

def draft(c,rid,expected):
    r=c.execute('SELECT * FROM candidate_offer_approvals WHERE id=?'+LOCK,(rid,)).fetchone()
    if not r:raise HTTPException(404,'Approval not found')
    if token(r,FIELDS)!=expected:raise HTTPException(409,'Record changed; refresh first')
    if r['decision']!='Draft':raise HTTPException(409,'Only drafts can be changed')
    return r

def owner(r,user):
    if r['requested_by']!=user['id']:raise HTTPException(403,'Only the draft owner may change it')

def unique(c,b,rid=0):
    if c.execute("SELECT id FROM candidate_offer_approvals WHERE candidate_id=? AND job_id=? AND approval_level=? AND id<>? AND decision IN ('Draft','Pending','Approved')"+LOCK,(b.candidate_id,b.job_id,b.approval_level,rid)).fetchone():raise HTTPException(409,'An active approval already exists for this candidate, vacancy and level')

@app.get('/api/offer-management/candidates')
def candidates(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute("SELECT id,name,job_title,stage FROM candidates WHERE (name LIKE ? ESCAPE '!' OR job_title LIKE ? ESCAPE '!') ORDER BY id DESC LIMIT 101 OFFSET ?",(term(q),term(q),offset)))
@app.get('/api/offer-management/candidates/{cid}/jobs')
def jobs(cid:int,q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        r=c.execute('SELECT job_title FROM candidates WHERE id=?',(cid,)).fetchone()
        if not r:raise HTTPException(404,'Candidate not found')
        return rows(c.execute("SELECT id,title,department,status FROM jobs WHERE LOWER(TRIM(title))=LOWER(TRIM(?)) AND department LIKE ? ESCAPE '!' ORDER BY id DESC LIMIT 101 OFFSET ?",(r['job_title'],term(q),offset)))
@app.get('/api/offer-management/approvals')
def approvals(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return [tagged(r,FIELDS) for r in c.execute("SELECT a.*,c.name AS candidate_name,j.title AS vacancy_title FROM candidate_offer_approvals a JOIN candidates c ON c.id=a.candidate_id JOIN jobs j ON j.id=a.job_id WHERE (c.name LIKE ? ESCAPE '!' OR j.title LIKE ? ESCAPE '!') ORDER BY a.id DESC LIMIT 101 OFFSET ?",(term(q),term(q),offset)).fetchall()]
@app.post('/api/offer-management/approvals',status_code=201)
def add(b:Draft,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);parents(c,b);unique(c,b)
        rid=c.execute("INSERT INTO candidate_offer_approvals(candidate_id,job_id,approval_level,decision,requested_by,decision_note) VALUES(?,?,?,'Draft',?,?)",(b.candidate_id,b.job_id,b.approval_level,user['id'],b.decision_note)).lastrowid
        audit(c,user['id'],'offer.approval.created',str(rid));return {'id':rid}
@app.patch('/api/offer-management/approvals/{rid}')
def edit(rid:int,b:Edit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=draft(c,rid,b.expected);owner(r,user)
        if (r['candidate_id'],r['job_id'])!=(b.candidate_id,b.job_id):raise HTTPException(422,'Candidate and vacancy cannot be changed on a saved draft; create another draft')
        parents(c,b);unique(c,b,rid)
        c.execute('UPDATE candidate_offer_approvals SET approval_level=?,decision_note=? WHERE id=?',(b.approval_level,b.decision_note,rid));audit(c,user['id'],'offer.approval.edited',str(rid));return {'id':rid}
@app.delete('/api/offer-management/approvals/{rid}')
def delete(rid:int,expected:str=Query(pattern=r'^[0-9a-f]{64}$'),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=draft(c,rid,expected);owner(r,user)
        c.execute('DELETE FROM candidate_offer_approvals WHERE id=?',(rid,));audit(c,user['id'],'offer.approval.deleted',str(rid));return {'id':rid}
@app.post('/api/offer-management/approvals/{rid}/decision')
def decision(rid:int,b:Decision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=draft(c,rid,b.expected)
        if b.decision=='Cancelled':owner(r,user)
        elif r['requested_by']==user['id']:raise HTTPException(403,'Independent HR review required')
        # Preserve the draft justification in audit history before recording the decision.
        audit(c,user['id'],'offer.approval.decision',str(rid),r['decision_note'])
        c.execute('UPDATE candidate_offer_approvals SET decision=?,approver_id=?,decision_note=?,decided_at=? WHERE id=?',(b.decision,user['id'],b.decision_note,now(),rid));return {'id':rid}
@app.get('/api/offer-management/responses')
def responses(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute("SELECT e.*,c.name AS candidate_name,j.title AS vacancy_title FROM recruitment_offer_acceptance_events e JOIN candidates c ON c.id=e.candidate_id JOIN jobs j ON j.id=e.job_id WHERE (c.name LIKE ? ESCAPE '!' OR j.title LIKE ? ESCAPE '!') ORDER BY e.id DESC LIMIT 101 OFFSET ?",(term(q),term(q),offset)))
@app.post('/api/offer-management/responses',status_code=201)
def response(b:Evidence,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        r=c.execute('SELECT * FROM candidate_offer_approvals WHERE id=?'+LOCK,(b.approval_id,)).fetchone()
        if not r or r['decision']!='Approved' or r['approval_level']!='HR':raise HTTPException(422,'Select an approved HR offer review')
        check_job(c,candidate(c,r['candidate_id']),r['job_id'])
        if c.execute('SELECT id FROM recruitment_offer_acceptance_events WHERE candidate_id=? AND job_id=?'+LOCK,(r['candidate_id'],r['job_id'])).fetchone():raise HTTPException(409,'An offer response is already recorded for this candidate and vacancy')
        rid=c.execute('INSERT INTO recruitment_offer_acceptance_events(candidate_id,job_id,event_type,secure_offer_reference,recorded_by) VALUES(?,?,?,?,?)',(r['candidate_id'],r['job_id'],b.event_type,b.secure_offer_reference,user['id'])).lastrowid
        audit(c,user['id'],'offer.response.recorded',str(rid),f'HR approval {b.approval_id}: {b.event_type}');return {'id':rid}
@app.on_event('startup')
def sqlite_schema():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS candidate_offer_approvals(id INTEGER PRIMARY KEY,candidate_id INTEGER NOT NULL REFERENCES candidates(id),job_id INTEGER NOT NULL REFERENCES jobs(id),approval_level TEXT NOT NULL DEFAULT 'HR',decision TEXT NOT NULL DEFAULT 'Pending',requested_by INTEGER NOT NULL REFERENCES employees(id),approver_id INTEGER REFERENCES employees(id),decision_note TEXT NOT NULL DEFAULT '',decided_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS recruitment_offer_acceptance_events(id INTEGER PRIMARY KEY,candidate_id INTEGER NOT NULL REFERENCES candidates(id),job_id INTEGER NOT NULL REFERENCES jobs(id),event_type TEXT NOT NULL,secure_offer_reference TEXT,recorded_by INTEGER NOT NULL REFERENCES employees(id),recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
