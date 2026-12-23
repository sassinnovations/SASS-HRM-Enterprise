"""Phase 29: HR-only historical payslip disputes, authorization evidence and consent events."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, ValidationError, field_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause, leave_today
from personnel_review_workflows import Body, employee, pending, now
from payroll_attendance_reviews import Dated, duplicate

base='/api/personnel-reviews'












ConsentCategory=Literal['HR service case','Employee data request','Other']
ConsentStatus=Literal['Granted','Declined','Withdrawn']
class Consent(Body):
    case_category:ConsentCategory
    consent_status:ConsentStatus
    policy_version:str=Field(min_length=1,max_length=40,pattern=r'^[A-Za-z0-9][A-Za-z0-9._-]*$')
    evidence_reference:str=Field(min_length=1,max_length=191,pattern=r'^[A-Za-z][A-Za-z0-9_-]*$')

class ConsentView(Body):
    category:ConsentCategory|None=None
    status:ConsentStatus|None=None
    sort:Literal['newest','oldest']='newest'
    page_size:Literal[10,25,50]=25
class ConsentViewUpdate(Body):
    settings:ConsentView
    expected:ConsentView
CONSENT_VIEW_KEY='hr_case_consent_view'

def read_consent_view(c,uid):
    row=c.execute('SELECT settings_json FROM employee_service_view_settings WHERE employee_id=? AND module=?',
                  (uid,CONSENT_VIEW_KEY)).fetchone()
    if row:
        try:return ConsentView.model_validate_json(row['settings_json'])
        except (ValidationError,TypeError):pass
    return ConsentView()

@app.get(base+'/consent-view')
def get_consent_view(user=Depends(require_hr)):
    with db() as c:return read_consent_view(c,user['id'])

@app.put(base+'/consent-view')
def put_consent_view(body:ConsentViewUpdate,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        c.execute('SELECT id FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(user['id'],)).fetchone()
        if read_consent_view(c,user['id'])!=body.expected:
            raise HTTPException(409,'Saved consent view changed; reload before saving')
        if body.settings==ConsentView():
            c.execute('DELETE FROM employee_service_view_settings WHERE employee_id=? AND module=?',(user['id'],CONSENT_VIEW_KEY))
        else:
            c.execute("""INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(?,?,?)
                ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json""",
                (user['id'],CONSENT_VIEW_KEY,body.settings.model_dump_json()))
        return body.settings

@app.get(base+'/consent-evidence/{eid}')
def list_consent(eid:int,offset:int=Query(0,ge=0,le=10000000),limit:int=Query(100,ge=1,le=100),
                 case_category:ConsentCategory|None=None,consent_status:ConsentStatus|None=None,
                 policy_version:str|None=Query(None,max_length=40,pattern=r'^[A-Za-z0-9][A-Za-z0-9._-]*$'),
                 sort:Literal['newest','oldest']='newest',user=Depends(require_hr)):
    conditions=['r.employee_id=?'];params=[eid]
    for column,value in (('case_category',case_category),('consent_status',consent_status),('policy_version',policy_version)):
        if value is not None:
            conditions.append('r.'+column+'=?');params.append(value)
    order='r.id DESC' if sort=='newest' else 'r.id ASC'
    with db() as c:
        employee(c,eid)
        return rows(c.execute(f"""SELECT r.id,r.case_category,r.consent_status,r.policy_version,r.evidence_reference,
            r.recorded_by,r.recorded_at,e.name AS recorded_by_name FROM employee_hr_case_consents r
            LEFT JOIN employees e ON e.id=r.recorded_by WHERE {' AND '.join(conditions)}
            ORDER BY {order} LIMIT ? OFFSET ?""",[*params,limit+1,offset]))

@app.post(base+'/consent-evidence/{eid}',status_code=201)
def create_consent(eid:int,body:Consent,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        duplicate(c,'SELECT id FROM employee_hr_case_consents WHERE employee_id=? AND case_category=? AND policy_version=? AND consent_status=? AND evidence_reference=?',(eid,body.case_category,body.policy_version,body.consent_status,body.evidence_reference))
        rid=c.execute('INSERT INTO employee_hr_case_consents(employee_id,case_category,consent_status,policy_version,evidence_reference,recorded_by) VALUES(?,?,?,?,?,?)',(eid,body.case_category,body.consent_status,body.policy_version,body.evidence_reference,user['id'])).lastrowid
        audit(c,user['id'],'phase29.consent.recorded',f'{eid}:{rid}',body.consent_status);return {'id':rid}

@app.on_event('startup')
def initialize_phase29():
    if DB_ENGINE!='sqlite':return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS employee_hr_case_consents (id INTEGER PRIMARY KEY,employee_id BIGINT NOT NULL REFERENCES employees(id),case_category VARCHAR(80) NOT NULL,consent_status VARCHAR(24) NOT NULL DEFAULT 'Pending',policy_version VARCHAR(40) NOT NULL,evidence_reference VARCHAR(191),recorded_by BIGINT NOT NULL REFERENCES employees(id),recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
