"""HR-managed panel metadata and competency scorecards. No invitations or hiring automation."""
import hashlib,json
from typing import Literal
from fastapi import Depends,HTTPException,Query
from pydantic import Field
from main import app,db,DB_ENGINE,require_hr,rows,audit
from personnel_review_workflows import Body,now
from leave_rules import lock_clause,write_lock

BASE='/api/interview-management'
class Panel(Body):
    reviewer_id:int=Field(gt=0)
    panel_role:Literal['Lead','Technical','HR','Observer']
class PanelEdit(Panel):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
class Response(Body):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
    status:Literal['Accepted','Declined','Cancelled']
class Score(Body):
    job_id:int=Field(gt=0)
    competency_code:str=Field(min_length=1,max_length=80,pattern=r'^[A-Za-z0-9][A-Za-z0-9_. -]*$')
    score:float=Field(ge=0,le=100,allow_inf_nan=False,multiple_of=0.01)
    evidence_reference:str=Field(default='',max_length=191)
class ScoreEdit(Score):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
class Final(Body):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
    recommendation:Literal['Proceed','Hold','Reject']

def token(r,fields):
    return hashlib.sha256(json.dumps([str(r[k]) if r[k] is not None else None for k in fields],ensure_ascii=False).encode()).hexdigest()
P_FIELDS=('id','interview_id','reviewer_id','panel_role','invitation_status','assigned_by','response_at')
S_FIELDS=('id','candidate_id','job_id','evaluator_id','competency_code','score','recommendation','evidence_reference','reviewed_at')
def tagged(r,fields):
    result=dict(r);result['expected']=token(r,fields);return result

def parent(c,iid,write=False,scheduled=False):
    r=c.execute('SELECT id,candidate_id,status FROM interviews WHERE id=?'+(lock_clause(DB_ENGINE) if write else ''),(iid,)).fetchone()
    if not r:raise HTTPException(404,'Interview not found')
    if scheduled and r['status']!='Scheduled':raise HTTPException(409,'Only scheduled interviews allow panel changes')
    return r

def reviewer(c,rid):
    r=c.execute('SELECT id FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL AND role IN (\'admin\',\'manager\')'+lock_clause(DB_ENGINE),(rid,)).fetchone()
    if not r:raise HTTPException(422,'Select an active HR administrator or manager')

def panel_record(c,iid,rid,expected):
    r=c.execute('SELECT * FROM recruitment_interview_panel_members WHERE id=? AND interview_id=?'+lock_clause(DB_ENGINE),(rid,iid)).fetchone()
    if not r:raise HTTPException(404,'Panel record not found')
    if token(r,P_FIELDS)!=expected:raise HTTPException(409,'Record changed; refresh before editing')
    if r['invitation_status']!='Pending':raise HTTPException(409,'Recorded responses cannot be edited or deleted')
    return r

def unique_panel(c,iid,reviewer_id,ignore=0):
    if c.execute('SELECT id FROM recruitment_interview_panel_members WHERE interview_id=? AND reviewer_id=? AND id<>?'+lock_clause(DB_ENGINE),(iid,reviewer_id,ignore)).fetchone():raise HTTPException(409,'Reviewer already has a panel record for this interview')

def score_parent(c,iid,write=False):
    p=parent(c,iid,write)
    r=c.execute('SELECT id,job_title FROM candidates WHERE id=?'+(lock_clause(DB_ENGINE) if write else ''),(p['candidate_id'],)).fetchone()
    if not r:raise HTTPException(404,'Candidate not found')
    return p,r

def check_job(c,candidate,jid):
    r=c.execute('SELECT id,title FROM jobs WHERE id=?'+lock_clause(DB_ENGINE),(jid,)).fetchone()
    if not r or r['title'].strip().casefold()!=candidate['job_title'].strip().casefold():raise HTTPException(422,'Select a vacancy matching the candidate job title')

def score_record(c,cid,rid,expected,user):
    r=c.execute('SELECT * FROM recruitment_interview_scorecards WHERE id=? AND candidate_id=?'+lock_clause(DB_ENGINE),(rid,cid)).fetchone()
    if not r:raise HTTPException(404,'Scorecard not found')
    if r['evaluator_id']!=user['id']:raise HTTPException(403,'Only the evaluator may change this draft')
    if token(r,S_FIELDS)!=expected:raise HTTPException(409,'Scorecard changed; refresh before editing')
    if r['reviewed_at'] is not None:raise HTTPException(409,'Finalized scorecards cannot be changed')
    return r

def unique_score(c,cid,b,uid,ignore=0):
    if c.execute('SELECT id FROM recruitment_interview_scorecards WHERE candidate_id=? AND job_id=? AND evaluator_id=? AND LOWER(competency_code)=LOWER(?) AND id<>?'+lock_clause(DB_ENGINE),(cid,b.job_id,uid,b.competency_code,ignore)).fetchone():raise HTTPException(409,'Evaluator already has this competency for the selected vacancy')

@app.get(BASE+'/lookups/{kind}')
def lookups(kind:Literal['interviews','reviewers'],q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    term='%'+q.replace('!','!!').replace('%','!%').replace('_','!_')+'%'
    with db() as c:
        if kind=='reviewers':return rows(c.execute("SELECT id,name,code FROM employees WHERE account_active=1 AND account_deleted_at IS NULL AND role IN ('admin','manager') AND (name LIKE ? ESCAPE '!' OR code LIKE ? ESCAPE '!') ORDER BY name,id LIMIT 101 OFFSET ?",(term,term,offset)))
        return rows(c.execute("SELECT i.id,ca.name,ca.job_title,i.status,i.scheduled_at FROM interviews i JOIN candidates ca ON ca.id=i.candidate_id WHERE (ca.name LIKE ? ESCAPE '!' OR ca.job_title LIKE ? ESCAPE '!') ORDER BY i.id DESC LIMIT 101 OFFSET ?",(term,term,offset)))

@app.get(BASE+'/{iid}/jobs')
def jobs(iid:int,user=Depends(require_hr)):
    with db() as c:
        _,r=score_parent(c,iid)
        return rows(c.execute('SELECT id,title,department,status FROM jobs WHERE LOWER(title)=LOWER(?) ORDER BY id DESC LIMIT 101',(r['job_title'].strip(),)))

@app.get(BASE+'/{iid}/panel')
def panel_list(iid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        parent(c,iid)
        return [tagged(r,P_FIELDS) for r in c.execute('SELECT p.*,e.name AS reviewer_name,e.code AS reviewer_code FROM recruitment_interview_panel_members p JOIN employees e ON e.id=p.reviewer_id WHERE p.interview_id=? ORDER BY p.id DESC LIMIT 101 OFFSET ?',(iid,offset)).fetchall()]

@app.post(BASE+'/{iid}/panel',status_code=201)
def panel_add(iid:int,b:Panel,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);parent(c,iid,True,True);reviewer(c,b.reviewer_id);unique_panel(c,iid,b.reviewer_id)
        rid=c.execute('INSERT INTO recruitment_interview_panel_members(interview_id,reviewer_id,panel_role,assigned_by) VALUES(?,?,?,?)',(iid,b.reviewer_id,b.panel_role,user['id'])).lastrowid
        audit(c,user['id'],'phase48.panel.added',str(rid));return {'id':rid}

@app.patch(BASE+'/{iid}/panel/{rid}')
def panel_edit(iid:int,rid:int,b:PanelEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);parent(c,iid,True,True);panel_record(c,iid,rid,b.expected);reviewer(c,b.reviewer_id);unique_panel(c,iid,b.reviewer_id,rid)
        c.execute('UPDATE recruitment_interview_panel_members SET reviewer_id=?,panel_role=? WHERE id=?',(b.reviewer_id,b.panel_role,rid));audit(c,user['id'],'phase48.panel.edited',str(rid));return {'id':rid}

@app.delete(BASE+'/{iid}/panel/{rid}')
def panel_delete(iid:int,rid:int,expected:str=Query(pattern=r'^[0-9a-f]{64}$'),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);parent(c,iid,True,True);panel_record(c,iid,rid,expected)
        c.execute('DELETE FROM recruitment_interview_panel_members WHERE id=?',(rid,));audit(c,user['id'],'phase48.panel.deleted',str(rid));return {'id':rid}

@app.post(BASE+'/{iid}/panel/{rid}/response')
def panel_response(iid:int,rid:int,b:Response,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);parent(c,iid,True,True);panel_record(c,iid,rid,b.expected)
        c.execute('UPDATE recruitment_interview_panel_members SET invitation_status=?,response_at=? WHERE id=?',(b.status,now(),rid));audit(c,user['id'],'phase48.panel.response',str(rid),b.status);return {'id':rid}

@app.get(BASE+'/{iid}/scorecards')
def score_list(iid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        p,_=score_parent(c,iid)
        return [tagged(r,S_FIELDS) for r in c.execute('SELECT s.*,j.title AS job_title,e.name AS evaluator_name FROM recruitment_interview_scorecards s JOIN jobs j ON j.id=s.job_id JOIN employees e ON e.id=s.evaluator_id WHERE s.candidate_id=? ORDER BY s.id DESC LIMIT 101 OFFSET ?',(p['candidate_id'],offset)).fetchall()]

@app.post(BASE+'/{iid}/scorecards',status_code=201)
def score_add(iid:int,b:Score,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);p,r=score_parent(c,iid,True)
        if p['status']!='Completed':raise HTTPException(409,'Complete the interview before recording a scorecard')
        check_job(c,r,b.job_id);unique_score(c,r['id'],b,user['id'])
        rid=c.execute('INSERT INTO recruitment_interview_scorecards(candidate_id,job_id,evaluator_id,competency_code,score,evidence_reference) VALUES(?,?,?,?,?,?)',(r['id'],b.job_id,user['id'],b.competency_code,b.score,b.evidence_reference or None)).lastrowid
        audit(c,user['id'],'phase48.scorecard.added',str(rid));return {'id':rid}

@app.patch(BASE+'/{iid}/scorecards/{rid}')
def score_edit(iid:int,rid:int,b:ScoreEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);_,r=score_parent(c,iid,True);score_record(c,r['id'],rid,b.expected,user);check_job(c,r,b.job_id);unique_score(c,r['id'],b,user['id'],rid)
        c.execute('UPDATE recruitment_interview_scorecards SET job_id=?,competency_code=?,score=?,evidence_reference=? WHERE id=?',(b.job_id,b.competency_code,b.score,b.evidence_reference or None,rid));audit(c,user['id'],'phase48.scorecard.edited',str(rid));return {'id':rid}

@app.delete(BASE+'/{iid}/scorecards/{rid}')
def score_delete(iid:int,rid:int,expected:str=Query(pattern=r'^[0-9a-f]{64}$'),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);_,r=score_parent(c,iid,True);score_record(c,r['id'],rid,expected,user)
        c.execute('DELETE FROM recruitment_interview_scorecards WHERE id=?',(rid,));audit(c,user['id'],'phase48.scorecard.deleted',str(rid));return {'id':rid}

@app.post(BASE+'/{iid}/scorecards/{rid}/finalize')
def score_finalize(iid:int,rid:int,b:Final,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);_,r=score_parent(c,iid,True);s=score_record(c,r['id'],rid,b.expected,user)
        if not s['evidence_reference']:raise HTTPException(422,'Add an evidence reference before finalizing')
        c.execute('UPDATE recruitment_interview_scorecards SET recommendation=?,reviewed_at=? WHERE id=?',(b.recommendation,now(),rid));audit(c,user['id'],'phase48.scorecard.finalized',str(rid),b.recommendation);return {'id':rid}

@app.on_event('startup')
def sqlite_schema():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS recruitment_interview_panel_members(id INTEGER PRIMARY KEY,interview_id INTEGER NOT NULL REFERENCES interviews(id),reviewer_id INTEGER NOT NULL REFERENCES employees(id),panel_role TEXT NOT NULL,invitation_status TEXT NOT NULL DEFAULT 'Pending',response_at TEXT,assigned_by INTEGER NOT NULL REFERENCES employees(id),assigned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS recruitment_interview_scorecards(id INTEGER PRIMARY KEY,candidate_id INTEGER NOT NULL REFERENCES candidates(id),job_id INTEGER NOT NULL REFERENCES jobs(id),evaluator_id INTEGER NOT NULL REFERENCES employees(id),competency_code TEXT NOT NULL,score DECIMAL(5,2),recommendation TEXT NOT NULL DEFAULT 'Pending',evidence_reference TEXT,reviewed_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,CHECK(score IS NULL OR (score>=0 AND score<=100)));
''')
