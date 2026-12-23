"""Versioned personal HRIS import templates and advisory privacy review registers."""
import json
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import ConfigDict, Field, ValidationError, field_validator, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from governance_controls import begin, check_decision, Decision
from personnel_review_workflows import Body, now
from data_quality_import import FIELDS, REQUIRED
from leave_rules import lock_clause

BASE='/api/import-privacy-controls'
HoldResource=Literal['employee_records','candidate_records']
class Hold(Body):
    resource_type:HoldResource
    resource_id:int=Field(gt=0,strict=True)
    reason:str=Field(min_length=5,max_length=1000)
class HoldSnapshot(Hold):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=False)
    reason:str=Field(min_length=1,max_length=1000)
class HoldEdit(Body):
    reason:str=Field(min_length=5,max_length=1000)
    expected:HoldSnapshot
class HoldDecision(Decision):
    expected:HoldSnapshot

HoldStatus=Literal['All','Pending','Approved','Rejected','Cancelled']
HoldQueue=Literal['all','mine','review']
HoldSort=Literal['newest','oldest']
HOLD_VIEW_KEY='advisory_hold_review'

def review_dates_valid(start,last):
    return all(v is None or date(2000,1,1)<=v<=date(2100,12,31) for v in (start,last)) and (not start or not last or start<=last)


class ReviewDates(Body):
    date_from:date|None=None
    date_to:date|None=None

    @model_validator(mode='after')
    def dates_in_order(self):
        if not review_dates_valid(self.date_from,self.date_to):
            raise ValueError('Choose an ordered date range between 2000 and 2100')
        return self


def add_review_dates(filters,args,alias,start,last):
    if not review_dates_valid(start,last):
        raise HTTPException(422,'Choose an ordered date range between 2000 and 2100')
    if start:
        filters.append(f'DATE({alias}.created_at)>=?');args.append(start.isoformat())
    if last:
        filters.append(f'DATE({alias}.created_at)<=?');args.append(last.isoformat())


class HoldView(ReviewDates):
    status:HoldStatus='All'
    queue:HoldQueue='all'
    sort:HoldSort='newest'
    page_size:Literal[10,25,50]=25
    resource:HoldResource|None=None

    @model_validator(mode='after')
    def queue_status(self):
        if self.queue=='review' and self.status not in ('All','Pending'):
            raise ValueError('The awaiting-review queue only includes pending requests')
        return self

class HoldViewUpdate(Body):
    settings:HoldView
    expected:HoldView

def read_hold_view(c,uid):
    r=c.execute('SELECT settings_json FROM employee_service_view_settings WHERE employee_id=? AND module=?',
                (uid,HOLD_VIEW_KEY)).fetchone()
    if not r:return HoldView()
    try:
        return HoldView.model_validate_json(r['settings_json'])
    except (ValidationError,TypeError):
        return HoldView()

ExportScope=Literal['profile','attendance','leave','payroll','documents']
class Export(Body):
    employee_id:int=Field(gt=0,strict=True)
    export_scope:ExportScope
    purpose:str=Field(min_length=5,max_length=500)

class ExportSnapshot(Export):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=False)
    purpose:str=Field(min_length=1,max_length=500)

class ExportEdit(Body):
    purpose:str=Field(min_length=5,max_length=500)
    expected:ExportSnapshot

class ExportDecision(Decision):
    expected:ExportSnapshot

EXPORT_VIEW_KEY='employee_export_review'
class ExportView(ReviewDates):
    status:HoldStatus='All'
    queue:HoldQueue='all'
    sort:HoldSort='newest'
    page_size:Literal[10,25,50]=25
    scope:ExportScope|None=None

    @model_validator(mode='after')
    def queue_status(self):
        if self.queue=='review' and self.status not in ('All','Pending'):
            raise ValueError('The awaiting-review queue only includes pending requests')
        return self

class ExportViewUpdate(Body):
    settings:ExportView
    expected:ExportView

def read_export_view(c,uid):
    r=c.execute('SELECT settings_json FROM employee_service_view_settings WHERE employee_id=? AND module=?',
                (uid,EXPORT_VIEW_KEY)).fetchone()
    if not r:return ExportView()
    try:return ExportView.model_validate_json(r['settings_json'])
    except (ValidationError,TypeError):return ExportView()



def active_employee(c,eid):
    if not c.execute('SELECT id FROM employees WHERE id=? AND account_deleted_at IS NULL'+lock_clause(DB_ENGINE),(eid,)).fetchone():raise HTTPException(404,'Employee not found')

def hold_match(text):
    return '%' + text.replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'


def hold_snapshot(row, expected):
    if (row['resource_type'],row['resource_id'],row['reason'])!=(expected.resource_type,expected.resource_id,expected.reason):
        raise HTTPException(409,'The hold request changed. Reload its current details before continuing.')


def validate_hold_target(c,resource_type,resource_id):
    if resource_type=='employee_records':
        active_employee(c,resource_id)
    elif resource_type=='candidate_records':
        if not c.execute('SELECT id FROM candidates WHERE id=?'+lock_clause(DB_ENGINE),(resource_id,)).fetchone():
            raise HTTPException(404,'Candidate not found')
    else:
        raise HTTPException(409,'Unsupported resource category')


@app.get(BASE+'/holds-overview')
def holds_overview(user=Depends(require_hr)):
    with db() as c:
        result=c.execute("""SELECT COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END),0) AS pending,
            COALESCE(SUM(CASE WHEN status='Pending' AND requested_by<>? THEN 1 ELSE 0 END),0) AS ready_for_review,
            COALESCE(SUM(CASE WHEN status='Pending' AND requested_by=? THEN 1 ELSE 0 END),0) AS my_pending,
            COALESCE(SUM(CASE WHEN status='Approved' THEN 1 ELSE 0 END),0) AS approved,
            COALESCE(SUM(CASE WHEN status='Rejected' THEN 1 ELSE 0 END),0) AS rejected,
            COALESCE(SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END),0) AS cancelled
            FROM retention_hold_requests""",(user['id'],user['id'])).fetchone()
        return {k:int(result[k]) for k in result.keys()}


@app.get(BASE+'/holds-view')
def get_hold_view(user=Depends(require_hr)):
    with db() as c:
        return read_hold_view(c,user['id'])


@app.put(BASE+'/holds-view')
def save_hold_view(body:HoldViewUpdate,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        if read_hold_view(c,user['id'])!=body.expected:
            raise HTTPException(409,'Your saved hold review view changed. Load it again before saving.')
        if body.settings==HoldView():
            c.execute('DELETE FROM employee_service_view_settings WHERE employee_id=? AND module=?',(user['id'],HOLD_VIEW_KEY))
        else:
            c.execute("""INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(?,?,?)
                ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json""",
                (user['id'],HOLD_VIEW_KEY,body.settings.model_dump_json()))
        return body.settings


@app.get(BASE+'/holds')
def holds(offset:int=Query(0,ge=0,le=10000000),limit:int=Query(100,ge=1,le=100),
          status:HoldStatus='All',queue:HoldQueue='all',sort:HoldSort='newest',
          resource:HoldResource|None=None,search:str=Query('',max_length=191),
          date_from:date|None=None,date_to:date|None=None,user=Depends(require_hr)):
    with db() as c:
        filters=[];args=[]
        add_review_dates(filters,args,'h',date_from,date_to)
        if queue=='mine':
            filters.append('h.requested_by=?');args.append(user['id'])
        elif queue=='review':
            filters.extend(["h.status='Pending'",'h.requested_by<>?']);args.append(user['id'])
        if status!='All':
            filters.append('h.status=?');args.append(status)
        if resource:
            filters.append('h.resource_type=?');args.append(resource)
        if search.strip():
            word=search.strip();number=word.removeprefix('#')
            identifier=int(number) if number.isascii() and number.isdigit() and len(number)<=18 else 0
            if identifier and word.startswith('#'):
                filters.append('h.id=?');args.append(identifier)
            elif identifier:
                filters.append('(h.id=? OR h.resource_id=?)');args.extend([identifier,identifier])
            else:
                t=hold_match(word)
                filters.append("(h.reason LIKE ? ESCAPE '!' OR r.name LIKE ? ESCAPE '!' OR r.code LIKE ? ESCAPE '!' OR v.name LIKE ? ESCAPE '!' OR v.code LIKE ? ESCAPE '!')")
                args.extend([t]*5)
        where=(' WHERE '+' AND '.join(filters)) if filters else ''
        order='h.id ASC' if sort=='oldest' else 'h.id DESC'
        return rows(c.execute(f"""SELECT h.id,h.resource_type,h.resource_id,h.reason,h.status,h.requested_by,h.reviewed_by,
            h.reviewed_at,h.created_at,r.name AS requester_name,v.name AS reviewer_name
            FROM retention_hold_requests h LEFT JOIN employees r ON r.id=h.requested_by LEFT JOIN employees v ON v.id=h.reviewed_by
            {where} ORDER BY {order} LIMIT ? OFFSET ?""",[*args,limit+1,offset]))


@app.post(BASE+'/holds',status_code=201)
def create_hold(body:Hold,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        validate_hold_target(c,body.resource_type,body.resource_id)
        # The target row lock serializes duplicate creation; do not acquire case
        # locks in the reverse order of an in-flight review.
        if c.execute("SELECT id FROM retention_hold_requests WHERE resource_type=? AND resource_id=? AND status IN ('Pending','Approved')",(body.resource_type,body.resource_id)).fetchone():
            raise HTTPException(409,'An active or pending advisory request already exists')
        rid=c.execute('INSERT INTO retention_hold_requests(resource_type,resource_id,reason,requested_by) VALUES(?,?,?,?)',(body.resource_type,body.resource_id,body.reason,user['id'])).lastrowid
        audit(c,user['id'],'phase38.hold.requested',str(rid));return {'id':rid}


def locked_hold(c,rid):
    r=c.execute('SELECT requested_by,status,resource_type,resource_id,reason FROM retention_hold_requests WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
    if not r:raise HTTPException(404,'Hold request not found')
    return r


@app.put(BASE+'/holds/{rid}')
def edit_hold(rid:int,body:HoldEdit,user=Depends(require_hr)):
    with db() as c:
        begin(c,user);r=locked_hold(c,rid)
        if r['requested_by']!=user['id']:raise HTTPException(403,'Only the requester can edit the reason')
        if r['status']!='Pending':raise HTTPException(409,'Finalized requests cannot be edited')
        hold_snapshot(r,body.expected)
        if r['reason']!=body.reason:
            c.execute('UPDATE retention_hold_requests SET reason=? WHERE id=?',(body.reason,rid))
            audit(c,user['id'],'phase57.hold.edited',str(rid),'Reason')
        return {'id':rid}


@app.patch(BASE+'/holds/{rid}')
def review_hold(rid:int,body:HoldDecision,user=Depends(require_hr)):
    with db() as c:
        begin(c,user);r=locked_hold(c,rid)
        check_decision(r,'requested_by',user,body.status);hold_snapshot(r,body.expected)
        if body.status=='Approved':
            validate_hold_target(c,r['resource_type'],r['resource_id'])
        c.execute('UPDATE retention_hold_requests SET status=?,reviewed_by=?,reviewed_at=? WHERE id=?',(body.status,user['id'],now(),rid))
        audit(c,user['id'],'phase38.hold.'+body.status.lower(),str(rid),body.note);return {'id':rid}


@app.get(BASE+'/holds/{rid}')
def hold_detail(rid:int,user=Depends(require_hr)):
    with db() as c:
        row=c.execute("""SELECT h.id,h.resource_type,h.resource_id,h.reason,h.status,h.requested_by,h.reviewed_by,
            h.reviewed_at,h.created_at,r.name AS requester_name,v.name AS reviewer_name
            FROM retention_hold_requests h LEFT JOIN employees r ON r.id=h.requested_by LEFT JOIN employees v ON v.id=h.reviewed_by
            WHERE h.id=?""",(rid,)).fetchone()
        if not row:raise HTTPException(404,'Hold request not found')
        return dict(row)


@app.get(BASE+'/holds/{rid}/history')
def hold_history(rid:int,user=Depends(require_hr)):
    with db() as c:
        if not c.execute('SELECT id FROM retention_hold_requests WHERE id=?',(rid,)).fetchone():
            raise HTTPException(404,'Hold request not found')
        return rows(c.execute("""SELECT a.id,a.action,a.created_at,e.name AS actor,
            CASE WHEN a.action IN ('phase38.hold.approved','phase38.hold.rejected','phase38.hold.cancelled')
                 THEN a.details ELSE '' END AS decision_note
            FROM audit_events a LEFT JOIN employees e ON e.id=a.actor_id WHERE a.target=?
            AND a.action IN ('phase38.hold.requested','phase57.hold.edited','phase38.hold.approved',
                             'phase38.hold.rejected','phase38.hold.cancelled') ORDER BY a.id DESC LIMIT 100""",(str(rid),)))

@app.get(BASE+'/exports-overview')
def exports_overview(user=Depends(require_hr)):
    with db() as c:
        result=c.execute("""SELECT COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END),0) AS pending,
            COALESCE(SUM(CASE WHEN status='Pending' AND requested_by<>? THEN 1 ELSE 0 END),0) AS ready_for_review,
            COALESCE(SUM(CASE WHEN status='Pending' AND requested_by=? THEN 1 ELSE 0 END),0) AS my_pending,
            COALESCE(SUM(CASE WHEN status='Approved' THEN 1 ELSE 0 END),0) AS approved,
            COALESCE(SUM(CASE WHEN status='Rejected' THEN 1 ELSE 0 END),0) AS rejected,
            COALESCE(SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END),0) AS cancelled
            FROM employee_data_export_requests""",(user['id'],user['id'])).fetchone()
        return {k:int(result[k]) for k in result.keys()}


@app.get(BASE+'/exports-view')
def get_export_view(user=Depends(require_hr)):
    with db() as c:
        return read_export_view(c,user['id'])


@app.put(BASE+'/exports-view')
def save_export_view(body:ExportViewUpdate,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        if read_export_view(c,user['id'])!=body.expected:
            raise HTTPException(409,'Your saved export review view changed. Load it again before saving.')
        if body.settings==ExportView():
            c.execute('DELETE FROM employee_service_view_settings WHERE employee_id=? AND module=?',(user['id'],EXPORT_VIEW_KEY))
        else:
            c.execute("""INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(?,?,?)
                ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json""",
                (user['id'],EXPORT_VIEW_KEY,body.settings.model_dump_json()))
        return body.settings


@app.get(BASE+'/exports')
def exports(offset:int=Query(0,ge=0,le=10000000),limit:int=Query(100,ge=1,le=100),
            status:HoldStatus='All',queue:HoldQueue='all',sort:HoldSort='newest',
            scope:ExportScope|None=None,search:str=Query('',max_length=191),
            date_from:date|None=None,date_to:date|None=None,user=Depends(require_hr)):
    with db() as c:
        filters=[];args=[]
        add_review_dates(filters,args,'x',date_from,date_to)
        if queue=='mine':
            filters.append('x.requested_by=?');args.append(user['id'])
        elif queue=='review':
            filters.extend(["x.status='Pending'",'x.requested_by<>?']);args.append(user['id'])
        if status!='All':
            filters.append('x.status=?');args.append(status)
        if scope:
            filters.append('x.export_scope=?');args.append(scope)
        if search.strip():
            word=search.strip();number=word.removeprefix('#')
            identifier=int(number) if number.isascii() and number.isdigit() and len(number)<=18 else 0
            if identifier and word.startswith('#'):
                filters.append('x.id=?');args.append(identifier)
            elif identifier:
                filters.append('(x.id=? OR x.employee_id=?)');args.extend([identifier,identifier])
            else:
                t=hold_match(word)
                filters.append("(x.purpose LIKE ? ESCAPE '!' OR r.name LIKE ? ESCAPE '!' OR r.code LIKE ? ESCAPE '!' OR v.name LIKE ? ESCAPE '!' OR v.code LIKE ? ESCAPE '!')")
                args.extend([t]*5)
        where=(' WHERE '+' AND '.join(filters)) if filters else ''
        order='x.id ASC' if sort=='oldest' else 'x.id DESC'
        return rows(c.execute(f"""SELECT x.id,x.employee_id,x.export_scope,x.purpose,x.status,x.requested_by,x.reviewed_by,
            x.reviewed_at,x.created_at,r.name AS requester_name,v.name AS reviewer_name
            FROM employee_data_export_requests x LEFT JOIN employees r ON r.id=x.requested_by LEFT JOIN employees v ON v.id=x.reviewed_by
            {where} ORDER BY {order} LIMIT ? OFFSET ?""",[*args,limit+1,offset]))


@app.post(BASE+'/exports',status_code=201)
def create_export(body:Export,user=Depends(require_hr)):
    with db() as c:
        begin(c,user);active_employee(c,body.employee_id)
        # Serialise creations on the subject row and avoid the reverse of the
        # decision's lock order (review row, then subject row).
        if c.execute("SELECT id FROM employee_data_export_requests WHERE employee_id=? AND export_scope=? AND status='Pending'",(body.employee_id,body.export_scope)).fetchone():
            raise HTTPException(409,'An export review is already pending')
        rid=c.execute('INSERT INTO employee_data_export_requests(employee_id,requested_by,export_scope,purpose) VALUES(?,?,?,?)',(body.employee_id,user['id'],body.export_scope,body.purpose)).lastrowid
        audit(c,user['id'],'phase38.export.requested',str(rid));return {'id':rid}


def locked_export(c,rid):
    r=c.execute('SELECT requested_by,status,employee_id,export_scope,purpose FROM employee_data_export_requests WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
    if not r:raise HTTPException(404,'Export review not found')
    return r


def verify_export_snapshot(r,expected):
    if (r['employee_id'],r['export_scope'],r['purpose'])!=(expected.employee_id,expected.export_scope,expected.purpose):
        raise HTTPException(409,'This export review changed. Reload the current record before continuing.')


@app.put(BASE+'/exports/{rid}')
def edit_export(rid:int,body:ExportEdit,user=Depends(require_hr)):
    with db() as c:
        begin(c,user);r=locked_export(c,rid)
        if r['requested_by']!=user['id']:raise HTTPException(403,'Only the requester may edit the purpose')
        if r['status']!='Pending':raise HTTPException(409,'Finalized requests cannot be edited')
        verify_export_snapshot(r,body.expected)
        if r['purpose']!=body.purpose:
            c.execute('UPDATE employee_data_export_requests SET purpose=? WHERE id=?',(body.purpose,rid))
            audit(c,user['id'],'phase58.export.edited',str(rid),'Purpose')
        return {'id':rid}


@app.patch(BASE+'/exports/{rid}')
def review_export(rid:int,body:ExportDecision,user=Depends(require_hr)):
    with db() as c:
        begin(c,user);r=locked_export(c,rid)
        check_decision(r,'requested_by',user,body.status);verify_export_snapshot(r,body.expected)
        if body.status=='Approved':active_employee(c,r['employee_id'])
        # Intentionally do not generate data or write export references, expiry,
        # account permissions, target records, or storage.
        c.execute('UPDATE employee_data_export_requests SET status=?,reviewed_by=?,reviewed_at=? WHERE id=?',(body.status,user['id'],now(),rid))
        audit(c,user['id'],'phase38.export.'+body.status.lower(),str(rid),body.note);return {'id':rid}


@app.get(BASE+'/exports/{rid}')
def export_detail(rid:int,user=Depends(require_hr)):
    with db() as c:
        row=c.execute("""SELECT x.id,x.employee_id,x.export_scope,x.purpose,x.status,x.requested_by,x.reviewed_by,
            x.reviewed_at,x.created_at,r.name AS requester_name,v.name AS reviewer_name
            FROM employee_data_export_requests x LEFT JOIN employees r ON r.id=x.requested_by
            LEFT JOIN employees v ON v.id=x.reviewed_by WHERE x.id=?""",(rid,)).fetchone()
        if not row:raise HTTPException(404,'Export review not found')
        return dict(row)


@app.get(BASE+'/exports/{rid}/history')
def export_history(rid:int,user=Depends(require_hr)):
    with db() as c:
        if not c.execute('SELECT id FROM employee_data_export_requests WHERE id=?',(rid,)).fetchone():
            raise HTTPException(404,'Export review not found')
        return rows(c.execute("""SELECT a.id,a.action,a.created_at,e.name AS actor,
            CASE WHEN a.action IN ('phase38.export.approved','phase38.export.rejected','phase38.export.cancelled')
                 THEN a.details ELSE '' END AS decision_note
            FROM audit_events a LEFT JOIN employees e ON e.id=a.actor_id WHERE a.target=?
            AND a.action IN ('phase38.export.requested','phase58.export.edited','phase38.export.approved',
                             'phase38.export.rejected','phase38.export.cancelled') ORDER BY a.id DESC LIMIT 100""",(str(rid),)))

@app.on_event('startup')
def initialize_phase38():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS retention_hold_requests(id INTEGER PRIMARY KEY,resource_type VARCHAR(64) NOT NULL,resource_id BIGINT NOT NULL,reason VARCHAR(1000) NOT NULL,status VARCHAR(24) NOT NULL DEFAULT 'Pending',requested_by BIGINT NOT NULL REFERENCES employees(id),reviewed_by BIGINT REFERENCES employees(id),reviewed_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS employee_data_export_requests(id INTEGER PRIMARY KEY,employee_id BIGINT NOT NULL REFERENCES employees(id),requested_by BIGINT NOT NULL REFERENCES employees(id),reviewed_by BIGINT REFERENCES employees(id),export_scope VARCHAR(100) NOT NULL,status VARCHAR(24) NOT NULL DEFAULT 'Pending',purpose VARCHAR(500) NOT NULL DEFAULT '',secure_export_reference VARCHAR(191),expires_at TEXT,reviewed_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
