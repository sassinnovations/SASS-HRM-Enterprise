"""Versioned recruitment screening settings; no automatic screening or hiring decisions."""
import hashlib,json,sqlite3
from typing import Literal
from fastapi import Depends,HTTPException,Query
from pydantic import Field
from main import app,db,DB_ENGINE,require_hr,rows,audit
from personnel_review_workflows import Body,now
from leave_rules import write_lock,lock_clause

BASE='/api/screening-template-management'
class Draft(Body):
    template_name:str=Field(min_length=1,max_length=191)
    instruction_reference:str=Field(default='',max_length=191)
class Edit(Draft):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
class Decision(Body):
    action:Literal['approve','retire','revise']
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')

FIELDS='id,job_id,template_name,version_no,instruction_reference,template_status,created_by,approved_by,approved_at,created_at'
def token(r):
    return hashlib.sha256(json.dumps([r[k] for k in ('id','template_name','version_no','instruction_reference','template_status','created_by','approved_by')],default=str,ensure_ascii=False).encode()).hexdigest()
def job(c,jid,lock=False):
    if not c.execute('SELECT id FROM jobs WHERE id=?'+(lock_clause(DB_ENGINE) if lock else ''),(jid,)).fetchone():raise HTTPException(404,'Vacancy not found')
def record(c,jid,rid,expected):
    r=c.execute('SELECT '+FIELDS+' FROM recruitment_screening_templates WHERE job_id=? AND id=?'+lock_clause(DB_ENGINE),(jid,rid)).fetchone()
    if not r:raise HTTPException(404,'Template not found for this vacancy')
    if token(r)!=expected:raise HTTPException(409,'Template changed; refresh before editing')
    return r
def in_use(c,rid):
    return c.execute('SELECT id FROM recruitment_screening_responses WHERE template_id=? LIMIT 1'+lock_clause(DB_ENGINE),(rid,)).fetchone() is not None
def draft_owner(r,user):
    if r['template_status']!='Draft':raise HTTPException(409,'Only drafts may be edited or deleted')
    if r['created_by']!=user['id']:raise HTTPException(403,'Only the draft author may edit or delete it')

@app.get(BASE+'/{jid}')
def list_templates(jid:int,offset:int=Query(0,ge=0),q:str=Query('',max_length=191),user=Depends(require_hr)):
    term='%'+q.replace('!','!!').replace('%','!%').replace('_','!_')+'%'
    with db() as c:
        job(c,jid)
        result=rows(c.execute('SELECT '+FIELDS+" FROM recruitment_screening_templates WHERE job_id=? AND template_name LIKE ? ESCAPE '!' ORDER BY id DESC LIMIT 101 OFFSET ?",(jid,term,offset)))
        for r in result:r['expected']=token(r)
        return result

@app.post(BASE+'/{jid}',status_code=201)
def create_template(jid:int,body:Draft,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);job(c,jid,True)
        if c.execute('SELECT id FROM recruitment_screening_templates WHERE job_id=? AND LOWER(template_name)=LOWER(?)'+lock_clause(DB_ENGINE),(jid,body.template_name)).fetchone():raise HTTPException(409,'Name already exists; create a revision instead')
        rid=c.execute('INSERT INTO recruitment_screening_templates(job_id,template_name,instruction_reference,created_by) VALUES(?,?,?,?)',(jid,body.template_name,body.instruction_reference,user['id'])).lastrowid
        audit(c,user['id'],'phase46.screening.created',str(rid));return {'id':rid}

@app.patch(BASE+'/{jid}/{rid}')
def edit_template(jid:int,rid:int,body:Edit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);job(c,jid,True);r=record(c,jid,rid,body.expected);draft_owner(r,user)
        if in_use(c,rid):raise HTTPException(409,'Template has response history')
        if body.template_name!=r['template_name']:
            if r['version_no']!=1:raise HTTPException(409,'Revision name is immutable')
            if c.execute('SELECT id FROM recruitment_screening_templates WHERE job_id=? AND LOWER(template_name)=LOWER(?) AND id<>?'+lock_clause(DB_ENGINE),(jid,body.template_name,rid)).fetchone():raise HTTPException(409,'Name already exists')
        c.execute('UPDATE recruitment_screening_templates SET template_name=?,instruction_reference=? WHERE id=?',(body.template_name,body.instruction_reference,rid))
        audit(c,user['id'],'phase46.screening.edited',str(rid));return {'id':rid}

@app.delete(BASE+'/{jid}/{rid}')
def delete_template(jid:int,rid:int,expected:str=Query(pattern=r'^[0-9a-f]{64}$'),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);job(c,jid,True);r=record(c,jid,rid,expected);draft_owner(r,user)
        if in_use(c,rid):raise HTTPException(409,'Template has response history')
        c.execute('DELETE FROM recruitment_screening_templates WHERE id=?',(rid,));audit(c,user['id'],'phase46.screening.deleted',str(rid));return {'id':rid}

@app.post(BASE+'/{jid}/{rid}/decision')
def decision(jid:int,rid:int,body:Decision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);job(c,jid,True);r=record(c,jid,rid,body.expected)
        if body.action=='approve':
            if r['template_status']!='Draft':raise HTTPException(409,'Only drafts may be approved')
            if r['created_by']==user['id']:raise HTTPException(403,'Independent HR approval required')
            if c.execute("SELECT id FROM recruitment_screening_templates WHERE job_id=? AND LOWER(template_name)=LOWER(?) AND template_status='Approved'"+lock_clause(DB_ENGINE),(jid,r['template_name'])).fetchone():raise HTTPException(409,'Retire the previously approved version first')
            c.execute("UPDATE recruitment_screening_templates SET template_status='Approved',approved_by=?,approved_at=? WHERE id=?",(user['id'],now(),rid))
        elif body.action=='retire':
            if r['template_status']!='Approved':raise HTTPException(409,'Only approved templates may be retired')
            c.execute("UPDATE recruitment_screening_templates SET template_status='Retired' WHERE id=?",(rid,))
        else:
            if r['template_status'] not in ('Approved','Retired'):raise HTTPException(409,'Revise approved or retired templates only')
            versions=c.execute('SELECT id,version_no,template_status FROM recruitment_screening_templates WHERE job_id=? AND LOWER(template_name)=LOWER(?) ORDER BY version_no DESC'+lock_clause(DB_ENGINE),(jid,r['template_name'])).fetchall()
            if versions[0]['id']!=rid or any(v['template_status']=='Draft' for v in versions):raise HTTPException(409,'Select the latest finalized version; only one draft is permitted')
            new=c.execute('INSERT INTO recruitment_screening_templates(job_id,template_name,version_no,instruction_reference,created_by) VALUES(?,?,?,?,?)',(jid,r['template_name'],r['version_no']+1,r['instruction_reference'],user['id'])).lastrowid
            audit(c,user['id'],'phase46.screening.revised',str(new),f'Previous template {rid}');return {'id':new}
        audit(c,user['id'],'phase46.screening.'+body.action,str(rid));return {'id':rid}

@app.on_event('startup')
def init_phase46():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS recruitment_screening_templates(id INTEGER PRIMARY KEY,job_id BIGINT NOT NULL REFERENCES jobs(id),template_name VARCHAR(191) NOT NULL COLLATE NOCASE,version_no INTEGER NOT NULL DEFAULT 1 CHECK(version_no>0),instruction_reference VARCHAR(191),template_status VARCHAR(24) NOT NULL DEFAULT 'Draft',created_by BIGINT NOT NULL REFERENCES employees(id),approved_by BIGINT REFERENCES employees(id),approved_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(job_id,template_name,version_no));
CREATE TABLE IF NOT EXISTS recruitment_screening_responses(id INTEGER PRIMARY KEY,template_id BIGINT NOT NULL REFERENCES recruitment_screening_templates(id),candidate_id BIGINT NOT NULL REFERENCES candidates(id),response_reference VARCHAR(191),evaluation_status VARCHAR(24) NOT NULL DEFAULT 'Pending',score DECIMAL(7,2),evaluated_by BIGINT REFERENCES employees(id),evaluated_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,CHECK(score IS NULL OR (score>=0 AND score<=100)));
''')
