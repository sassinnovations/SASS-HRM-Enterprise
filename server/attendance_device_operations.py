"""Administrative device inventory, maintenance cases and manual UTC clock observations.
No device credentials, biometric templates, ingestion, or automatic attendance changes.
"""
import sqlite3
from datetime import datetime, timezone, timedelta
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, field_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from personnel_review_workflows import Body, now
from leave_rules import write_lock, lock_clause

BASE='/api/attendance-device-operations'

class Device(Body):
    device_code:str=Field(min_length=1,max_length=64,pattern=r'^[A-Za-z0-9_.-]+$')
    device_type:Literal['fingerprint','iris','face','card','other']
    display_name:str=Field(min_length=1,max_length=191)
    location:str=Field(min_length=1,max_length=191)
    vendor:str=Field(default='',max_length=191)

class DeviceEdit(Device):
    status:Literal['Active','Inactive']
    expected:Device
    expected_status:Literal['Active','Inactive']

class Maintenance(Body):
    device_id:int=Field(gt=0,strict=True)
    fault_code:str=Field(min_length=1,max_length=80,pattern=r'^[A-Za-z0-9_.-]+$')
    severity:Literal['Low','Medium','High','Critical']

class CaseAction(Body):
    action:Literal['assign','resolve','cancel']
    note:str=Field(min_length=3,max_length=191)

class Drift(Body):
    device_id:int=Field(gt=0,strict=True)
    observed_at:datetime
    drift_seconds:int=Field(ge=-86400,le=86400,strict=True)
    threshold_seconds:int=Field(ge=0,le=3600,strict=True)
    @field_validator('observed_at')
    @classmethod
    def utc_time(cls,v):
        if v.tzinfo is None:raise ValueError('Observation must include a timezone')
        v=v.astimezone(timezone.utc)
        if v.year<2000 or v>datetime.now(timezone.utc)+timedelta(minutes=5):raise ValueError('Observation is outside the allowed time range')
        return v.replace(tzinfo=None)

class DriftReview(Body):
    status:Literal['Reviewed','Investigated']
    note:str=Field(min_length=3,max_length=600)

DEVICE_FIELDS='id,device_code,device_type,display_name,location,status,vendor,registered_by,registered_at,last_seen_at'
def device(c,rid):
    r=c.execute('SELECT '+DEVICE_FIELDS+' FROM attendance_device_registry WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
    if not r:raise HTTPException(404,'Device not found')
    return r

def begin(c):write_lock(c,DB_ENGINE)

@app.get(BASE+'/devices')
def devices(offset:int=Query(0,ge=0),q:str=Query('',max_length=191),user=Depends(require_hr)):
    term='%'+q.strip().replace('!','!!').replace('%','!%').replace('_','!_')+'%'
    with db() as c:return rows(c.execute("SELECT "+DEVICE_FIELDS+" FROM attendance_device_registry WHERE device_code LIKE ? ESCAPE '!' OR display_name LIKE ? ESCAPE '!' OR location LIKE ? ESCAPE '!' ORDER BY id DESC LIMIT 101 OFFSET ?",(term,term,term,offset)))

@app.post(BASE+'/devices',status_code=201)
def register(body:Device,user=Depends(require_hr)):
    with db() as c:
        begin(c)
        if c.execute('SELECT id FROM attendance_device_registry WHERE device_code=?'+lock_clause(DB_ENGINE),(body.device_code,)).fetchone():raise HTTPException(409,'Device code already registered')
        try:
            rid=c.execute('INSERT INTO attendance_device_registry(device_code,device_type,display_name,location,vendor,registered_by) VALUES(?,?,?,?,?,?)',(body.device_code,body.device_type,body.display_name,body.location,body.vendor,user['id'])).lastrowid
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409,'Device registration conflicts with existing data') from exc
        audit(c,user['id'],'phase39.device.registered',str(rid));return {'id':rid}

@app.patch(BASE+'/devices/{rid}')
def update(rid:int,body:DeviceEdit,user=Depends(require_hr)):
    with db() as c:
        begin(c);r=device(c,rid)
        if any(r[k]!=v for k,v in body.expected.model_dump().items()) or r['status']!=body.expected_status:raise HTTPException(409,'Device changed; refresh and retry')
        if body.device_code!=r['device_code']:raise HTTPException(422,'Device code is immutable')
        c.execute('UPDATE attendance_device_registry SET device_type=?,display_name=?,location=?,vendor=?,status=? WHERE id=?',(body.device_type,body.display_name,body.location,body.vendor,body.status,rid))
        audit(c,user['id'],'phase39.device.updated',str(rid));return {'id':rid}

@app.delete(BASE+'/devices/{rid}')
def delete_unused_device(rid:int,confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        begin(c);r=device(c,rid)
        if r['status']!='Inactive':raise HTTPException(409,'Deactivate the device before deletion')
        if r['last_seen_at']:raise HTTPException(409,'Device has recorded activity; retain it inactive')
        for table in ('attendance_device_employee_links','attendance_device_maintenance_cases','attendance_device_clock_drift_logs','attendance_device_sync_checkpoints','attendance_device_ingestion_batches'):
            if c.execute(f'SELECT id FROM {table} WHERE device_id=? LIMIT 1'+lock_clause(DB_ENGINE),(rid,)).fetchone():raise HTTPException(409,'Device has linked history; retain it inactive')
        try:c.execute('DELETE FROM attendance_device_registry WHERE id=?',(rid,))
        except sqlite3.IntegrityError as exc:raise HTTPException(409,'Device has linked records') from exc
        audit(c,user['id'],'phase46.device.deleted',str(rid));return {'id':rid}

@app.get(BASE+'/maintenance')
def maintenance(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute('SELECT m.id,m.device_id,d.device_code,m.fault_code,m.severity,m.case_status,m.reported_by,m.assigned_to,m.resolved_at,m.resolution_reference,m.created_at FROM attendance_device_maintenance_cases m JOIN attendance_device_registry d ON d.id=m.device_id ORDER BY m.id DESC LIMIT 101 OFFSET ?',(offset,)))

@app.post(BASE+'/maintenance',status_code=201)
def create_case(body:Maintenance,user=Depends(require_hr)):
    with db() as c:
        begin(c);device(c,body.device_id)
        if c.execute("SELECT id FROM attendance_device_maintenance_cases WHERE device_id=? AND fault_code=? AND case_status IN ('Open','Assigned')"+lock_clause(DB_ENGINE),(body.device_id,body.fault_code)).fetchone():raise HTTPException(409,'An active case already exists for this fault')
        rid=c.execute('INSERT INTO attendance_device_maintenance_cases(device_id,fault_code,severity,reported_by) VALUES(?,?,?,?)',(body.device_id,body.fault_code,body.severity,user['id'])).lastrowid
        audit(c,user['id'],'phase39.maintenance.created',str(rid));return {'id':rid}

@app.patch(BASE+'/maintenance/{rid}')
def case_action(rid:int,body:CaseAction,user=Depends(require_hr)):
    with db() as c:
        begin(c)
        r=c.execute('SELECT case_status,reported_by,assigned_to FROM attendance_device_maintenance_cases WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
        if not r:raise HTTPException(404,'Case not found')
        if r['case_status'] not in ('Open','Assigned'):raise HTTPException(409,'Case finalized')
        if body.action=='assign':
            if r['case_status']!='Open':raise HTTPException(409,'Already assigned')
            c.execute("UPDATE attendance_device_maintenance_cases SET case_status='Assigned',assigned_to=? WHERE id=?",(user['id'],rid))
        elif body.action=='resolve':
            if r['case_status']!='Assigned':raise HTTPException(409,'Assign the case first')
            if r['assigned_to']!=user['id']:raise HTTPException(403,'Only the assignee may resolve')
            c.execute("UPDATE attendance_device_maintenance_cases SET case_status='Resolved',resolved_at=?,resolution_reference=? WHERE id=?",(now(),body.note,rid))
        else:
            if r['case_status']!='Open':raise HTTPException(409,'Assigned case must be resolved')
            if r['reported_by']!=user['id']:raise HTTPException(403,'Only the reporter may cancel')
            c.execute("UPDATE attendance_device_maintenance_cases SET case_status='Cancelled',resolved_at=?,resolution_reference=? WHERE id=?",(now(),body.note,rid))
        audit(c,user['id'],'phase39.maintenance.'+body.action,str(rid),body.note);return {'id':rid}

@app.get(BASE+'/drift')
def drift_logs(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        result=rows(c.execute('SELECT l.id,l.device_id,d.device_code,l.observed_at,l.drift_seconds,l.threshold_seconds,l.investigation_status,l.reviewed_by,l.reviewed_at,l.created_at FROM attendance_device_clock_drift_logs l JOIN attendance_device_registry d ON d.id=l.device_id ORDER BY l.id DESC LIMIT 101 OFFSET ?',(offset,)))
        for r in result:r['outside_threshold']=abs(r['drift_seconds'])>r['threshold_seconds']
        return result

@app.post(BASE+'/drift',status_code=201)
def create_drift(body:Drift,user=Depends(require_hr)):
    with db() as c:
        begin(c);device(c,body.device_id);stamp=body.observed_at.isoformat(sep=' ',timespec='microseconds')
        if c.execute('SELECT id FROM attendance_device_clock_drift_logs WHERE device_id=? AND observed_at=?'+lock_clause(DB_ENGINE),(body.device_id,stamp)).fetchone():raise HTTPException(409,'Observation already recorded for this device and time')
        rid=c.execute('INSERT INTO attendance_device_clock_drift_logs(device_id,observed_at,drift_seconds,threshold_seconds) VALUES(?,?,?,?)',(body.device_id,stamp,body.drift_seconds,body.threshold_seconds)).lastrowid
        audit(c,user['id'],'phase39.drift.created',str(rid));return {'id':rid}

@app.patch(BASE+'/drift/{rid}')
def review_drift(rid:int,body:DriftReview,user=Depends(require_hr)):
    with db() as c:
        begin(c)
        r=c.execute('SELECT investigation_status,drift_seconds,threshold_seconds FROM attendance_device_clock_drift_logs WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
        if not r:raise HTTPException(404,'Observation not found')
        if r['investigation_status']!='Open':raise HTTPException(409,'Observation already finalized')
        if abs(r['drift_seconds'])>r['threshold_seconds'] and body.status!='Investigated':raise HTTPException(422,'Out-of-threshold observation requires investigation')
        c.execute('UPDATE attendance_device_clock_drift_logs SET investigation_status=?,reviewed_by=?,reviewed_at=? WHERE id=?',(body.status,user['id'],now(),rid))
        audit(c,user['id'],'phase39.drift.'+body.status.lower(),str(rid),body.note);return {'id':rid}

@app.on_event('startup')
def init_phase39():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS attendance_device_registry(id INTEGER PRIMARY KEY,device_code VARCHAR(64) NOT NULL COLLATE NOCASE UNIQUE,device_type VARCHAR(24) NOT NULL,display_name VARCHAR(191) NOT NULL,location VARCHAR(191) NOT NULL,status VARCHAR(24) NOT NULL DEFAULT 'Inactive',vendor VARCHAR(191) NOT NULL DEFAULT '',registered_by BIGINT REFERENCES employees(id),registered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,last_seen_at TEXT,key_reference VARCHAR(191) NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS attendance_device_maintenance_cases(id INTEGER PRIMARY KEY,device_id BIGINT NOT NULL REFERENCES attendance_device_registry(id),fault_code VARCHAR(80) NOT NULL COLLATE NOCASE,severity VARCHAR(20) NOT NULL DEFAULT 'Medium',case_status VARCHAR(24) NOT NULL DEFAULT 'Open',reported_by BIGINT NOT NULL REFERENCES employees(id),assigned_to BIGINT REFERENCES employees(id),resolved_at TEXT,resolution_reference VARCHAR(191),created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS attendance_device_clock_drift_logs(id INTEGER PRIMARY KEY,device_id BIGINT NOT NULL REFERENCES attendance_device_registry(id),observed_at TEXT NOT NULL,drift_seconds INT NOT NULL,threshold_seconds INT NOT NULL DEFAULT 60 CHECK(threshold_seconds>=0),investigation_status VARCHAR(24) NOT NULL DEFAULT 'Open',reviewed_by BIGINT REFERENCES employees(id),reviewed_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
