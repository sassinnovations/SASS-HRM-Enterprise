"""Phase 34: HR candidate tags, duplicate decisions and stage SLA evidence."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, field_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause
from personnel_review_workflows import Body, now, pending

base='/api/recruitment-quality'
class Tag(Body):
    tag_name:str=Field(min_length=1,max_length=80)
class Duplicate(Body):
    possible_duplicate_id:int=Field(gt=0,strict=True)
    match_reason:str=Field(min_length=1,max_length=191)
class DuplicateDecision(Body):
    status:Literal['Confirmed duplicate','Distinct','Cancelled']
class Deadline(Body):
    stage:str=Field(min_length=1,max_length=24)
    due_on:date
    @field_validator('due_on')
    @classmethod
    def valid_date(cls,v):
        if v.year<1000:raise ValueError('Invalid date year')
        return v
class DeadlineDecision(Body):
    case_status:Literal['Resolved','Cancelled']

def candidate(c,cid,lock=False):
    r=c.execute('SELECT id,stage FROM candidates WHERE id=?'+(lock_clause(DB_ENGINE) if lock else ''),(cid,)).fetchone()
    if not r:raise HTTPException(404,'Candidate not found')
    return r

@app.get(base+'/candidates')
def lookup(search:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    term='%'+search+'%'
    with db() as c:return rows(c.execute('SELECT id,name,job_title AS code,stage FROM candidates WHERE name LIKE ? OR job_title LIKE ? ORDER BY name,id LIMIT 101 OFFSET ?',(term,term,offset)))

@app.get(base+'/tags/{cid}')
def tags(cid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        candidate(c,cid)
        return rows(c.execute('SELECT id,tag_name,tag_source,tagged_by,created_at FROM recruitment_candidate_talent_tags WHERE candidate_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(cid,offset)))
@app.post(base+'/tags/{cid}',status_code=201)
def add_tag(cid:int,body:Tag,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);candidate(c,cid,True)
        if c.execute('SELECT id FROM recruitment_candidate_talent_tags WHERE candidate_id=? AND LOWER(tag_name)=LOWER(?)'+lock_clause(DB_ENGINE),(cid,body.tag_name)).fetchone():raise HTTPException(409,'Tag already exists')
        rid=c.execute('INSERT INTO recruitment_candidate_talent_tags(candidate_id,tag_name,tag_source,tagged_by) VALUES(?,?,?,?)',(cid,body.tag_name,'Manual',user['id'])).lastrowid
        audit(c,user['id'],'phase34.tag.added',f'{cid}:{rid}');return {'id':rid}
@app.delete(base+'/tags/{cid}/{rid}')
def remove_tag(cid:int,rid:int,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);candidate(c,cid,True)
        if not c.execute('SELECT id FROM recruitment_candidate_talent_tags WHERE id=? AND candidate_id=?'+lock_clause(DB_ENGINE),(rid,cid)).fetchone():raise HTTPException(404,'Tag not found')
        c.execute('DELETE FROM recruitment_candidate_talent_tags WHERE id=? AND candidate_id=?',(rid,cid));audit(c,user['id'],'phase34.tag.removed',f'{cid}:{rid}');return {'id':rid}

@app.get(base+'/duplicates/{cid}')
def duplicates(cid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        candidate(c,cid)
        return rows(c.execute('''SELECT d.id,d.candidate_id,d.possible_duplicate_id,a.name AS candidate_name,b.name AS other_name,d.match_reason,d.status,d.reviewed_at FROM candidate_duplicate_review_cases d JOIN candidates a ON a.id=d.candidate_id JOIN candidates b ON b.id=d.possible_duplicate_id WHERE d.candidate_id=? OR d.possible_duplicate_id=? ORDER BY d.id DESC LIMIT 101 OFFSET ?''',(cid,cid,offset)))
@app.post(base+'/duplicates/{cid}',status_code=201)
def add_duplicate(cid:int,body:Duplicate,user=Depends(require_hr)):
    if cid==body.possible_duplicate_id:raise HTTPException(422,'Select two different candidates')
    a,b=sorted((cid,body.possible_duplicate_id))
    with db() as c:
        write_lock(c,DB_ENGINE);candidate(c,a,True);candidate(c,b,True)
        if c.execute('SELECT id FROM candidate_duplicate_review_cases WHERE (candidate_id=? AND possible_duplicate_id=?) OR (candidate_id=? AND possible_duplicate_id=?)'+lock_clause(DB_ENGINE),(a,b,b,a)).fetchone():raise HTTPException(409,'Candidate pair already reviewed or pending')
        rid=c.execute('INSERT INTO candidate_duplicate_review_cases(candidate_id,possible_duplicate_id,match_reason) VALUES(?,?,?)',(a,b,body.match_reason)).lastrowid
        audit(c,user['id'],'phase34.duplicate.opened',str(rid));return {'id':rid}
@app.put(base+'/duplicates/{cid}/{rid}')
def decide_duplicate(cid:int,rid:int,body:DuplicateDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        r=c.execute('SELECT status FROM candidate_duplicate_review_cases WHERE id=? AND (candidate_id=? OR possible_duplicate_id=?)'+lock_clause(DB_ENGINE),(rid,cid,cid)).fetchone();pending(r,'status','Open')
        c.execute('UPDATE candidate_duplicate_review_cases SET status=?,reviewed_by=?,reviewed_at=? WHERE id=?',(body.status,user['id'],now(),rid));audit(c,user['id'],'phase34.duplicate.reviewed',str(rid),body.status);return {'id':rid}

@app.get(base+'/deadlines/{cid}')
def deadlines(cid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        current=candidate(c,cid)['stage']
        result=rows(c.execute('SELECT id,stage,due_at,case_status,owner_id,closed_at FROM candidate_stage_sla_cases WHERE candidate_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(cid,offset)))
        for r in result:
            r['stage_changed']=r['stage']!=current
            r['overdue']=r['case_status']=='Open' and str(r['due_at'])[:19]<now()
        return result
@app.post(base+'/deadlines/{cid}',status_code=201)
def add_deadline(cid:int,body:Deadline,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=candidate(c,cid,True)
        if r['stage']!=body.stage:raise HTTPException(409,'Candidate stage changed; refresh and try again')
        if c.execute("SELECT id FROM candidate_stage_sla_cases WHERE candidate_id=? AND stage=? AND case_status='Open'"+lock_clause(DB_ENGINE),(cid,body.stage)).fetchone():raise HTTPException(409,'Open deadline already exists for this stage')
        rid=c.execute('INSERT INTO candidate_stage_sla_cases(candidate_id,stage,due_at,owner_id) VALUES(?,?,?,?)',(cid,body.stage,body.due_on.isoformat()+' 23:59:59',user['id'])).lastrowid
        audit(c,user['id'],'phase34.deadline.opened',f'{cid}:{rid}');return {'id':rid}
@app.put(base+'/deadlines/{cid}/{rid}')
def decide_deadline(cid:int,rid:int,body:DeadlineDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);candidate(c,cid,True)
        pending(c.execute('SELECT case_status FROM candidate_stage_sla_cases WHERE id=? AND candidate_id=?'+lock_clause(DB_ENGINE),(rid,cid)).fetchone(),'case_status','Open')
        c.execute('UPDATE candidate_stage_sla_cases SET case_status=?,closed_at=? WHERE id=?',(body.case_status,now(),rid));audit(c,user['id'],'phase34.deadline.closed',f'{cid}:{rid}',body.case_status);return {'id':rid}

@app.on_event('startup')
def initialize_phase34():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS recruitment_candidate_talent_tags(id INTEGER PRIMARY KEY,candidate_id BIGINT NOT NULL REFERENCES candidates(id),tag_name VARCHAR(80) NOT NULL,tag_source VARCHAR(32) NOT NULL DEFAULT 'Manual',tagged_by BIGINT NOT NULL REFERENCES employees(id),created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(candidate_id,tag_name));
CREATE TABLE IF NOT EXISTS candidate_duplicate_review_cases(id INTEGER PRIMARY KEY,candidate_id BIGINT NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,possible_duplicate_id BIGINT NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,match_reason VARCHAR(191) NOT NULL,status VARCHAR(24) NOT NULL DEFAULT 'Open',reviewed_by BIGINT REFERENCES employees(id),reviewed_at TEXT,opened_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,CHECK(candidate_id<>possible_duplicate_id),UNIQUE(candidate_id,possible_duplicate_id));
CREATE TABLE IF NOT EXISTS candidate_stage_sla_cases(id INTEGER PRIMARY KEY,candidate_id BIGINT NOT NULL REFERENCES candidates(id),job_id BIGINT REFERENCES jobs(id),stage VARCHAR(24) NOT NULL,due_at TEXT NOT NULL,case_status VARCHAR(24) NOT NULL DEFAULT 'Open',owner_id BIGINT REFERENCES employees(id),closed_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
