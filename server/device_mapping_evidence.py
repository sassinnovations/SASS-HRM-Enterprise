"""HR-only opaque device mappings and externally reported batch evidence; no hardware ingestion."""
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID
from fastapi import Depends, HTTPException, Query
from pydantic import Field, field_validator, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from personnel_review_workflows import Body, now
from attendance_device_operations import device, begin
from leave_rules import lock_clause

BASE='/api/device-mapping-evidence'
KEY='manual-external-batch'

class Mapping(Body):
    device_id:int=Field(gt=0,strict=True)
    employee_id:int=Field(gt=0,strict=True)
    subject_uuid:UUID

class Revoke(Body):
    reason:str=Field(min_length=3,max_length=300)

class Batch(Body):
    device_id:int=Field(gt=0,strict=True)
    batch_key:str=Field(min_length=1,max_length=100,pattern=r'^[A-Za-z0-9_.-]+$')
    event_count:int=Field(ge=0,le=1000000,strict=True)
    accepted_count:int=Field(ge=0,le=1000000,strict=True)
    received_at:datetime
    processing_status:Literal['received','processed','failed']
    @field_validator('received_at')
    @classmethod
    def utc(cls,v):
        if v.tzinfo is None:raise ValueError('Timestamp must include a timezone')
        v=v.astimezone(timezone.utc)
        if v.year<2000 or v>datetime.now(timezone.utc):raise ValueError('Use a past or current external report time')
        return v.replace(tzinfo=None,microsecond=0)
    @model_validator(mode='after')
    def counts(self):
        if self.accepted_count>self.event_count or (self.processing_status=='received' and self.accepted_count):raise ValueError('Invalid accepted count for reported status')
        return self

@app.get(BASE+'/eligible-employees')
def eligible_employees(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    term='%'+q.replace('!','!!').replace('%','!%').replace('_','!_')+'%'
    with db() as c:return rows(c.execute("SELECT id,code,name FROM employees WHERE account_active=1 AND account_deleted_at IS NULL AND (code LIKE ? ESCAPE '!' OR name LIKE ? ESCAPE '!') ORDER BY code,id LIMIT 101 OFFSET ?",(term,term,offset)))

@app.get(BASE+'/mappings')
def list_mappings(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute('''SELECT l.id,l.device_id,d.device_code,l.employee_id,e.code AS employee_code,l.external_subject_token,l.active,l.linked_at,l.revoked_at FROM attendance_device_employee_links l JOIN attendance_device_registry d ON d.id=l.device_id JOIN employees e ON e.id=l.employee_id ORDER BY l.id DESC LIMIT 101 OFFSET ?''',(offset,)))

@app.post(BASE+'/mappings',status_code=201)
def create_mapping(body:Mapping,user=Depends(require_hr)):
    with db() as c:
        begin(c);d=device(c,body.device_id)
        if d['status']!='Active':raise HTTPException(409,'Device must be administratively active')
        emp=c.execute('SELECT id,account_active,account_deleted_at FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(body.employee_id,)).fetchone()
        if not emp or emp['account_deleted_at'] or not emp['account_active']:raise HTTPException(404,'Active employee not found')
        token=str(body.subject_uuid)
        if c.execute('SELECT id FROM attendance_device_employee_links WHERE device_id=? AND (employee_id=? OR external_subject_token=?)'+lock_clause(DB_ENGINE),(body.device_id,body.employee_id,token)).fetchone():raise HTTPException(409,'Mapping or subject already reserved, including revoked history')
        rid=c.execute('INSERT INTO attendance_device_employee_links(device_id,employee_id,external_subject_token,linked_by) VALUES(?,?,?,?)',(body.device_id,body.employee_id,token,user['id'])).lastrowid
        audit(c,user['id'],'phase45.device_mapping.created',str(rid));return {'id':rid}

@app.patch(BASE+'/mappings/{rid}/revoke')
def revoke_mapping(rid:int,body:Revoke,user=Depends(require_hr)):
    with db() as c:
        begin(c)
        r=c.execute('SELECT active FROM attendance_device_employee_links WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
        if not r:raise HTTPException(404,'Mapping not found')
        if not r['active']:raise HTTPException(409,'Mapping already revoked')
        c.execute('UPDATE attendance_device_employee_links SET active=0,revoked_at=? WHERE id=?',(now(),rid))
        audit(c,user['id'],'phase45.device_mapping.revoked',str(rid),body.reason);return {'id':rid}

@app.get(BASE+'/batches')
def list_batches(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute('''SELECT b.id,b.device_id,d.device_code,b.batch_key,b.event_count,b.accepted_count,b.received_at,b.processing_status FROM attendance_device_ingestion_batches b LEFT JOIN attendance_device_registry d ON d.id=b.device_id ORDER BY b.id DESC LIMIT 101 OFFSET ?''',(offset,)))

@app.post(BASE+'/batches',status_code=201)
def record_batch(body:Batch,user=Depends(require_hr)):
    with db() as c:
        begin(c);device(c,body.device_id)
        if c.execute('SELECT id FROM attendance_device_ingestion_batches WHERE device_id=? AND batch_key=?'+lock_clause(DB_ENGINE),(body.device_id,body.batch_key)).fetchone():raise HTTPException(409,'Batch reference already recorded')
        stamp=body.received_at.isoformat(sep=' ',timespec='seconds')
        cp=c.execute('SELECT id,last_sync_at FROM attendance_device_sync_checkpoints WHERE device_id=? AND checkpoint_key=?'+lock_clause(DB_ENGINE),(body.device_id,KEY)).fetchone()
        if cp and cp['last_sync_at'] and str(cp['last_sync_at'])[:19]==stamp:raise HTTPException(409,'A report already occupies this checkpoint time')
        rid=c.execute('INSERT INTO attendance_device_ingestion_batches(device_id,batch_key,event_count,accepted_count,received_at,processing_status) VALUES(?,?,?,?,?,?)',(body.device_id,body.batch_key,body.event_count,body.accepted_count,stamp,body.processing_status)).lastrowid
        state={'received':'pending','processed':'ok','failed':'error'}[body.processing_status]
        if not cp:
            c.execute('INSERT INTO attendance_device_sync_checkpoints(device_id,checkpoint_key,last_sync_at,sync_state) VALUES(?,?,?,?)',(body.device_id,KEY,stamp,state))
        elif not cp['last_sync_at'] or str(cp['last_sync_at'])[:19]<stamp:
            c.execute('UPDATE attendance_device_sync_checkpoints SET last_sync_at=?,sync_state=? WHERE id=?',(stamp,state,cp['id']))
        audit(c,user['id'],'phase45.external_batch.recorded',str(rid));return {'id':rid}

@app.get(BASE+'/checkpoints')
def list_checkpoints(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute('''SELECT c.id,c.device_id,d.device_code,c.last_sync_at,c.sync_state FROM attendance_device_sync_checkpoints c JOIN attendance_device_registry d ON d.id=c.device_id WHERE c.checkpoint_key=? ORDER BY c.id DESC LIMIT 101 OFFSET ?''',(KEY,offset)))

@app.on_event('startup')
def init_phase45():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS attendance_device_employee_links(id INTEGER PRIMARY KEY,device_id BIGINT NOT NULL REFERENCES attendance_device_registry(id),employee_id BIGINT NOT NULL REFERENCES employees(id),external_subject_token VARCHAR(191) NOT NULL,linked_by BIGINT NOT NULL REFERENCES employees(id),linked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,active INTEGER NOT NULL DEFAULT 1,revoked_at TEXT,UNIQUE(device_id,external_subject_token),UNIQUE(device_id,employee_id));
CREATE TABLE IF NOT EXISTS attendance_device_ingestion_batches(id INTEGER PRIMARY KEY,device_id BIGINT REFERENCES attendance_device_registry(id) ON DELETE SET NULL,batch_key VARCHAR(100) NOT NULL COLLATE NOCASE,event_count INTEGER NOT NULL,accepted_count INTEGER NOT NULL,received_at TEXT NOT NULL,processing_status VARCHAR(24) NOT NULL DEFAULT 'received',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(device_id,batch_key));
CREATE TABLE IF NOT EXISTS attendance_device_sync_checkpoints(id INTEGER PRIMARY KEY,device_id BIGINT NOT NULL REFERENCES attendance_device_registry(id),checkpoint_key VARCHAR(191) NOT NULL,last_sync_at TEXT,last_event_at TEXT,sync_state VARCHAR(24) NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(device_id,checkpoint_key));
''')
