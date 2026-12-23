"""Explicit, HR-admin-only CRUD for catalog extensions; no arbitrary SQL/table access."""
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import sqlite3
import json
from fastapi import Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator
from main import app, db, DB_ENGINE, require_hr, current_user, audit, rows
from leave_rules import lock_clause, write_lock

class Body(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
class Warranty(Body):
    provider_name: str = Field(min_length=1,max_length=160)
    contract_reference: str = Field(min_length=1,max_length=100)
    start_date: date
    expiry_date: date
    @model_validator(mode='after')
    def valid(self):
        if self.expiry_date<self.start_date: raise ValueError('Expiry date must follow start date')
        return self


class ShiftCoverage(Body):
    department_id: int = Field(gt=0)
    effective_date: date
    minimum_staff: int = Field(ge=0,le=65535)
    maximum_staff: int | None = Field(default=None,ge=0,le=65535)
    @model_validator(mode='after')
    def valid(self):
        if self.maximum_staff is not None and self.maximum_staff<self.minimum_staff: raise ValueError('Maximum must be at least the minimum')
        return self
class Publication(Body):
    channel_code: str = Field(min_length=1,max_length=80,pattern=r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')
    external_reference: str = Field(default='',max_length=191)
    publication_status: Literal['draft','published','withdrawn','failed']
    @model_validator(mode='after')
    def valid(self):
        if self.publication_status=='published' and not self.external_reference: raise ValueError('External posting reference required')
        return self


class LeaveHandover(Body):
    cover_employee_id: int = Field(gt=0)
    handover_title: str = Field(min_length=1,max_length=191)
    due_date: date | None = None
    completed: bool = False

class JobSkill(Body):
    skill_name: str = Field(min_length=1,max_length=120)
    minimum_years: Decimal = Field(ge=0,le=80,max_digits=5,decimal_places=2)
    is_required: bool = True
    requirement_status: Literal['Active','Inactive']


class DevelopmentEvidence(Body):
    evidence_reference: str = Field(min_length=1,max_length=191)
    review_status: Literal['pending','accepted','rejected']
class AssetReservation(Body):
    employee_id: int = Field(gt=0)
    starts_at: datetime
    ends_at: datetime
    reservation_status: Literal['pending','approved','rejected','cancelled']
    @model_validator(mode='after')
    def valid(self):
        if any(x.tzinfo is not None or x.year<1000 or x.microsecond for x in (self.starts_at,self.ends_at)): raise ValueError('Use UTC without offset, to whole seconds')
        if self.ends_at<=self.starts_at: raise ValueError('End must follow start')
        return self

class InterviewProposal(Body):
    proposed_start: datetime
    duration_minutes: int = Field(ge=15,le=180)
    timezone_name: str = Field(min_length=1,max_length=80)
    proposal_status: Literal['pending','declined','expired']
    @model_validator(mode='after')
    def valid(self):
        if self.proposed_start.tzinfo is not None or self.proposed_start.year<1000 or self.proposed_start.microsecond: raise ValueError('Enter UTC date and time to whole seconds without offset')
        try: ZoneInfo(self.timezone_name)
        except (ZoneInfoNotFoundError,ValueError): raise ValueError('Choose a valid IANA time zone')
        return self
class ExpenseLine(Body):
    line_number: int = Field(ge=1,le=100000)
    description: str = Field(min_length=1,max_length=255)
    amount: Decimal = Field(gt=0,max_digits=18,decimal_places=2)
    expense_date: date

Kind = Literal['interview-proposals','expense-lines','development-evidence','asset-reservations','job-skills','leave-handovers','warranties','shift-coverage','job-channels']
# Only fixed, reviewed SQL identifiers. Parent ID and record ID always bound.
SPECS = {
 'interview-proposals': ('interview_reschedule_proposals','interview_id','interviews',InterviewProposal,('proposed_start','duration_minutes','timezone_name','proposal_status','proposed_by')),
 'expense-lines': ('expense_claim_line_items','expense_id','expenses',ExpenseLine,('line_number','description','amount','currency','expense_date')),
 'development-evidence': ('development_milestone_completion_evidence','milestone_id','performance_development_milestones',DevelopmentEvidence,('evidence_reference','review_status','submitted_at')),
 'asset-reservations': ('asset_reservation_requests','asset_id','assets',AssetReservation,('employee_id','starts_at','ends_at','reservation_status')),
 'job-skills': ('recruitment_job_skill_requirements','job_id','jobs',JobSkill,('skill_name', 'minimum_years', 'is_required', 'requirement_status')),

 'leave-handovers': ('leave_request_handover_items', 'leave_request_id', 'leave_requests', LeaveHandover, ('cover_employee_id', 'handover_title', 'due_date', 'completed_at')),
 'warranties': ('asset_warranty_contracts','asset_id','assets',Warranty,('provider_name','contract_reference','start_date','expiry_date')),
 'shift-coverage': ('shift_coverage_requirements','shift_id','shifts',ShiftCoverage,('department_id', 'effective_date', 'minimum_staff', 'maximum_staff')),
 'job-channels': ('recruitment_job_publication_channels','job_id','jobs',Publication,('channel_code', 'external_reference', 'publication_status')),
}
# Explicit SQL references also make these workflows discoverable by the source audit.
READ = {
 'interview-proposals': 'SELECT id,interview_id,proposed_by,proposed_start,duration_minutes,timezone_name,proposal_status,created_at FROM interview_reschedule_proposals',
 'expense-lines': 'SELECT id,expense_id,line_number,description,amount,currency,expense_date,created_at FROM expense_claim_line_items',
 'development-evidence': 'SELECT id,milestone_id,evidence_reference,review_status,submitted_at,created_at FROM development_milestone_completion_evidence',
 'asset-reservations': 'SELECT id,asset_id,employee_id,starts_at,ends_at,reservation_status,created_at FROM asset_reservation_requests',
 'job-skills': "SELECT id,job_id,skill_name,minimum_years,is_required,requirement_status,updated_by,updated_at FROM recruitment_job_skill_requirements",

 'leave-handovers': 'SELECT id,leave_request_id,cover_employee_id,handover_title,due_date,completed_at,created_at FROM leave_request_handover_items',
 'warranties': 'SELECT id,asset_id,provider_name,contract_reference,start_date,expiry_date,created_at FROM asset_warranty_contracts',
 'shift-coverage': 'SELECT id,shift_id,department_id,effective_date,minimum_staff,maximum_staff,created_at FROM shift_coverage_requirements',
 'job-channels': 'SELECT id,job_id,channel_code,external_reference,publication_status,published_at,created_at FROM recruitment_job_publication_channels',
}

@app.on_event('startup')
def init_feature_records():
    if DB_ENGINE=='mysql': return
    # Isolated test fixtures only, matching the production table contracts.
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS interview_reschedule_proposals (id INTEGER PRIMARY KEY,interview_id INTEGER REFERENCES interviews(id) ON DELETE SET NULL,proposed_by INTEGER REFERENCES employees(id) ON DELETE SET NULL,proposed_start TEXT NOT NULL,duration_minutes INTEGER NOT NULL,timezone_name TEXT NOT NULL,proposal_status TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS expense_claim_line_items (id INTEGER PRIMARY KEY,expense_id INTEGER NOT NULL REFERENCES expenses(id),line_number INTEGER NOT NULL,description TEXT NOT NULL,amount NUMERIC NOT NULL CHECK(amount>=0),currency TEXT NOT NULL,expense_date TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(expense_id,line_number));

CREATE TABLE IF NOT EXISTS development_milestone_completion_evidence (id INTEGER PRIMARY KEY,milestone_id INTEGER REFERENCES performance_development_milestones(id) ON DELETE SET NULL,evidence_reference TEXT NOT NULL,review_status TEXT NOT NULL DEFAULT 'pending',submitted_at TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS asset_reservation_requests (id INTEGER PRIMARY KEY,asset_id INTEGER REFERENCES assets(id) ON DELETE SET NULL,employee_id INTEGER REFERENCES employees(id) ON DELETE SET NULL,starts_at TEXT NOT NULL,ends_at TEXT NOT NULL,reservation_status TEXT NOT NULL DEFAULT 'pending',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS recruitment_job_skill_requirements (id INTEGER PRIMARY KEY, job_id INTEGER NOT NULL REFERENCES jobs(id), skill_name TEXT NOT NULL COLLATE NOCASE, minimum_years NUMERIC NOT NULL CHECK(minimum_years>=0), is_required INTEGER NOT NULL, requirement_status TEXT NOT NULL, updated_by INTEGER NOT NULL REFERENCES employees(id), updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(job_id,skill_name));
CREATE TABLE IF NOT EXISTS leave_request_handover_items (id INTEGER PRIMARY KEY, leave_request_id INTEGER REFERENCES leave_requests(id) ON DELETE SET NULL, cover_employee_id INTEGER REFERENCES employees(id) ON DELETE SET NULL, handover_title TEXT NOT NULL, due_date TEXT, completed_at TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS asset_warranty_contracts (id INTEGER PRIMARY KEY, asset_id INTEGER NOT NULL REFERENCES assets(id), provider_name TEXT NOT NULL, contract_reference TEXT NOT NULL, start_date TEXT NOT NULL, expiry_date TEXT NOT NULL CHECK(expiry_date>=start_date), created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(asset_id,contract_reference COLLATE NOCASE));
CREATE TABLE IF NOT EXISTS shift_coverage_requirements (id INTEGER PRIMARY KEY, shift_id INTEGER NOT NULL REFERENCES shifts(id), department_id INTEGER NOT NULL REFERENCES departments(id), effective_date TEXT NOT NULL, minimum_staff INTEGER NOT NULL, maximum_staff INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(shift_id,department_id,effective_date), CHECK(maximum_staff IS NULL OR maximum_staff>=minimum_staff));
CREATE TABLE IF NOT EXISTS recruitment_job_publication_channels (id INTEGER PRIMARY KEY, job_id INTEGER REFERENCES jobs(id) ON DELETE SET NULL, channel_code TEXT NOT NULL, external_reference TEXT, publication_status TEXT NOT NULL DEFAULT 'draft', published_at TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(job_id,channel_code COLLATE NOCASE));
''')

def parent(c,kind,pid,lock=False):
    spec=SPECS[kind]; suffix=lock_clause(DB_ENGINE) if lock else ''
    ptype=spec[2]
    if ptype=='assets':
        row=c.execute('SELECT id FROM assets WHERE id=?'+suffix,(pid,)).fetchone()
    elif ptype=='departments':
        row=c.execute('SELECT id FROM departments WHERE id=?'+suffix,(pid,)).fetchone()
    elif ptype=='offices':
        row=c.execute('SELECT id,is_active FROM organization_offices WHERE id=?'+suffix,(pid,)).fetchone()
    elif ptype in ('interviews','expenses','benefit_plans','shifts','jobs','onboarding','offboarding','employees','leave_requests','performance_review_cycles','performance_appraisals','hr_tasks','goals','service_requests','employee_voice_cases','performance_development_milestones'):
        row=c.execute(f'SELECT * FROM {ptype} WHERE id=?'+suffix,(pid,)).fetchone()
    elif ptype=='courses':
        row=c.execute('SELECT id FROM courses WHERE id=?'+suffix,(pid,)).fetchone()
    else:
        row=c.execute('SELECT id FROM hrm_work_catalog WHERE kind=? AND id=? AND archived_at IS NULL'+suffix,(ptype,pid)).fetchone()
    if not row: raise HTTPException(404,'Active parent record not found')
    return dict(row)

def public_record(kind, record):
    return record

def find(c,kind,pid,rid,lock=False):
    row=c.execute(READ[kind]+f' WHERE {SPECS[kind][1]}=? AND id=?'+(lock_clause(DB_ENGINE) if lock else ''),(pid,rid)).fetchone()
    if not row: raise HTTPException(404,'Record not found under this parent')
    return public_record(kind,dict(row))

@app.get('/api/feature-records/{kind}/parents')
def list_parents(kind: Kind, user=Depends(require_hr)):
    with db() as c:
        if kind == 'interview-proposals':
            return rows(c.execute('SELECT i.id,ca.name AS name,i.scheduled_at AS code FROM interviews i JOIN candidates ca ON ca.id=i.candidate_id ORDER BY i.id DESC'))
        if kind == 'expense-lines':
            return rows(c.execute('SELECT x.id,x.title AS name,e.code FROM expenses x JOIN employees e ON e.id=x.employee_id WHERE x.employee_id<>? ORDER BY x.id DESC', (user['id'],)))
        if kind == 'development-evidence':
            return rows(c.execute('SELECT m.id,m.title AS name,p.title AS code FROM performance_development_milestones m JOIN performance_development_plans p ON p.id=m.plan_id ORDER BY m.id DESC'))
        if kind == 'asset-reservations':
            return rows(c.execute('SELECT id,asset_name AS name,serial_number AS code FROM assets ORDER BY asset_name,id'))
        if kind == 'leave-handovers':
            return rows(c.execute("SELECT l.id,e.name AS name,l.start_date AS code FROM leave_requests l JOIN employees e ON e.id=l.employee_id WHERE l.status='Approved' ORDER BY l.id DESC"))
        if kind == 'warranties':
            return rows(c.execute('SELECT id,asset_name AS name,serial_number AS code FROM assets ORDER BY asset_name,id'))
        if kind == 'shift-coverage':
            return rows(c.execute('SELECT id,name,location AS code FROM shifts ORDER BY name,id'))
        if kind in ('job-skills', 'job-channels'):
            return rows(c.execute('SELECT id,title AS name,department AS code FROM jobs ORDER BY title,id'))
        return rows(c.execute('SELECT id,name,code FROM hrm_work_catalog WHERE kind=? AND archived_at IS NULL ORDER BY name,id', (SPECS[kind][2],)))

@app.get('/api/feature-records/{kind}/{parent_id}')
def list_records(kind:Kind,parent_id:int,user=Depends(require_hr),limit:int=Query(200,ge=1,le=500),offset:int=Query(0,ge=0)):
    with db() as c:
        pr=parent(c,kind,parent_id)
        if kind=='expense-lines' and pr['employee_id']==user['id']: raise HTTPException(403,'Cannot manage your own expense itemization')
        records=rows(c.execute(READ[kind]+f' WHERE {SPECS[kind][1]}=? ORDER BY id DESC LIMIT ? OFFSET ?',(parent_id,limit,offset)))
        if kind=='leave-handovers':
            for item in records: item['completed']=bool(item['completed_at'])
        if kind=='shift-coverage':
            for item in records:
                count=c.execute('''SELECT COUNT(*) AS n FROM shift_assignments a JOIN employees e ON e.id=a.employee_id JOIN departments d ON d.name=e.department WHERE a.shift_id=? AND a.work_day=? AND d.id=? AND e.account_active=1 AND e.account_deleted_at IS NULL''',(parent_id,str(item['effective_date']),item['department_id'])).fetchone()['n']
                item['scheduled_staff']=count
                item['coverage_state']='understaffed' if count<item['minimum_staff'] else 'overstaffed' if item['maximum_staff'] is not None and count>item['maximum_staff'] else 'within target'
        return [public_record(kind,r) for r in records]

def save(kind, pid, body, user, rid=None):
    table, fk, _, model, cols = SPECS[kind]
    try:
        parsed = model.model_validate(body)
    except ValidationError as exc:
        raise HTTPException(422, '; '.join((str(e['msg']) for e in exc.errors()))) from exc
    values = parsed.model_dump(mode='json')
    with db() as c:
        write_lock(c, DB_ENGINE)
        parent_row = parent(c, kind, pid, True)
        prior = find(c, kind, pid, rid, True) if rid is not None else None
        if kind == 'interview-proposals':
            if parent_row['status'] != 'Scheduled':
                raise HTTPException(409, 'Only scheduled interviews accept proposal changes')
            if prior and prior['proposal_status'] != 'pending':
                raise HTTPException(409, 'Finalized proposal is retained')
            if not prior and parsed.proposal_status != 'pending':
                raise HTTPException(422, 'New proposals must be pending')
            if parsed.proposal_status == 'pending' and parsed.proposed_start <= datetime.now(timezone.utc).replace(tzinfo=None):
                raise HTTPException(422, 'Proposed time must be in the future')
            values['proposed_start'] = parsed.proposed_start.strftime('%Y-%m-%d %H:%M:%S')
            values['proposed_by'] = prior['proposed_by'] if prior else user['id']
        if kind == 'expense-lines':
            if parent_row['employee_id'] == user['id']:
                raise HTTPException(403, 'Cannot manage your own expense itemization')
            if parent_row['status'] != 'Pending':
                raise HTTPException(409, 'Only pending claims can be itemized')
            if parsed.expense_date > date.today():
                raise HTTPException(422, 'Expense date cannot be in the future')
            if len(parent_row['currency']) != 3 or not parent_row['currency'].isalpha():
                raise HTTPException(422, 'Claim currency must be a three-letter code')
            total = sum((Decimal(str(i['amount'])) for i in c.execute('SELECT amount FROM expense_claim_line_items WHERE expense_id=? AND id<>?', (pid, rid or 0)).fetchall()), Decimal(0))
            if Decimal(str(total)) + parsed.amount > Decimal(str(parent_row['amount'])):
                raise HTTPException(409, 'Item total exceeds claim amount')
            values['currency'] = parent_row['currency']
        if kind == 'shift-coverage' and (not c.execute('SELECT id FROM departments WHERE id=?' + lock_clause(DB_ENGINE), (parsed.department_id,)).fetchone()):
            raise HTTPException(422, 'Department not found')
        stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        if kind == 'development-evidence':
            plan = c.execute('SELECT status FROM performance_development_plans WHERE id=?' + lock_clause(DB_ENGINE), (parent_row['plan_id'],)).fetchone()
            if not plan or plan['status'] != 'Active' or parent_row['completed_at'] or (prior and prior['review_status'] != 'pending'):
                raise HTTPException(409, 'Reviewed evidence or completed milestones are retained')
            if prior and prior['evidence_reference'] != parsed.evidence_reference and (parsed.review_status != 'pending'):
                raise HTTPException(422, 'Save evidence changes before review')
            values['submitted_at'] = prior['submitted_at'] if prior else stamp
        if kind == 'asset-reservations':
            if prior and prior['reservation_status'] in ('rejected', 'cancelled'):
                raise HTTPException(409, 'Finalized reservation history is retained')
            if prior and prior['reservation_status'] == 'approved' and (parsed.reservation_status not in ('approved', 'cancelled') or prior['employee_id'] != parsed.employee_id or str(prior['starts_at']) != parsed.starts_at.strftime('%Y-%m-%d %H:%M:%S') or (str(prior['ends_at']) != parsed.ends_at.strftime('%Y-%m-%d %H:%M:%S'))):
                raise HTTPException(409, 'Cancel and create a new reservation to change an approved booking')
            values['starts_at'] = parsed.starts_at.strftime('%Y-%m-%d %H:%M:%S')
            values['ends_at'] = parsed.ends_at.strftime('%Y-%m-%d %H:%M:%S')
            if parsed.reservation_status in ('pending', 'approved') and (not c.execute('SELECT id FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL' + lock_clause(DB_ENGINE), (parsed.employee_id,)).fetchone()):
                raise HTTPException(422, 'Select an active employee')
            if parsed.reservation_status == 'approved':
                asset = c.execute('SELECT status FROM assets WHERE id=?' + lock_clause(DB_ENGINE), (pid,)).fetchone()
                if asset['status'] == 'Maintenance':
                    raise HTTPException(409, 'Asset is in maintenance')
                if values['ends_at'] <= stamp:
                    raise HTTPException(422, 'Cannot approve an expired reservation')
                if c.execute("SELECT id FROM asset_reservation_requests WHERE asset_id=? AND id<>? AND reservation_status='approved' AND starts_at<? AND ends_at>?" + lock_clause(DB_ENGINE), (pid, rid or 0, values['ends_at'], values['starts_at'])).fetchone():
                    raise HTTPException(409, 'Approved reservation overlaps')
        if kind == 'job-skills':
            if parent_row['status'] == 'Closed':
                raise HTTPException(409, 'Closed vacancy requirements are immutable')
            cols = (*cols, 'updated_by', 'updated_at')
            values.update(updated_by=user['id'], updated_at=stamp)
        if kind == 'leave-handovers':
            if parent_row['status'] != 'Approved':
                raise HTTPException(409, 'Handovers require approved leave')
            if prior and prior['completed_at']:
                raise HTTPException(409, 'Completed handover is immutable')
            if parsed.cover_employee_id == parent_row['employee_id'] or not c.execute('SELECT id FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL' + lock_clause(DB_ENGINE), (parsed.cover_employee_id,)).fetchone():
                raise HTTPException(422, 'Select another active employee')
            if parsed.due_date and parsed.due_date > date.fromisoformat(str(parent_row['end_date'])):
                raise HTTPException(422, 'Handover due date cannot exceed leave end')
            values['completed_at'] = stamp if parsed.completed else None
        if kind == 'job-channels':
            if parsed.publication_status == 'published' and parent_row['status'] != 'Open':
                raise HTTPException(409, 'Only open vacancies can be recorded as published')
            if prior and prior['published_at'] and (parsed.channel_code != prior['channel_code']):
                raise HTTPException(409, 'Published channel identity is immutable')
            cols = (*cols, 'published_at')
            values['published_at'] = prior['published_at'] if prior and prior['published_at'] else stamp if parsed.publication_status == 'published' else None
        try:
            if rid is None:
                result = c.execute(f"INSERT INTO {table} ({fk},{','.join(cols)}) VALUES ({','.join(('?' for _ in range(len(cols) + 1)))})", (pid, *(values[k] for k in cols)))
                rid = result.lastrowid
                action = 'create'
            else:
                c.execute(f'UPDATE {table} SET ' + ','.join((f'{k}=?' for k in cols)) + f' WHERE {fk}=? AND id=?', (*(values[k] for k in cols), pid, rid))
                action = 'update'
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, 'Duplicate or conflicting record') from exc
        audit(c, user['id'], f'feature_records.{kind}.{action}', f'{pid}:{rid}')
        result = find(c, kind, pid, rid, True)
        if kind == 'leave-handovers':
            result['completed'] = bool(result['completed_at'])
        return result

@app.post('/api/feature-records/{kind}/{parent_id}',status_code=201)
def create_record(kind:Kind,parent_id:int,body:dict,user=Depends(require_hr)):
    return save(kind,parent_id,body,user)
@app.put('/api/feature-records/{kind}/{parent_id}/{record_id}')
def update_record(kind:Kind,parent_id:int,record_id:int,body:dict,user=Depends(require_hr)):
    return save(kind,parent_id,body,user,record_id)
@app.delete('/api/feature-records/{kind}/{parent_id}/{record_id}')
def delete_record(kind: Kind, parent_id: int, record_id: int, confirm: Literal['DELETE']=Query(...), user=Depends(require_hr)):
    table, fk, *_ = SPECS[kind]
    with db() as c:
        write_lock(c, DB_ENGINE)
        parent_row = parent(c, kind, parent_id, True)
        record = find(c, kind, parent_id, record_id, True)
        if kind == 'interview-proposals' and (parent_row['status'] != 'Scheduled' or record['proposal_status'] != 'pending'):
            raise HTTPException(409, 'Only pending proposals on scheduled interviews may be deleted')
        if kind == 'expense-lines':
            if parent_row['employee_id'] == user['id']:
                raise HTTPException(403, 'Cannot manage your own expense itemization')
            if parent_row['status'] != 'Pending':
                raise HTTPException(409, 'Reviewed expense items are retained')
        if kind == 'development-evidence':
            plan = c.execute('SELECT status FROM performance_development_plans WHERE id=?' + lock_clause(DB_ENGINE), (parent_row['plan_id'],)).fetchone()
            if not plan or plan['status'] != 'Active' or parent_row['completed_at'] or (record['review_status'] != 'pending'):
                raise HTTPException(409, 'Reviewed evidence is retained')
        if kind == 'asset-reservations' and record['reservation_status'] != 'pending':
            raise HTTPException(409, 'Only pending reservations may be deleted')
        if kind == 'job-skills' and parent_row['status'] == 'Closed':
            raise HTTPException(409, 'Closed vacancy requirements are immutable')
        if kind == 'leave-handovers' and (parent_row['status'] != 'Approved' or record['completed_at']):
            raise HTTPException(409, 'Only incomplete handovers under approved leave may be deleted')
        if kind == 'job-channels' and (record['publication_status'] != 'draft' or record['published_at']):
            raise HTTPException(409, 'Only unpublished draft channels can be deleted')
        try:
            c.execute(f'DELETE FROM {table} WHERE {fk}=? AND id=?', (parent_id, record_id))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, 'Record is referenced by other data') from exc
        audit(c, user['id'], f'feature_records.{kind}.delete', f'{parent_id}:{record_id}')
    return {'deleted': True, 'id': record_id}




