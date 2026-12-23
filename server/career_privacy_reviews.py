"""Phase 28: HR-recorded certificate, mobility and privacy request workflows."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import ConfigDict, Field, ValidationError, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause, leave_today
from personnel_review_workflows import Body, employee, pending, now
from payroll_attendance_reviews import Dated, duplicate

base='/api/personnel-reviews'












Category=Literal['Contact details','Employment details','Identity details','Other']
CorrectionStatus=Literal['Submitted','Resolved','Rejected','Cancelled']
class Correction(Body):
    data_category:Category
    request_reason:str=Field(min_length=1,max_length=1000)
class CorrectionSnapshot(Correction):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=False)
class CorrectionEdit(Body):
    request_reason:str=Field(min_length=1,max_length=1000)
    expected:CorrectionSnapshot
class CorrectionDecision(Body):
    request_status:Literal['Resolved','Rejected','Cancelled']
    correction_reference:str=Field(default='',max_length=191,pattern=r'^(?:[A-Za-z][A-Za-z0-9_-]*)?$')
    source_corrected:bool=Field(default=False,strict=True)
    expected:CorrectionSnapshot
    @model_validator(mode='after')
    def reference(self):
        if self.request_status=='Resolved' and (not self.correction_reference or not self.source_corrected):
            raise ValueError('Confirm the source was corrected separately and provide an opaque evidence reference')
        if self.request_status!='Resolved' and (self.correction_reference or self.source_corrected):
            raise ValueError('Correction evidence is for a resolution only')
        return self

class CorrectionView(Body):
    status:CorrectionStatus|None=None
    category:Category|None=None
    queue:Literal['all','mine','review']='all'
    sort:Literal['newest','oldest']='newest'
    page_size:Literal[10,25,50]=25
    @model_validator(mode='after')
    def queue_status(self):
        if self.queue=='review' and self.status not in (None,'Submitted'):
            raise ValueError('The awaiting-review queue contains submitted requests only')
        return self
class CorrectionViewUpdate(Body):
    settings:CorrectionView
    expected:CorrectionView
CORRECTION_VIEW_KEY='employee_correction_review'
def read_correction_view(c,uid):
    r=c.execute('SELECT settings_json FROM employee_service_view_settings WHERE employee_id=? AND module=?',
                (uid,CORRECTION_VIEW_KEY)).fetchone()
    if r:
        try:return CorrectionView.model_validate_json(r['settings_json'])
        except (ValidationError,TypeError):pass
    return CorrectionView()

@app.get(base+'/correction-view')
def get_correction_view(user=Depends(require_hr)):
    with db() as c:return read_correction_view(c,user['id'])

@app.put(base+'/correction-view')
def put_correction_view(body:CorrectionViewUpdate,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        c.execute('SELECT id FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(user['id'],)).fetchone()
        if read_correction_view(c,user['id'])!=body.expected:raise HTTPException(409,'Saved view changed; reload before saving')
        if body.settings==CorrectionView():
            c.execute('DELETE FROM employee_service_view_settings WHERE employee_id=? AND module=?',(user['id'],CORRECTION_VIEW_KEY))
        else:
            c.execute("""INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(?,?,?)
                ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json""",
                (user['id'],CORRECTION_VIEW_KEY,body.settings.model_dump_json()))
        return body.settings

@app.get(base+'/privacy-corrections/{eid}')
def list_corrections(eid:int,offset:int=Query(0,ge=0,le=10000000),limit:int=Query(100,ge=1,le=100),
                     status:CorrectionStatus|None=None,category:Category|None=None,queue:Literal['all','mine','review']='all',
                     sort:Literal['newest','oldest']='newest',user=Depends(require_hr)):
    with db() as c:
        employee(c,eid);where=['r.employee_id=?'];params=[eid]
        if status:where.append('r.request_status=?');params.append(status)
        if category:where.append('r.data_category=?');params.append(category)
        if queue=='mine':where.append('r.assigned_to=?');params.append(user['id'])
        elif queue=='review':
            where.extend(["r.request_status='Submitted'",'r.employee_id<>?','(r.assigned_to IS NULL OR r.assigned_to<>?)'])
            params.extend([user['id'],user['id']])
        order='r.id ASC' if sort=='oldest' else 'r.id DESC'
        return rows(c.execute(f"""SELECT r.id,r.data_category,r.request_reason,r.request_status,r.correction_reference,
            r.assigned_to,r.resolved_by,a.name AS recorder_name,v.name AS reviewer_name,r.resolved_at,r.created_at
            FROM privacy_data_correction_requests r LEFT JOIN employees a ON a.id=r.assigned_to
            LEFT JOIN employees v ON v.id=r.resolved_by WHERE {' AND '.join(where)} ORDER BY {order} LIMIT ? OFFSET ?""",
            [*params,limit+1,offset]))

@app.post(base+'/privacy-corrections/{eid}',status_code=201)
def create_correction(eid:int,body:Correction,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        duplicate(c,"SELECT id FROM privacy_data_correction_requests WHERE employee_id=? AND data_category=? AND request_status='Submitted'",(eid,body.data_category))
        rid=c.execute('INSERT INTO privacy_data_correction_requests(employee_id,data_category,request_reason,assigned_to) VALUES(?,?,?,?)',(eid,body.data_category,body.request_reason,user['id'])).lastrowid
        audit(c,user['id'],'phase28.privacy.created',f'{eid}:{rid}');return {'id':rid}

def pending_correction(c,eid,rid,expected):
    r=c.execute('SELECT assigned_to,request_status,data_category,request_reason FROM privacy_data_correction_requests WHERE employee_id=? AND id=?'+lock_clause(DB_ENGINE),(eid,rid)).fetchone()
    pending(r,'request_status','Submitted')
    if (r['data_category'],r['request_reason'])!=(expected.data_category,expected.request_reason):
        raise HTTPException(409,'The request changed; reload the current summary before continuing')
    return r

@app.patch(base+'/privacy-corrections/{eid}/{rid}')
def edit_correction(eid:int,rid:int,body:CorrectionEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=pending_correction(c,eid,rid,body.expected)
        if r['assigned_to']!=user['id']:raise HTTPException(403,'Only the recording HR administrator may edit the pending summary')
        if body.request_reason!=r['request_reason']:
            c.execute('UPDATE privacy_data_correction_requests SET request_reason=? WHERE id=? AND employee_id=?',(body.request_reason,rid,eid))
            audit(c,user['id'],'phase59.privacy.edited',f'{eid}:{rid}')
        return {'id':rid}

@app.put(base+'/privacy-corrections/{eid}/{rid}')
def decide_correction(eid:int,rid:int,body:CorrectionDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=pending_correction(c,eid,rid,body.expected)
        if body.request_status=='Cancelled':
            if user['id']!=r['assigned_to']:raise HTTPException(403,'Only the recording HR administrator may cancel the request')
        elif user['id'] in (eid,r['assigned_to']):
            raise HTTPException(403,'An independent HR administrator must review the request')
        c.execute('UPDATE privacy_data_correction_requests SET request_status=?,correction_reference=?,resolved_by=?,resolved_at=? WHERE id=? AND employee_id=?',
                  (body.request_status,body.correction_reference or None,user['id'],now(),rid,eid))
        audit(c,user['id'],'phase28.privacy.finalized',f'{eid}:{rid}',body.request_status);return {'id':rid}

@app.get(base+'/privacy-corrections/{eid}/{rid}/history')
def correction_history(eid:int,rid:int,user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        if not c.execute('SELECT 1 FROM privacy_data_correction_requests WHERE employee_id=? AND id=?',(eid,rid)).fetchone():
            raise HTTPException(404,'Correction request not found')
        return rows(c.execute("""SELECT a.id,a.action,a.details AS outcome,a.created_at,e.name AS actor FROM audit_events a
            LEFT JOIN employees e ON e.id=a.actor_id WHERE a.target=? AND
            a.action IN ('phase28.privacy.created','phase59.privacy.edited','phase28.privacy.finalized')
            ORDER BY a.id DESC LIMIT 100""",(f'{eid}:{rid}',)))

@app.on_event('startup')
def initialize_phase28():
    if DB_ENGINE!='sqlite':return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS privacy_data_correction_requests (id INTEGER PRIMARY KEY,employee_id BIGINT NOT NULL REFERENCES employees(id),data_category VARCHAR(64) NOT NULL,correction_reference VARCHAR(191),request_reason VARCHAR(1000) NOT NULL,request_status VARCHAR(24) NOT NULL DEFAULT 'Submitted',assigned_to BIGINT REFERENCES employees(id),resolved_by BIGINT REFERENCES employees(id),resolved_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
