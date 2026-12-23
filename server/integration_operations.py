"""HR-only manual integration evidence. No connector execution or external network access."""
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field
from main import app, db, DB_ENGINE, require_hr, audit
from personnel_review_workflows import Body, now
from leave_rules import lock_clause, write_lock
from interview_management import tagged, token
from payroll_component_management import term

BASE='/api/integration-operations'
LOCK=lock_clause(DB_ENGINE)
CODE=r'^[A-Za-z0-9][A-Za-z0-9_.-]*$'
HASH=r'^[0-9a-f]{64}$'
H=('id','connector_code','checked_at','result_status','failure_code','response_time_ms','recorded_by','review_status')
R=('id','integration_key','direction','entity_type','started_at','finished_at','status','processed_count','error_count','triggered_by')
E=('id','run_id','source_reference_hash','error_code','error_summary','occurred_at','retryable')
class Health(Body):
    connector_code:str=Field(min_length=1,max_length=100,pattern=CODE)
    result_status:Literal['Healthy','Degraded','Failed','Unknown']
    failure_code:str|None=Field(default=None,max_length=80,pattern=CODE)
    response_time_ms:int|None=Field(default=None,ge=0,le=2147483647)
class HealthEdit(Health):
    expected:str=Field(pattern=HASH)
class Run(Body):
    integration_key:str=Field(min_length=1,max_length=100,pattern=CODE)
    direction:Literal['Import','Export','Bidirectional']
    entity_type:Literal['Employees','Attendance','Recruitment','Payroll','Documents','Other']
    processed_count:int=Field(ge=0,le=1000000000)
class RunEdit(Run):
    expected:str=Field(pattern=HASH)
class Error(Body):
    source_reference_hash:str=Field(pattern=HASH)
    error_code:str=Field(min_length=1,max_length=64,pattern=CODE)
    error_summary:Literal['Validation failed','Missing mapping','Duplicate record','External timeout','External unavailable','Permission denied','Other']
    retryable:bool=False
class ErrorEdit(Error):
    expected:str=Field(pattern=HASH)
class Review(Body):
    expected:str=Field(pattern=HASH)
class Finish(Review):
    status:Literal['Completed','Failed','Cancelled']

def check(r,expected,owner,uid,state,allowed):
    if not r:raise HTTPException(404,'Record not found')
    if token(r, H if state=='review_status' else R)!=expected:raise HTTPException(409,'Record changed; refresh first')
    if r[state]!=allowed:raise HTTPException(409,'Finalized records are protected')
    if owner and r[owner]!=uid:raise HTTPException(403,'Only the record owner may change it')

def health_values(b):
    if b.result_status=='Healthy' and b.failure_code:raise HTTPException(422,'Healthy observation cannot include a failure code')
    if b.result_status=='Failed' and not b.failure_code:raise HTTPException(422,'Failed observation requires a failure code')
    return (b.connector_code,b.result_status,b.failure_code,b.response_time_ms)

def health_row(c,rid):return c.execute('SELECT * FROM integration_connector_health_results WHERE id=?'+LOCK,(rid,)).fetchone()
def run_row(c,rid):return c.execute('SELECT * FROM integration_sync_runs WHERE id=?'+LOCK,(rid,)).fetchone()
def error_row(c,rid,eid):return c.execute('SELECT * FROM integration_sync_errors WHERE id=? AND run_id=?'+LOCK,(eid,rid)).fetchone()
def parent(c,rid,user):
    r=run_row(c,rid)
    if not r:raise HTTPException(404,'Batch not found')
    if r['status']!='Draft':raise HTTPException(409,'Finalized batch is protected')
    if r['triggered_by']!=user['id']:raise HTTPException(403,'Only the batch owner may change it')
    return r

def error_count(c,rid):return int(c.execute('SELECT COUNT(*) AS n FROM integration_sync_errors WHERE run_id=?',(rid,)).fetchone()['n'])
def update_count(c,rid):c.execute('UPDATE integration_sync_runs SET error_count=? WHERE id=?',(error_count(c,rid),rid))

@app.get('/api/integration-operations/health')
def health_list(q:str=Query('',max_length=100),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return [tagged(r,H) for r in c.execute("SELECT * FROM integration_connector_health_results WHERE connector_code LIKE ? ESCAPE '!' ORDER BY id DESC LIMIT 101 OFFSET ?",(term(q),offset)).fetchall()]
@app.post('/api/integration-operations/health',status_code=201)
def health_add(b:Health,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        rid=c.execute("INSERT INTO integration_connector_health_results(connector_code,result_status,failure_code,response_time_ms,checked_at,recorded_by,review_status) VALUES(?,?,?,?,?,?,'Open')",(*health_values(b),now(),user['id'])).lastrowid
        audit(c,user['id'],'integration.health.created',str(rid));return {'id':rid}
@app.patch('/api/integration-operations/health/{rid}')
def health_edit(rid:int,b:HealthEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);check(health_row(c,rid),b.expected,'recorded_by',user['id'],'review_status','Open')
        c.execute('UPDATE integration_connector_health_results SET connector_code=?,result_status=?,failure_code=?,response_time_ms=? WHERE id=?',(*health_values(b),rid));audit(c,user['id'],'integration.health.edited',str(rid));return {'id':rid}
@app.delete('/api/integration-operations/health/{rid}')
def health_delete(rid:int,expected:str=Query(pattern=HASH),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);check(health_row(c,rid),expected,'recorded_by',user['id'],'review_status','Open')
        c.execute('DELETE FROM integration_connector_health_results WHERE id=?',(rid,));audit(c,user['id'],'integration.health.deleted',str(rid));return {'id':rid}
@app.post('/api/integration-operations/health/{rid}/review')
def health_review(rid:int,b:Review,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=health_row(c,rid);check(r,b.expected,None,user['id'],'review_status','Open')
        if r['recorded_by']==user['id']:raise HTTPException(403,'Independent HR review required')
        c.execute("UPDATE integration_connector_health_results SET review_status='Reviewed' WHERE id=?",(rid,));audit(c,user['id'],'integration.health.reviewed',str(rid));return {'id':rid}
@app.get('/api/integration-operations/runs')
def run_list(q:str=Query('',max_length=100),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return [tagged(r,R) for r in c.execute("SELECT * FROM integration_sync_runs WHERE integration_key LIKE ? ESCAPE '!' ORDER BY id DESC LIMIT 101 OFFSET ?",(term(q),offset)).fetchall()]
@app.post('/api/integration-operations/runs',status_code=201)
def run_add(b:Run,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        rid=c.execute("INSERT INTO integration_sync_runs(integration_key,direction,entity_type,processed_count,error_count,status,triggered_by) VALUES(?,?,?,?,0,'Draft',?)",(b.integration_key,b.direction,b.entity_type,b.processed_count,user['id'])).lastrowid
        audit(c,user['id'],'integration.batch.created',str(rid));return {'id':rid}
@app.patch('/api/integration-operations/runs/{rid}')
def run_edit(rid:int,b:RunEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=parent(c,rid,user);check(r,b.expected,'triggered_by',user['id'],'status','Draft')
        n=error_count(c,rid)
        if b.processed_count<n:raise HTTPException(422,'Reported processed count cannot be below error records')
        if n and (r['integration_key'],r['direction'],r['entity_type'])!=(b.integration_key,b.direction,b.entity_type):raise HTTPException(409,'Remove draft error details before changing batch identity')
        c.execute('UPDATE integration_sync_runs SET integration_key=?,direction=?,entity_type=?,processed_count=? WHERE id=?',(b.integration_key,b.direction,b.entity_type,b.processed_count,rid));audit(c,user['id'],'integration.batch.edited',str(rid));return {'id':rid}
@app.delete('/api/integration-operations/runs/{rid}')
def run_delete(rid:int,expected:str=Query(pattern=HASH),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=parent(c,rid,user);check(r,expected,'triggered_by',user['id'],'status','Draft')
        if error_count(c,rid):raise HTTPException(409,'Remove draft error details first')
        c.execute('DELETE FROM integration_sync_runs WHERE id=?',(rid,));audit(c,user['id'],'integration.batch.deleted',str(rid));return {'id':rid}
@app.post('/api/integration-operations/runs/{rid}/finish')
def run_finish(rid:int,b:Finish,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=parent(c,rid,user);check(r,b.expected,'triggered_by',user['id'],'status','Draft')
        n=error_count(c,rid)
        if n>r['processed_count']:raise HTTPException(409,'Processed count below error count')
        c.execute('UPDATE integration_sync_runs SET status=?,finished_at=?,error_count=? WHERE id=?',(b.status,now(),n,rid));audit(c,user['id'],'integration.batch.finalized',str(rid),b.status);return {'id':rid}
@app.get('/api/integration-operations/runs/{rid}/errors')
def errors_list(rid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        if not run_row(c,rid):raise HTTPException(404,'Batch not found')
        return [tagged(r,E) for r in c.execute('SELECT * FROM integration_sync_errors WHERE run_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(rid,offset)).fetchall()]
def unique_error(c,rid,b,eid=0):
    if c.execute('SELECT id FROM integration_sync_errors WHERE run_id=? AND source_reference_hash=? AND id<>?'+LOCK,(rid,b.source_reference_hash,eid)).fetchone():raise HTTPException(409,'Duplicate source hash in this batch')
@app.post('/api/integration-operations/runs/{rid}/errors',status_code=201)
def error_add(rid:int,b:Error,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=parent(c,rid,user);unique_error(c,rid,b)
        if error_count(c,rid)>=r['processed_count']:raise HTTPException(422,'Increase reported processed count before adding more errors')
        eid=c.execute('INSERT INTO integration_sync_errors(run_id,source_reference_hash,error_code,error_summary,retryable) VALUES(?,?,?,?,?)',(rid,b.source_reference_hash,b.error_code,b.error_summary,int(b.retryable))).lastrowid
        update_count(c,rid);audit(c,user['id'],'integration.error.created',str(eid));return {'id':eid}
@app.patch('/api/integration-operations/runs/{rid}/errors/{eid}')
def error_edit(rid:int,eid:int,b:ErrorEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);parent(c,rid,user);r=error_row(c,rid,eid)
        if not r:raise HTTPException(404,'Error not found')
        if token(r,E)!=b.expected:raise HTTPException(409,'Record changed; refresh first')
        unique_error(c,rid,b,eid)
        c.execute('UPDATE integration_sync_errors SET source_reference_hash=?,error_code=?,error_summary=?,retryable=? WHERE id=?',(b.source_reference_hash,b.error_code,b.error_summary,int(b.retryable),eid));audit(c,user['id'],'integration.error.edited',str(eid));return {'id':eid}
@app.delete('/api/integration-operations/runs/{rid}/errors/{eid}')
def error_delete(rid:int,eid:int,expected:str=Query(pattern=HASH),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);parent(c,rid,user);r=error_row(c,rid,eid)
        if not r:raise HTTPException(404,'Error not found')
        if token(r,E)!=expected:raise HTTPException(409,'Record changed; refresh first')
        c.execute('DELETE FROM integration_sync_errors WHERE id=?',(eid,));update_count(c,rid);audit(c,user['id'],'integration.error.deleted',str(eid));return {'id':eid}
@app.on_event('startup')
def sqlite_schema():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS integration_connector_health_results(id INTEGER PRIMARY KEY,connector_code TEXT NOT NULL,checked_at TEXT NOT NULL,result_status TEXT NOT NULL,failure_code TEXT,response_time_ms INTEGER,recorded_by INTEGER REFERENCES employees(id),review_status TEXT NOT NULL DEFAULT 'Open',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS integration_sync_runs(id INTEGER PRIMARY KEY,integration_key TEXT NOT NULL,direction TEXT NOT NULL,entity_type TEXT NOT NULL,started_at TEXT DEFAULT CURRENT_TIMESTAMP,finished_at TEXT,status TEXT NOT NULL DEFAULT 'Running',processed_count INTEGER NOT NULL DEFAULT 0,error_count INTEGER NOT NULL DEFAULT 0,triggered_by INTEGER REFERENCES employees(id));
CREATE TABLE IF NOT EXISTS integration_sync_errors(id INTEGER PRIMARY KEY,run_id INTEGER NOT NULL REFERENCES integration_sync_runs(id) ON DELETE CASCADE,source_reference_hash TEXT NOT NULL,error_code TEXT NOT NULL,error_summary TEXT NOT NULL,occurred_at TEXT DEFAULT CURRENT_TIMESTAMP,retryable INTEGER NOT NULL DEFAULT 0);
''')
