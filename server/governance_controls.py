"""Phase 37: manual governance evidence, access decisions and advisory retention settings.
No permission grants, document downloads, or automated deletion are performed here.
"""
from datetime import date, datetime, timezone
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import ConfigDict, Field, ValidationError, field_validator, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause
from personnel_review_workflows import Body, now

base='/api/governance-controls'
Resource=Literal['employee_records','candidate_records','payroll_records','attendance_records','employee_documents','audit_records']
class Evidence(Body):
    control_code:str=Field(min_length=1,max_length=80,pattern=r'^[A-Za-z0-9_.-]+$')
    evidence_type:Literal['policy','audit','training','verification','other']
    evidence_reference:str=Field(min_length=1,max_length=191,pattern=r'^[A-Za-z0-9][A-Za-z0-9_.:/ -]*$')
    expires_on:date|None=None
    @field_validator('expires_on')
    @classmethod
    def date_range(cls,v):
        if v is not None and (v<datetime.now(timezone.utc).date() or v.year>9998):raise ValueError('Expiry must be today or later')
        return v
class Access(Body):
    resource_type:Resource
    purpose:str=Field(min_length=5,max_length=500)
class Decision(Body):
    status:Literal['Approved','Rejected','Cancelled']
    note:str=Field(min_length=3,max_length=600)
class AccessSnapshot(Body):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=False)
    resource_type:Resource
    purpose:str=Field(min_length=1,max_length=500)
class AccessEdit(Access):
    expected:AccessSnapshot
class AccessDecision(Decision):
    expected:AccessSnapshot
AccessFilter=Literal['All','Pending','Approved','Rejected','Cancelled']
AccessQueue=Literal['all','mine','review']
AccessSort=Literal['newest','oldest']
ACCESS_VIEW_KEY='independent_access_review'
class AccessView(Body):
    status:AccessFilter='All'
    queue:AccessQueue='all'
    sort:AccessSort='newest'
    page_size:Literal[10,25,50]=25
    resource:Resource|None=None

    @model_validator(mode='after')
    def queue_status(self):
        if self.queue=='review' and self.status not in ('All','Pending'):
            raise ValueError('The awaiting-review queue only includes pending requests')
        return self

class AccessViewUpdate(Body):
    settings:AccessView
    expected:AccessView

def read_access_view(c,user_id):
    r=c.execute('SELECT settings_json FROM employee_service_view_settings WHERE employee_id=? AND module=?',
                (user_id,ACCESS_VIEW_KEY)).fetchone()
    if not r:
        return AccessView()
    try:
        return AccessView.model_validate_json(r['settings_json'])
    except (ValidationError,TypeError):
        return AccessView()

class Retention(Body):
    resource_type:Resource
    retention_days:int=Field(ge=1,le=36500,strict=True)
    enabled:bool=Field(strict=True)
    legal_hold:bool=Field(strict=True)
    description:str=Field(min_length=3,max_length=500)
class RetentionEdit(Retention):
    expected_updated_at:datetime
    @field_validator('expected_updated_at')
    @classmethod
    def naive_revision(cls,v):
        if v.tzinfo is not None:raise ValueError('Use the returned revision timestamp')
        return v

def begin(c,user):
    write_lock(c,DB_ENGINE)
    c.execute('SELECT id FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(user['id'],)).fetchone()

def check_decision(record,creator,user,decision):
    if not record:raise HTTPException(404,'Record not found')
    if record['status']!='Pending':raise HTTPException(409,'Record already finalized')
    own=record[creator]==user['id']
    if (decision=='Cancelled' and not own) or (decision!='Cancelled' and own):raise HTTPException(403,'Only the creator may cancel; an independent HR administrator must review')

@app.get(base+'/evidence')
def evidence(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:return rows(c.execute('SELECT id,control_code,evidence_type,evidence_reference,review_status,reviewed_by,reviewed_at,expires_on,created_by,created_at FROM compliance_evidence_register ORDER BY id DESC LIMIT 101 OFFSET ?',(offset,)))
@app.post(base+'/evidence',status_code=201)
def create_evidence(body:Evidence,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        if c.execute("SELECT id FROM compliance_evidence_register WHERE control_code=? AND evidence_type=? AND evidence_reference=? AND review_status='Pending'"+lock_clause(DB_ENGINE),(body.control_code,body.evidence_type,body.evidence_reference)).fetchone():raise HTTPException(409,'An identical evidence review is pending')
        rid=c.execute('INSERT INTO compliance_evidence_register(control_code,evidence_type,evidence_reference,expires_on,created_by) VALUES(?,?,?,?,?)',(body.control_code,body.evidence_type,body.evidence_reference,body.expires_on.isoformat() if body.expires_on else None,user['id'])).lastrowid
        audit(c,user['id'],'phase37.evidence.created',str(rid));return {'id':rid}
@app.patch(base+'/evidence/{rid}')
def review_evidence(rid:int,body:Decision,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        r=c.execute('SELECT created_by,review_status AS status,expires_on FROM compliance_evidence_register WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
        check_decision(r,'created_by',user,body.status)
        if body.status=='Approved' and r['expires_on'] and date.fromisoformat(str(r['expires_on']))<datetime.now(timezone.utc).date():raise HTTPException(409,'Evidence has expired')
        c.execute('UPDATE compliance_evidence_register SET review_status=?,reviewed_by=?,reviewed_at=? WHERE id=?',(body.status,user['id'],now(),rid))
        audit(c,user['id'],'phase37.evidence.'+body.status.lower(),str(rid),body.note);return {'id':rid}
def access_match(text):
    return '%' + text.replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'


@app.get(base+'/access-overview')
def access_overview(user=Depends(require_hr)):
    with db() as c:
        result=c.execute("""SELECT COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END),0) AS pending,
            COALESCE(SUM(CASE WHEN status='Pending' AND requester_id<>? THEN 1 ELSE 0 END),0) AS ready_for_review,
            COALESCE(SUM(CASE WHEN status='Pending' AND requester_id=? THEN 1 ELSE 0 END),0) AS my_pending,
            COALESCE(SUM(CASE WHEN status='Approved' THEN 1 ELSE 0 END),0) AS approved,
            COALESCE(SUM(CASE WHEN status='Rejected' THEN 1 ELSE 0 END),0) AS rejected,
            COALESCE(SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END),0) AS cancelled
            FROM data_access_review_cases""",(user['id'],user['id'])).fetchone()
        return {k:int(result[k]) for k in result.keys()}


@app.get(base+'/access-view')
def get_access_view(user=Depends(require_hr)):
    with db() as c:
        return read_access_view(c,user['id'])


@app.put(base+'/access-view')
def save_access_view(body:AccessViewUpdate,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        if read_access_view(c,user['id'])!=body.expected:
            raise HTTPException(409,'Your saved review view changed in another tab. Load the saved view before updating it.')
        if body.settings==AccessView():
            c.execute('DELETE FROM employee_service_view_settings WHERE employee_id=? AND module=?',(user['id'],ACCESS_VIEW_KEY))
        else:
            c.execute("""INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(?,?,?)
                ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json""",
                (user['id'],ACCESS_VIEW_KEY,body.settings.model_dump_json()))
        return body.settings


@app.get(base+'/access')
def access(offset:int=Query(0,ge=0,le=10000000),limit:int=Query(100,ge=1,le=100),
           status:AccessFilter='All',queue:AccessQueue='all',sort:AccessSort='newest',
           resource:Resource|None=None,search:str=Query('',max_length=191),user=Depends(require_hr)):
    with db() as c:
        clauses=[];args=[]
        if queue=='mine':
            clauses.append('a.requester_id=?');args.append(user['id'])
        elif queue=='review':
            clauses.extend(["a.status='Pending'",'a.requester_id<>?']);args.append(user['id'])
        if status!='All':
            clauses.append('a.status=?');args.append(status)
        if resource:
            clauses.append('a.resource_type=?');args.append(resource)
        if search.strip():
            word=search.strip()
            number=word.removeprefix('#')
            exact_id=int(number) if number.isascii() and number.isdigit() and len(number)<=18 else 0
            term=access_match(word)
            clauses.append("(a.id=? OR a.purpose LIKE ? ESCAPE '!' OR r.name LIKE ? ESCAPE '!' OR r.code LIKE ? ESCAPE '!' OR v.name LIKE ? ESCAPE '!' OR v.code LIKE ? ESCAPE '!')")
            args.extend([exact_id,*[term]*5])
        where=(' WHERE '+' AND '.join(clauses)) if clauses else ''
        order='a.id ASC' if sort=='oldest' else 'a.id DESC'
        return rows(c.execute(f"""SELECT a.id,a.resource_type,a.purpose,a.requester_id,a.reviewer_id,a.status,
            a.decision_note,a.reviewed_at,a.created_at,r.name AS requester_name,v.name AS reviewer_name
            FROM data_access_review_cases a LEFT JOIN employees r ON r.id=a.requester_id LEFT JOIN employees v ON v.id=a.reviewer_id
            {where} ORDER BY {order} LIMIT ? OFFSET ?""",[*args,limit+1,offset]))


def pending_resource(c,uid,resource,exclude=None):
    sql="SELECT id FROM data_access_review_cases WHERE requester_id=? AND resource_type=? AND status='Pending'"
    args=[uid,resource]
    if exclude is not None:
        sql+=' AND id<>?';args.append(exclude)
    if c.execute(sql+lock_clause(DB_ENGINE),args).fetchone():
        raise HTTPException(409,'A request for this resource is already pending')


@app.post(base+'/access',status_code=201)
def create_access(body:Access,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        pending_resource(c,user['id'],body.resource_type)
        rid=c.execute('INSERT INTO data_access_review_cases(resource_type,purpose,requester_id) VALUES(?,?,?)',(body.resource_type,body.purpose,user['id'])).lastrowid
        audit(c,user['id'],'phase37.access.created',str(rid));return {'id':rid}


def locked_access(c,rid):
    row=c.execute('SELECT requester_id,status,resource_type,purpose FROM data_access_review_cases WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
    if not row:
        raise HTTPException(404,'Access review not found')
    return row


def verify_access_snapshot(row,expected):
    if (row['resource_type'],row['purpose'])!=(expected.resource_type,expected.purpose):
        raise HTTPException(409,'The request changed. Reload the current details before continuing.')


@app.put(base+'/access/{rid}')
def edit_access(rid:int,body:AccessEdit,user=Depends(require_hr)):
    with db() as c:
        begin(c,user);r=locked_access(c,rid)
        if r['requester_id']!=user['id']:
            raise HTTPException(403,'Only the requester can edit this request')
        if r['status']!='Pending':
            raise HTTPException(409,'Finalized requests cannot be edited')
        verify_access_snapshot(r,body.expected)
        pending_resource(c,user['id'],body.resource_type,rid)
        changes=[name for name,old,new in (('Resource',r['resource_type'],body.resource_type),
                                         ('Purpose',r['purpose'],body.purpose)) if old!=new]
        if changes:
            c.execute('UPDATE data_access_review_cases SET resource_type=?,purpose=? WHERE id=?',(body.resource_type,body.purpose,rid))
            audit(c,user['id'],'phase56.access.edited',str(rid),', '.join(changes))
        return {'id':rid}


@app.patch(base+'/access/{rid}')
def review_access(rid:int,body:AccessDecision,user=Depends(require_hr)):
    with db() as c:
        begin(c,user);r=locked_access(c,rid)
        check_decision(r,'requester_id',user,body.status)
        verify_access_snapshot(r,body.expected)
        c.execute('UPDATE data_access_review_cases SET status=?,reviewer_id=?,decision_note=?,reviewed_at=? WHERE id=?',(body.status,user['id'],body.note,now(),rid))
        audit(c,user['id'],'phase37.access.'+body.status.lower(),str(rid));return {'id':rid}


@app.get(base+'/access/{rid}')
def access_detail(rid:int,user=Depends(require_hr)):
    with db() as c:
        row=c.execute("""SELECT a.id,a.resource_type,a.purpose,a.requester_id,a.reviewer_id,a.status,
            a.decision_note,a.reviewed_at,a.created_at,r.name AS requester_name,v.name AS reviewer_name
            FROM data_access_review_cases a LEFT JOIN employees r ON r.id=a.requester_id
            LEFT JOIN employees v ON v.id=a.reviewer_id WHERE a.id=?""",(rid,)).fetchone()
        if not row:
            raise HTTPException(404,'Access review not found')
        return dict(row)


@app.get(base+'/access/{rid}/history')
def access_history(rid:int,user=Depends(require_hr)):
    with db() as c:
        if not c.execute('SELECT id FROM data_access_review_cases WHERE id=?',(rid,)).fetchone():
            raise HTTPException(404,'Access review not found')
        return rows(c.execute("""SELECT a.id,a.action,a.created_at,e.name AS actor,
            CASE WHEN a.action='phase56.access.edited' THEN a.details ELSE '' END AS changed_fields
            FROM audit_events a LEFT JOIN employees e ON e.id=a.actor_id WHERE a.target=?
            AND a.action IN ('phase37.access.created','phase56.access.edited','phase37.access.approved',
                             'phase37.access.rejected','phase37.access.cancelled') ORDER BY a.id DESC LIMIT 100""",(str(rid),)))

RetentionState=Literal['all','enabled','disabled','hold']
RetentionSort=Literal['newest','resource','days']
RETENTION_VIEW_KEY='advisory_retention_rules'

class RetentionView(Body):
    resource:Resource|None=None
    state:RetentionState='all'
    sort:RetentionSort='newest'
    page_size:Literal[10,25,50]=25

class RetentionViewUpdate(Body):
    settings:RetentionView
    expected:RetentionView

def read_retention_view(c,uid):
    row=c.execute('SELECT settings_json FROM employee_service_view_settings WHERE employee_id=? AND module=?',(uid,RETENTION_VIEW_KEY)).fetchone()
    if row:
        try:return RetentionView.model_validate_json(row['settings_json'])
        except (ValidationError,TypeError):pass
    return RetentionView()

@app.get(base+'/retention-view')
def get_retention_view(user=Depends(require_hr)):
    with db() as c:return read_retention_view(c,user['id'])

@app.put(base+'/retention-view')
def set_retention_view(body:RetentionViewUpdate,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        if read_retention_view(c,user['id'])!=body.expected:
            raise HTTPException(409,'Saved view changed. Reload settings before saving.')
        if body.settings==RetentionView():
            c.execute('DELETE FROM employee_service_view_settings WHERE employee_id=? AND module=?',(user['id'],RETENTION_VIEW_KEY))
        else:
            c.execute("""INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(?,?,?)
                ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json""",
                (user['id'],RETENTION_VIEW_KEY,body.settings.model_dump_json()))
        return body.settings

@app.get(base+'/retention-overview')
def retention_overview(resource:Resource|None=None,user=Depends(require_hr)):
    where=' WHERE resource_type=?' if resource else ''
    args=(resource,) if resource else ()
    with db() as c:
        r=c.execute('''SELECT COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN enabled=1 THEN 1 ELSE 0 END),0) AS enabled,
            COALESCE(SUM(CASE WHEN enabled=0 THEN 1 ELSE 0 END),0) AS disabled,
            COALESCE(SUM(CASE WHEN legal_hold=1 THEN 1 ELSE 0 END),0) AS protected_flags
            FROM data_retention_rules'''+where,args).fetchone()
        return {**{k:int(r[k]) for k in ('total','enabled','disabled','protected_flags')},'resource':resource}


@app.get(base+'/retention')
def retention(offset:int=Query(0,ge=0,le=10000000),limit:int=Query(100,ge=1,le=100),
              resource:Resource|None=None,state:RetentionState='all',sort:RetentionSort='newest',
              search:str=Query('',max_length=191),user=Depends(require_hr)):
    clauses=[];args=[]
    if resource:
        clauses.append('r.resource_type=?');args.append(resource)
    if state!='all':clauses.append({'enabled':'r.enabled=1','disabled':'r.enabled=0','hold':'r.legal_hold=1'}[state])
    if search.strip():
        term=access_match(search.strip())
        clauses.append("(r.description LIKE ? ESCAPE '!' OR r.resource_type LIKE ? ESCAPE '!' OR e.name LIKE ? ESCAPE '!')")
        args.extend([term,term,term])
    where=(' WHERE '+' AND '.join(clauses)) if clauses else ''
    order={'newest':'r.updated_at DESC,r.id DESC','resource':'r.resource_type ASC,r.id ASC','days':'r.retention_days ASC,r.id ASC'}[sort]
    with db() as c:
        return rows(c.execute(f"""SELECT r.id,r.resource_type,r.retention_days,r.enabled,r.legal_hold,r.reviewed_by,
            r.updated_at,r.description,e.name AS reviewer_name FROM data_retention_rules r
            LEFT JOIN employees e ON e.id=r.reviewed_by{where} ORDER BY {order} LIMIT ? OFFSET ?""",[*args,limit+1,offset]))

@app.get(base+'/retention/{rid}/history')
def retention_history(rid:int,user=Depends(require_hr)):
    with db() as c:
        if not c.execute('SELECT id FROM data_retention_rules WHERE id=?',(rid,)).fetchone():
            raise HTTPException(404,'Rule not found')
        return rows(c.execute("""SELECT a.id,a.action,a.created_at,a.details AS changed_fields,e.name AS actor
            FROM audit_events a LEFT JOIN employees e ON e.id=a.actor_id WHERE a.target=?
            AND a.action IN ('phase37.retention.created','phase37.retention.updated') ORDER BY a.id DESC LIMIT 100""",(str(rid),)))

def revision():return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')
@app.post(base+'/retention',status_code=201)
def create_retention(body:Retention,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        if c.execute('SELECT id FROM data_retention_rules WHERE resource_type=?'+lock_clause(DB_ENGINE),(body.resource_type,)).fetchone():raise HTTPException(409,'A rule for this resource already exists')
        rid=c.execute('INSERT INTO data_retention_rules(resource_type,retention_days,enabled,legal_hold,reviewed_by,updated_at,description) VALUES(?,?,?,?,?,?,?)',(body.resource_type,body.retention_days,int(body.enabled),int(body.legal_hold),user['id'],revision(),body.description)).lastrowid
        audit(c,user['id'],'phase37.retention.created',str(rid));return {'id':rid}
@app.patch(base+'/retention/{rid}')
def update_retention(rid:int,body:RetentionEdit,user=Depends(require_hr)):
    with db() as c:
        begin(c,user)
        r=c.execute('SELECT resource_type,updated_at,legal_hold,retention_days,enabled,description FROM data_retention_rules WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
        if not r:raise HTTPException(404,'Rule not found')
        if r['resource_type']!=body.resource_type:raise HTTPException(409,'Resource type cannot be changed')
        # Normalize datetime objects from MySQL and ISO timestamps returned by FastAPI.
        if datetime.fromisoformat(str(r['updated_at']))!=body.expected_updated_at:raise HTTPException(409,'Rule changed; refresh and retry')
        # A hold must not be accidentally lifted through a routine settings edit.
        if r['legal_hold'] and not body.legal_hold:raise HTTPException(409,'Existing hold cannot be removed through this advisory editor')
        c.execute('UPDATE data_retention_rules SET retention_days=?,enabled=?,legal_hold=?,reviewed_by=?,updated_at=?,description=? WHERE id=?',(body.retention_days,int(body.enabled),int(body.legal_hold),user['id'],revision(),body.description,rid))
        changed=[name for name,key,value in (('Retention days','retention_days',body.retention_days),
                  ('Advisory status','enabled',int(body.enabled)),('Hold flag','legal_hold',int(body.legal_hold)),
                  ('Description','description',body.description)) if r[key]!=value]
        audit(c,user['id'],'phase37.retention.updated',str(rid),', '.join(changed));return {'id':rid}

@app.on_event('startup')
def initialize_phase37():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS compliance_evidence_register(id INTEGER PRIMARY KEY,control_code VARCHAR(80) NOT NULL,evidence_type VARCHAR(80) NOT NULL,evidence_reference VARCHAR(191) NOT NULL,review_status VARCHAR(24) NOT NULL DEFAULT 'Pending',reviewed_by BIGINT REFERENCES employees(id),reviewed_at TEXT,expires_on DATE,created_by BIGINT NOT NULL REFERENCES employees(id),created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS data_access_review_cases(id INTEGER PRIMARY KEY,resource_type VARCHAR(64) NOT NULL,purpose VARCHAR(500) NOT NULL,requester_id BIGINT NOT NULL REFERENCES employees(id),reviewer_id BIGINT REFERENCES employees(id),status VARCHAR(24) NOT NULL DEFAULT 'Pending',decision_note VARCHAR(1000) NOT NULL DEFAULT '',reviewed_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS data_retention_rules(id INTEGER PRIMARY KEY,resource_type VARCHAR(64) NOT NULL UNIQUE,retention_days INT NOT NULL,enabled BOOLEAN NOT NULL DEFAULT 0,legal_hold BOOLEAN NOT NULL DEFAULT 0,reviewed_by BIGINT REFERENCES employees(id),updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,description VARCHAR(500) NOT NULL DEFAULT '');
''')
