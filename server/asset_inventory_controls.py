"""Phase 33: physical inventory observations and independent disposal decisions."""
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from personnel_review_workflows import Body, pending, now
from leave_rules import write_lock, lock_clause

base='/api/asset-inventory'
class Session(Body):
    session_label:str=Field(min_length=1,max_length=191)
    location_code:str=Field(min_length=1,max_length=120)
class Observation(Body):
    asset_id:int=Field(gt=0,strict=True)
    observed_condition:Literal['Good','Damaged','Missing','Unverified']
    observed_location:str=Field(default='',max_length=120)
    variance_reason:str=Field(default='',max_length=500)
    @model_validator(mode='after')
    def validate_observation(self):
        if self.observed_condition!='Missing' and not self.observed_location:raise ValueError('Observed location is required')
        if self.observed_condition!='Good' and not self.variance_reason:raise ValueError('Explain the variance')
        return self
class SessionDecision(Body):
    session_status:Literal['Confirmed','Cancelled']
class Disposal(Body):
    asset_id:int=Field(gt=0,strict=True)
    disposal_reason_code:Literal['Obsolete','Damaged','End of life','Other']
class DisposalDecision(Body):
    request_status:Literal['Approved','Rejected','Cancelled']

def session(c,sid,lock=False):
    r=c.execute('SELECT id,session_status,started_by FROM asset_stocktake_sessions WHERE id=?'+(lock_clause(DB_ENGINE) if lock else ''),(sid,)).fetchone()
    if not r:raise HTTPException(404,'Stocktake session not found')
    return r

def asset(c,aid):
    r=c.execute('SELECT id,status FROM assets WHERE id=?'+lock_clause(DB_ENGINE),(aid,)).fetchone()
    if not r:raise HTTPException(422,'Asset not found')
    return r

@app.get(base+'/assets')
def lookup(search:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    term='%'+search+'%'
    with db() as c:return rows(c.execute('SELECT id,asset_name AS name,serial_number AS code,status FROM assets WHERE asset_name LIKE ? OR serial_number LIKE ? ORDER BY asset_name,id LIMIT 101 OFFSET ?',(term,term,offset)))

@app.get(base+'/sessions')
def sessions(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute('SELECT s.*, (SELECT COUNT(*) FROM asset_stocktake_items i WHERE i.session_id=s.id) AS item_count FROM asset_stocktake_sessions s ORDER BY s.id DESC LIMIT 101 OFFSET ?',(offset,)))
@app.post(base+'/sessions',status_code=201)
def add_session(body:Session,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        sid=c.execute('INSERT INTO asset_stocktake_sessions(session_label,location_code,started_by) VALUES(?,?,?)',(body.session_label,body.location_code,user['id'])).lastrowid
        audit(c,user['id'],'phase33.stocktake.created',str(sid));return {'id':sid}
@app.get(base+'/sessions/{sid}/items')
def items(sid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        session(c,sid)
        return rows(c.execute('SELECT i.*,a.asset_name,a.serial_number FROM asset_stocktake_items i JOIN assets a ON a.id=i.asset_id WHERE i.session_id=? ORDER BY i.id DESC LIMIT 101 OFFSET ?',(sid,offset)))
@app.post(base+'/sessions/{sid}/items',status_code=201)
def observe(sid:int,body:Observation,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);pending(session(c,sid,True),'session_status','Draft');asset(c,body.asset_id)
        if c.execute('SELECT id FROM asset_stocktake_items WHERE session_id=? AND asset_id=?',(sid,body.asset_id)).fetchone():raise HTTPException(409,'Asset already counted; edit its observation instead')
        rid=c.execute('INSERT INTO asset_stocktake_items(session_id,asset_id,observed_condition,observed_location,variance_reason,counted_by,counted_at) VALUES(?,?,?,?,?,?,?)',(sid,body.asset_id,body.observed_condition,body.observed_location,body.variance_reason,user['id'],now())).lastrowid
        audit(c,user['id'],'phase33.stocktake.observed',f'{sid}:{rid}');return {'id':rid}
@app.put(base+'/sessions/{sid}/items/{rid}')
def edit_observation(sid:int,rid:int,body:Observation,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);pending(session(c,sid,True),'session_status','Draft')
        r=c.execute('SELECT asset_id FROM asset_stocktake_items WHERE id=? AND session_id=?'+lock_clause(DB_ENGINE),(rid,sid)).fetchone()
        if not r:raise HTTPException(404,'Observation not found')
        if r['asset_id']!=body.asset_id:raise HTTPException(422,'Cannot change counted asset')
        c.execute('UPDATE asset_stocktake_items SET observed_condition=?,observed_location=?,variance_reason=?,counted_by=?,counted_at=? WHERE id=? AND session_id=?',(body.observed_condition,body.observed_location,body.variance_reason,user['id'],now(),rid,sid))
        audit(c,user['id'],'phase33.stocktake.corrected',f'{sid}:{rid}');return {'id':rid}
@app.put(base+'/sessions/{sid}')
def close_session(sid:int,body:SessionDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=session(c,sid,True);pending(r,'session_status','Draft')
        if body.session_status=='Confirmed':
            if r['started_by']==user['id']:raise HTTPException(403,'Independent stocktake reviewer required')
            if not c.execute('SELECT id FROM asset_stocktake_items WHERE session_id=? LIMIT 1',(sid,)).fetchone():raise HTTPException(409,'Count at least one asset')
            if c.execute("SELECT id FROM asset_stocktake_items WHERE session_id=? AND (observed_condition='Unverified' OR counted_by IS NULL) LIMIT 1",(sid,)).fetchone():raise HTTPException(409,'Resolve unverified observations before confirmation')
        c.execute('UPDATE asset_stocktake_sessions SET session_status=?,confirmed_by=?,closed_at=? WHERE id=?',(body.session_status,user['id'] if body.session_status=='Confirmed' else None,now(),sid))
        audit(c,user['id'],'phase33.stocktake.closed',str(sid),body.session_status);return {'id':sid}

@app.get(base+'/disposals')
def disposals(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute('SELECT d.*,a.asset_name,a.serial_number FROM asset_disposal_approvals d JOIN assets a ON a.id=d.asset_id ORDER BY d.id DESC LIMIT 101 OFFSET ?',(offset,)))
@app.post(base+'/disposals',status_code=201)
def request_disposal(body:Disposal,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);asset(c,body.asset_id)
        if c.execute("SELECT id FROM asset_disposal_approvals WHERE asset_id=? AND request_status IN ('Pending','Approved')",(body.asset_id,)).fetchone():raise HTTPException(409,'Asset already has a pending or approved disposal decision')
        rid=c.execute('INSERT INTO asset_disposal_approvals(asset_id,disposal_reason_code,requested_by) VALUES(?,?,?)',(body.asset_id,body.disposal_reason_code,user['id'])).lastrowid
        audit(c,user['id'],'phase33.disposal.requested',str(rid));return {'id':rid}
@app.put(base+'/disposals/{rid}')
def decide_disposal(rid:int,body:DisposalDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        r=c.execute('SELECT request_status,requested_by FROM asset_disposal_approvals WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone();pending(r,'request_status','Pending')
        if body.request_status!='Cancelled' and r['requested_by']==user['id']:raise HTTPException(403,'Independent HR approval required')
        c.execute('UPDATE asset_disposal_approvals SET request_status=?,approved_by=?,approved_at=? WHERE id=?',(body.request_status,user['id'] if body.request_status=='Approved' else None,now() if body.request_status=='Approved' else None,rid))
        audit(c,user['id'],'phase33.disposal.decided',str(rid),body.request_status);return {'id':rid}

@app.on_event('startup')
def initialize_phase33():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS asset_stocktake_sessions(id INTEGER PRIMARY KEY,session_label VARCHAR(191) NOT NULL,location_code VARCHAR(120) NOT NULL DEFAULT '',session_status VARCHAR(24) NOT NULL DEFAULT 'Draft',started_by BIGINT NOT NULL REFERENCES employees(id),confirmed_by BIGINT REFERENCES employees(id),started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,closed_at TEXT);
CREATE TABLE IF NOT EXISTS asset_stocktake_items(id INTEGER PRIMARY KEY,session_id BIGINT NOT NULL REFERENCES asset_stocktake_sessions(id),asset_id BIGINT NOT NULL REFERENCES assets(id),observed_condition VARCHAR(32) NOT NULL DEFAULT 'Unverified',observed_location VARCHAR(120) NOT NULL DEFAULT '',variance_reason VARCHAR(500) NOT NULL DEFAULT '',counted_by BIGINT REFERENCES employees(id),counted_at TEXT,UNIQUE(session_id,asset_id));
CREATE TABLE IF NOT EXISTS asset_disposal_approvals(id INTEGER PRIMARY KEY,asset_id BIGINT NOT NULL REFERENCES assets(id),disposal_reason_code VARCHAR(80) NOT NULL,request_status VARCHAR(24) NOT NULL DEFAULT 'Pending',requested_by BIGINT NOT NULL REFERENCES employees(id),approved_by BIGINT REFERENCES employees(id),approved_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
