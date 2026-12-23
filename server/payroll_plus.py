"""SASS HRM v0.8 payroll workbench. Simulated payslips; never files tax or sends payments."""
from __future__ import annotations
import csv
import calendar
import hashlib
import os
import io
import json
import re
from datetime import datetime,timezone
from typing import Literal
from pathlib import Path
import payroll_engine as tax_engine
from fastapi import Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, model_validator
from main import app, db, current_user, require_hr, audit, rows, DB_ENGINE
from payroll_engine import estimate_tax,estimate_india_monthly_pay,SOURCES
from leave_rules import write_lock, lock_clause


def now():return datetime.now(timezone.utc).isoformat()

@app.on_event('startup')
def init_payroll_v2():
    with db() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS salary_packages (
          employee_id INTEGER PRIMARY KEY REFERENCES employees(id),
          country TEXT NOT NULL DEFAULT 'IN' CHECK(country IN ('IN')),
          currency TEXT NOT NULL DEFAULT 'INR', basic REAL NOT NULL CHECK(basic>=0),
          hra REAL NOT NULL CHECK(hra>=0), allowance REAL NOT NULL CHECK(allowance>=0),
          pf_enabled INTEGER NOT NULL DEFAULT 0, esi_enabled INTEGER NOT NULL DEFAULT 0,
          pf_cap REAL NOT NULL DEFAULT 15000, professional_tax REAL NOT NULL DEFAULT 0,
          other_deductions REAL NOT NULL DEFAULT 0, tax_regime TEXT NOT NULL DEFAULT 'new',
          tds_mode TEXT NOT NULL DEFAULT 'estimate', monthly_tds REAL NOT NULL DEFAULT 0,
          updated_by INTEGER NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS pay_adjustments_v2 (
          id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL REFERENCES employees(id),
          month TEXT NOT NULL, bonus REAL NOT NULL DEFAULT 0 CHECK(bonus>=0),
          reimbursements REAL NOT NULL DEFAULT 0 CHECK(reimbursements>=0),
          extra_deductions REAL NOT NULL DEFAULT 0 CHECK(extra_deductions>=0),
          days_worked INTEGER NOT NULL DEFAULT 30 CHECK(days_worked>=0),
          payable_days INTEGER NOT NULL DEFAULT 30 CHECK(payable_days>0),
          tds_override REAL CHECK(tds_override IS NULL OR tds_override>=0),
          notes TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL,
          UNIQUE(employee_id,month));
        CREATE TABLE IF NOT EXISTS pay_runs_v2 (
          id INTEGER PRIMARY KEY, month TEXT NOT NULL UNIQUE, country TEXT NOT NULL DEFAULT 'IN',
          status TEXT NOT NULL DEFAULT 'Draft' CHECK(status IN ('Draft','Reviewed','Published')),
          created_by INTEGER NOT NULL, reviewed_by INTEGER, published_by INTEGER,
          created_at TEXT NOT NULL, reviewed_at TEXT, published_at TEXT,
          ruleset_version TEXT NOT NULL DEFAULT 'INDIA-2026-27-reference');
        CREATE TABLE IF NOT EXISTS pay_items_v2 (
          id INTEGER PRIMARY KEY, run_id INTEGER NOT NULL REFERENCES pay_runs_v2(id),
          employee_id INTEGER NOT NULL REFERENCES employees(id),
          data_json TEXT NOT NULL, UNIQUE(run_id,employee_id));
        CREATE INDEX IF NOT EXISTS idx_v2_employee ON pay_items_v2(employee_id,run_id);
        CREATE TABLE IF NOT EXISTS payroll_run_events_v2 (
          id INTEGER PRIMARY KEY,
          run_id INTEGER NOT NULL REFERENCES pay_runs_v2(id),
          action TEXT NOT NULL,
          note TEXT NOT NULL DEFAULT '',
          checklist_json TEXT NOT NULL DEFAULT '{}',
          actor_id INTEGER NOT NULL,
          created_at TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_payroll_events_run ON payroll_run_events_v2(run_id,id);
        ''')

class TaxEstimateIn(BaseModel):
    country:Literal['IN','GB','US','AU','AE']='IN'
    annual_gross:float=Field(ge=0,le=100000000,allow_inf_nan=False)
    regime:str='new'
    deductions:float=Field(default=0,ge=0,le=100000000,allow_inf_nan=False)
    resident:bool=True

@app.get('/api/payroll-v2/rules')
def rules(user=Depends(current_user)):
    return {'supported_tax_calculators':['IN','GB','US','AU','AE'],
       'implemented_pay_run_countries':['IN'], 'snapshot':'2026-11-16',
       'tax_years':{'IN':'2026-27','GB':'2026-27','US':'2026','AU':'2026-27','AE':'2026'},
       'country_options': {
           'IN':{'name':'India','currency':'INR','regimes':['new','old']},
           'GB':{'name':'United Kingdom','currency':'GBP','regimes':['standard','scotland']},
           'US':{'name':'United States','currency':'USD','regimes':['single','married_joint','head_household','married_separate']},
           'AU':{'name':'Australia','currency':'AUD','regimes':['resident']},
           'AE':{'name':'United Arab Emirates','currency':'AED','regimes':['salary']},
       },
       'notes':'Reference salary income tax estimates only. Statutory withholding, payroll payments and filings are NOT implemented.',
       'sources':SOURCES}

@app.post('/api/payroll-v2/tax-estimate')
def tax_preview(body:TaxEstimateIn,response:Response,user=Depends(current_user)):
    response.headers['Cache-Control']='private, no-store'
    try:return estimate_tax(body.country,body.annual_gross,body.regime,body.deductions,body.resident)
    except ValueError as e: raise HTTPException(422,str(e)) from e

# Reference rules only: no personal salary or deduction data is persisted.
TAX_EFFECTIVE_FROM = {'IN':'2026-04-01','GB':'2026-04-06','US':'2026-01-01','AU':'2026-07-01','AE':'2026-01-01'}
TAX_MODES = {'IN':('new','old'), 'GB':('standard','scotland'),
             'US':tuple(tax_engine.US_FILING), 'AU':('resident',), 'AE':('salary',)}
TaxCountry = Literal['IN','GB','US','AU','AE']

@app.on_event('startup')
def init_tax_reference_history():
    if DB_ENGINE != 'sqlite': return
    with db() as c:
        c.executescript("""CREATE TABLE IF NOT EXISTS tax_rule_set_revisions (
            id INTEGER PRIMARY KEY, created_by INTEGER NOT NULL REFERENCES employees(id),
            jurisdiction TEXT NOT NULL, tax_year TEXT NOT NULL, revision_number INTEGER NOT NULL,
            rules_json TEXT NOT NULL, source_url TEXT NOT NULL, effective_from TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(jurisdiction,tax_year,revision_number));""")

class TaxCompareIn(BaseModel):
    country:Literal['IN','GB','US']
    annual_gross:float=Field(ge=0,le=100000000,allow_inf_nan=False)
    deductions:float=Field(default=0,ge=0,le=100000000,allow_inf_nan=False)
    resident:bool=True

@app.post('/api/payroll-v2/tax-compare')
def tax_compare(body:TaxCompareIn,response:Response,user=Depends(current_user)):
    response.headers['Cache-Control']='private, no-store'
    # Compare like currency, same gross and explicit assumptions. Filing eligibility is not determined.
    try:
        if body.deductions>body.annual_gross: raise ValueError('Deductions cannot exceed annual salary.')
        results=[estimate_tax(body.country,body.annual_gross,mode,
                 0 if body.country=='IN' and mode=='new' else body.deductions,body.resident)
                 for mode in TAX_MODES[body.country]]
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc
    return {'country':body.country,'currency':results[0]['currency'],'tax_year':results[0]['tax_year'],
            'annual_gross':results[0]['annual_gross'],'results':results,
            'note':'Illustrative scenarios only. Tax status, residency, filing eligibility and deductions must be independently verified. No payroll or salary records are modified.'}


def tax_reference_snapshot(country):
    # Snapshot the shipped engine; not a legal approval or a user-editable rate override.
    bands={'IN':{'new':tax_engine.INDIA_NEW,'old':tax_engine.INDIA_OLD},
           'GB':{'standard':tax_engine.UK_ENG,'scotland':tax_engine.UK_SCOTLAND},
           'US':{mode:data[0] for mode,data in tax_engine.US_FILING.items()},
           'AU':{'resident':tax_engine.AU_RESIDENT},'AE':{'salary':[]}}[country]
    modes={}
    for mode in TAX_MODES[country]:
        example=estimate_tax(country,0,mode)
        modes[mode]={'bands':[{'upper':cap,'rate':str(rate)} for cap,rate in bands[mode]],
                     'reference_standard_allowance':example['standard_deduction'],
                     'limitations':example['limitations']}
    return {'country':country,'tax_year':example['tax_year'],'currency':example['currency'],
            'ruleset_version':example['ruleset_version'],'source_url':SOURCES[country],
            'effective_from':TAX_EFFECTIVE_FROM[country], 'modes':modes,
            'engine_sha256':hashlib.sha256(Path(tax_engine.__file__).read_bytes()).hexdigest(),
            'scope':'Fixed-year reference only; not legal validation, statutory withholding or payroll rules activation.'}

@app.get('/api/payroll-v2/tax-rule-history')
def tax_rule_history(country:TaxCountry,response:Response,user=Depends(require_hr)):
    response.headers['Cache-Control']='private, no-store'
    with db() as c:
        records=rows(c.execute("""SELECT r.id,r.jurisdiction,r.tax_year,r.revision_number,r.source_url,
          r.effective_from,r.created_at,r.rules_json,e.name AS recorded_by
          FROM tax_rule_set_revisions r JOIN employees e ON e.id=r.created_by
          WHERE r.jurisdiction=? ORDER BY r.id DESC LIMIT 100""",(country,)))
    for record in records:
        data=record.pop('rules_json')
        if isinstance(data,(str,bytes)): data=json.loads(data)
        if not isinstance(data,dict): data={}
        record['ruleset_version']=data.get('ruleset_version','Unspecified')
        record['engine_sha256']=data.get('engine_sha256','')
    current=tax_reference_snapshot(country)
    return {'current':current,'items':records,'limit':100}

class TaxRuleRecordIn(BaseModel):
    country:TaxCountry

@app.post('/api/payroll-v2/tax-rule-history')
def record_tax_reference(body:TaxRuleRecordIn,response:Response,user=Depends(require_hr)):
    response.headers['Cache-Control']='private, no-store'
    snapshot=tax_reference_snapshot(body.country)
    serialized=json.dumps(snapshot,sort_keys=True,separators=(',',':'))
    with db() as c:
        write_lock(c,DB_ENGINE)
        # Stable existing employee row serializes reference-history writes by all administrators.
        c.execute('SELECT id FROM employees ORDER BY id LIMIT 1'+lock_clause(DB_ENGINE)).fetchone()
        latest=c.execute("""SELECT id,revision_number,rules_json FROM tax_rule_set_revisions
          WHERE jurisdiction=? AND tax_year=? ORDER BY revision_number DESC LIMIT 1"""+lock_clause(DB_ENGINE),
          (body.country,snapshot['tax_year'])).fetchone()
        if latest:
            prior=latest['rules_json']
            if isinstance(prior,(str,bytes)): prior=json.loads(prior)
            if prior==snapshot:
                return {'id':latest['id'],'revision_number':latest['revision_number'],'created':False}
        revision=(int(latest['revision_number'])+1) if latest else 1
        cursor=c.execute("""INSERT INTO tax_rule_set_revisions
          (created_by,jurisdiction,tax_year,revision_number,rules_json,source_url,effective_from,created_at)
          VALUES(?,?,?,?,?,?,?,?)""",(user['id'],body.country,snapshot['tax_year'],revision,serialized,
          snapshot['source_url'],snapshot['effective_from'],datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')))
        audit(c,user['id'],'tax_reference_recorded',body.country,f"{snapshot['tax_year']} revision {revision}; reference only")
        return {'id':cursor.lastrowid,'revision_number':revision,'created':True}

class SalaryIn(BaseModel):
    employee_id:int=Field(gt=0)
    basic:float=Field(ge=0,le=10000000)
    hra:float=Field(ge=0,le=10000000)
    allowance:float=Field(ge=0,le=10000000)
    pf_enabled:bool=False
    esi_enabled:bool=False
    pf_cap:float=Field(default=15000,ge=0,le=1000000)
    professional_tax:float=Field(default=0,ge=0,le=100000)
    other_deductions:float=Field(default=0,ge=0,le=1000000)
    tax_regime:Literal['new','old']='new'
    tds_mode:Literal['estimate','manual']='estimate'
    monthly_tds:float=Field(default=0,ge=0,le=10000000)
    expected_updated_at:str|None=Field(default=None,max_length=191)

@app.get('/api/payroll-v2/salary-packages')
def salary_packages(include_deleted:bool=False,user=Depends(require_hr)):
    with db() as c:
        return rows(c.execute('''SELECT p.*,e.name employee_name,e.code,CASE WHEN e.account_active=1 AND e.account_deleted_at IS NULL THEN 1 ELSE 0 END AS active FROM salary_packages p
          JOIN employees e ON e.id=p.employee_id WHERE (?=1 OR e.account_deleted_at IS NULL) ORDER BY e.name''',(int(include_deleted),)))

@app.put('/api/payroll-v2/salary-packages/{employee_id}')
def save_salary(employee_id:int,body:SalaryIn,user=Depends(require_hr)):
    if employee_id!=body.employee_id:raise HTTPException(422,'Employee ID mismatch')
    with db() as c:
        write_lock(c,DB_ENGINE)
        if not c.execute('SELECT id FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL'+lock_clause(DB_ENGINE),(employee_id,)).fetchone():
            raise HTTPException(404,'Active employee not found')
        # Require positive core salary and explicit payroll administrator setup.
        if body.basic+body.hra+body.allowance<=0:raise HTTPException(422,'Salary package cannot be zero')
        if body.esi_enabled and body.basic+body.hra+body.allowance>21000:
            raise HTTPException(422,'ESI eligibility for wages above INR 21,000 requires specialist review. Existing insured employees may remain covered to the end of the contribution period (and a higher threshold can apply to persons with disabilities). If ESI should be off pending assessment, uncheck ESI and save the salary package.')
        previous=c.execute('SELECT updated_at FROM salary_packages WHERE employee_id=?'+lock_clause(DB_ENGINE),(employee_id,)).fetchone()
        if body.expected_updated_at is not None and body.expected_updated_at != (previous['updated_at'] if previous else ''):
            raise HTTPException(409,'Salary package changed since you opened it. Reload the saved package before editing again.')
        stamp=now()
        data=body.model_dump()
        c.execute('''INSERT INTO salary_packages(employee_id,country,currency,basic,hra,allowance,pf_enabled,esi_enabled,pf_cap,
                     professional_tax,other_deductions,tax_regime,tds_mode,monthly_tds,updated_by,updated_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(employee_id) DO UPDATE SET basic=excluded.basic,hra=excluded.hra,allowance=excluded.allowance,
            pf_enabled=excluded.pf_enabled,esi_enabled=excluded.esi_enabled,pf_cap=excluded.pf_cap,
            professional_tax=excluded.professional_tax,other_deductions=excluded.other_deductions,
            tax_regime=excluded.tax_regime,tds_mode=excluded.tds_mode,monthly_tds=excluded.monthly_tds,
            updated_by=excluded.updated_by,updated_at=excluded.updated_at''',
            (employee_id,'IN','INR',data['basic'],data['hra'],data['allowance'],int(body.pf_enabled),int(body.esi_enabled),
             body.pf_cap,body.professional_tax,body.other_deductions,body.tax_regime,body.tds_mode,body.monthly_tds,user['id'],stamp))
        audit(c,user['id'],'payroll.salary_package_updated',f'employee:{employee_id}','No amounts stored in audit details')
        return {'employee_id':employee_id,'updated_at':stamp,'message':'Salary package saved. Existing payroll run snapshots do not change.'}

class PayrollDeleteRequest(BaseModel):
    """A deliberately explicit confirmation for destructive payroll actions."""
    confirm: Literal['DELETE']
    reason: str = Field(min_length=8, max_length=300)
    expected_updated_at: str|None = Field(default=None,max_length=191)

    expected_review_token: str|None = Field(default=None,pattern=r"^[0-9a-f]{64}$")
    preserve_adjustments: bool = False

    @model_validator(mode='after')
    def meaningful_reason(self):
        self.reason = self.reason.strip()
        if len(self.reason) < 8:
            raise ValueError('Provide a deletion reason with at least eight characters')
        return self


@app.delete('/api/payroll-v2/salary-packages/{employee_id}')
def delete_salary_package(employee_id: int, body: PayrollDeleteRequest, user=Depends(require_hr)):
    """Delete an active salary configuration, never any historical snapshots."""
    with db() as c:
        write_lock(c,DB_ENGINE)
        c.execute('SELECT id FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(employee_id,)).fetchone()
        package = c.execute('SELECT employee_id,updated_at FROM salary_packages WHERE employee_id=?'+lock_clause(DB_ENGINE),
                            (employee_id,)).fetchone()
        if package is None:
            raise HTTPException(404, 'Salary package not found')
        if body.expected_updated_at is not None and body.expected_updated_at != package['updated_at']:
            raise HTTPException(409,'Salary package changed. Refresh before deleting it.')
        # Adjustments reference employees, not salary_packages. Retaining them is safe
        # and avoids forcing deletion of adjustments belonging to published payroll.
        # Older callers must explicitly opt in before removing a package with adjustments.
        retained = len(c.execute('SELECT id FROM pay_adjustments_v2 WHERE employee_id=?'+lock_clause(DB_ENGINE),
                                 (employee_id,)).fetchall())
        if retained and not body.preserve_adjustments:
            raise HTTPException(409, 'This employee has monthly adjustments. Confirm removal of the salary package while retaining those adjustments and historical snapshots.')
        c.execute('DELETE FROM salary_packages WHERE employee_id=?', (employee_id,))
        audit(c, user['id'], 'payroll.salary_package_deleted', f'employee:{employee_id}',
              f'Administrator deletion; reason={body.reason}; retained adjustments={retained}; historical payroll snapshots retained')
    return {'deleted': True, 'employee_id': employee_id, 'retained_adjustments': retained,
            'message': 'Salary package removed. Monthly adjustments, previous payroll snapshots and employee records remain unchanged.'}


class PayrollAdjustmentIn(BaseModel):
    employee_id:int=Field(gt=0)
    month:str=Field(pattern=r'^\d{4}-(0[1-9]|1[0-2])$')
    bonus:float=Field(default=0,ge=0,le=10000000)
    reimbursements:float=Field(default=0,ge=0,le=10000000)
    extra_deductions:float=Field(default=0,ge=0,le=10000000)
    days_worked:int=Field(default=30,ge=0,le=31)
    payable_days:int=Field(default=30,ge=1,le=31)
    tds_override:float|None=Field(default=None,ge=0,le=10000000)
    notes:str=Field(default='',max_length=300)
    expected_updated_at:str|None=Field(default=None,max_length=191)
    @model_validator(mode='after')
    def check_days(self):
        if self.days_worked>self.payable_days:raise ValueError('Days worked cannot exceed payable days')
        return self

@app.get('/api/payroll-v2/adjustments')
def adjustments(include_deleted:bool=False,user=Depends(require_hr)):
    with db() as c:
        return rows(c.execute('SELECT a.*,e.name employee_name FROM pay_adjustments_v2 a JOIN employees e ON e.id=a.employee_id WHERE (?=1 OR e.account_deleted_at IS NULL) ORDER BY month DESC,e.name',(int(include_deleted),)))

@app.put('/api/payroll-v2/adjustments/{employee_id}/{month}')
def save_adjustment(employee_id:int,month:str,body:PayrollAdjustmentIn,user=Depends(require_hr)):
    if employee_id!=body.employee_id or month!=body.month:raise HTTPException(422,'Employee or month mismatch')
    if not '2026-04'<=month<='2027-03':raise HTTPException(422,'Unsupported payroll tax year')
    year,mon=map(int,month.split('-'))
    calendar_days=calendar.monthrange(year,mon)[1]
    if body.payable_days>calendar_days or body.days_worked>calendar_days:
        raise HTTPException(422,'Work and payable days cannot exceed days in the selected month')
    with db() as c:
        write_lock(c,DB_ENGINE)
        existing=c.execute('SELECT status FROM pay_runs_v2 WHERE month=?'+lock_clause(DB_ENGINE),(month,)).fetchone()
        if existing and existing['status'] != 'Draft':
            raise HTTPException(409,'A reviewed or published payroll run must not be adjusted. Reopen reviewed runs first.')
        if not c.execute("SELECT id FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL",(employee_id,)).fetchone():
            raise HTTPException(409,'Only active, non-deleted employees may receive new payroll adjustments.')
        if c.execute("SELECT id FROM pay_runs_v2 WHERE month=? AND ruleset_version='MANUAL-verified'",(month,)).fetchone():
            raise HTTPException(409,'Use the individual draft payslip editor for manual-only payroll.')
        if not c.execute('SELECT employee_id FROM salary_packages WHERE employee_id=?'+lock_clause(DB_ENGINE),(employee_id,)).fetchone():
            raise HTTPException(404,'Salary package not found')
        previous=c.execute('SELECT updated_at FROM pay_adjustments_v2 WHERE employee_id=? AND month=?'+lock_clause(DB_ENGINE),(employee_id,month)).fetchone()
        if body.expected_updated_at is not None and body.expected_updated_at != (previous['updated_at'] if previous else ''):
            raise HTTPException(409,'Adjustment changed since you opened it. Reload the saved adjustment before editing again.')
        stamp=now()
        c.execute('''INSERT INTO pay_adjustments_v2(employee_id,month,bonus,reimbursements,extra_deductions,
            days_worked,payable_days,tds_override,notes,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(employee_id,month) DO UPDATE SET bonus=excluded.bonus,
            reimbursements=excluded.reimbursements,extra_deductions=excluded.extra_deductions,
            days_worked=excluded.days_worked,payable_days=excluded.payable_days,
            tds_override=excluded.tds_override,notes=excluded.notes,updated_at=excluded.updated_at''',
            (employee_id,month,body.bonus,body.reimbursements,body.extra_deductions,body.days_worked,
             body.payable_days,body.tds_override,body.notes,stamp))
        audit(c,user['id'],'payroll.adjustment_updated',f'employee:{employee_id}',f'period={month}')
        return {'message':'Adjustment saved. If a Draft payroll run already exists, recalculate it before review.','employee_id':employee_id,'month':month,'updated_at':stamp}

@app.delete('/api/payroll-v2/adjustments/{employee_id}/{month}')
def delete_adjustment(employee_id: int, month: str, body: PayrollDeleteRequest,
                      user=Depends(require_hr)):
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', month):
        raise HTTPException(422, 'Invalid payroll month')
    with db() as c:
        write_lock(c,DB_ENGINE)
        existing=c.execute('SELECT status FROM pay_runs_v2 WHERE month=?'+lock_clause(DB_ENGINE),(month,)).fetchone()
        if existing and existing['status'] != 'Draft':
            raise HTTPException(409,'Reopen reviewed payroll before deleting its adjustment. Published payroll runs are protected.')
        c.execute('SELECT employee_id FROM salary_packages WHERE employee_id=?'+lock_clause(DB_ENGINE),(employee_id,)).fetchone()
        record = c.execute('SELECT id,updated_at FROM pay_adjustments_v2 WHERE employee_id=? AND month=?'+lock_clause(DB_ENGINE),
                           (employee_id, month)).fetchone()
        if record is None:
            raise HTTPException(404, 'Monthly adjustment not found')
        if body.expected_updated_at is not None and body.expected_updated_at != record['updated_at']:
            raise HTTPException(409,'Monthly adjustment changed. Refresh before deleting it.')
        c.execute('DELETE FROM pay_adjustments_v2 WHERE employee_id=? AND month=?',
                  (employee_id, month))
        audit(c, user['id'], 'payroll.adjustment_deleted', f'employee:{employee_id}',
              f'period={month}; reason={body.reason}; no historical snapshot deleted')
    return {'deleted': True, 'employee_id': employee_id, 'month': month,
            'message': 'Monthly adjustment removed; other employee records remain unchanged.'}


def _record_run_event(c, run_id: int, actor_id: int, action: str, note: str, checks: dict):
    c.execute('''INSERT INTO payroll_run_events_v2(run_id,action,note,checklist_json,actor_id,created_at)
        VALUES(?,?,?,?,?,?)''', (run_id,action,note,json.dumps(checks),actor_id,now()))


class PayrollRunCorrection(BaseModel):
    confirm: Literal['RECALCULATE']
    reason: str = Field(min_length=8,max_length=300)

    expected_review_token: str|None = Field(default=None,pattern=r"^[0-9a-f]{64}$")
    expected_recalculation_token: str|None = Field(default=None,pattern=r"^[0-9a-f]{64}$")
    discard_conflicting_corrections: bool = False

    @model_validator(mode='after')
    def valid_reason(self):
        self.reason=self.reason.strip()
        if len(self.reason)<8:raise ValueError('Explain why recalculation is required')
        return self


class PayrollReopen(BaseModel):
    confirm: Literal['REOPEN']
    reason: str = Field(min_length=8,max_length=300)

    expected_review_token: str|None = Field(default=None,pattern=r"^[0-9a-f]{64}$")

    @model_validator(mode='after')
    def valid_reason(self):
        self.reason=self.reason.strip()
        if len(self.reason)<8:raise ValueError('Explain why the review must be reopened')
        return self


def missing_salary_packages(c):
    return rows(c.execute("""SELECT e.id,e.code FROM employees e LEFT JOIN salary_packages p
        ON e.id=p.employee_id WHERE e.account_active=1 AND e.account_deleted_at IS NULL
        AND p.employee_id IS NULL ORDER BY e.code"""))


def run_requires_all(c, run_id):
    # The creation event is immutable for the life of this run. Legacy runs had no policy.
    event=c.execute("SELECT checklist_json FROM payroll_run_events_v2 WHERE run_id=? AND action='created' ORDER BY id LIMIT 1",(run_id,)).fetchone()
    return bool(event and json.loads(event['checklist_json']).get('require_all') is True)


def coverage_blocker(c, run_id):
    if run_requires_all(c,run_id):
        missing=missing_salary_packages(c)
        if missing:
            return f"Full-roster payroll requires salary packages for all active employees ({len(missing)} missing). Configure missing packages before continuing."
    return None


def snapshot_preview_token(month, manual_only, require_all, snapshots, missing):
    """Bind the preview to computed employee snapshots and excluded employee identities."""
    payload={'month':month,'manual_only':manual_only,'require_all':require_all,
             'snapshots':snapshots,'missing':sorted((int(x['id']),str(x['code'])) for x in missing)}
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),default=str).encode()).hexdigest()


def preparation_context(c, month):
    """Read-only review evidence for active employees in the selected pay period.

    Recorded attendance and approved claims are not automatically payable days or
    reimbursements. Leave counts are requests overlapping the month, not days.
    """
    year, mon = map(int, month.split('-'))
    first, last = month+'-01', month+f'-{calendar.monthrange(year,mon)[1]:02d}'
    roster=rows(c.execute("""SELECT e.id AS employee_id,e.code,e.name AS employee_name,
        CASE WHEN p.employee_id IS NULL THEN 0 ELSE 1 END AS configured
        FROM employees e LEFT JOIN salary_packages p ON p.employee_id=e.id
        WHERE e.account_active=1 AND e.account_deleted_at IS NULL ORDER BY e.name,e.id"""))
    by_id={r['employee_id']:r for r in roster}
    metrics=('attendance_records','present_records','pending_corrections','approved_corrections',
             'pending_leave','approved_leave','open_timesheets','approved_timesheets',
             'pending_expenses','approved_expenses','saved_adjustment')
    for r in roster:r.update(dict.fromkeys(metrics,0))
    queries=[
      ("SELECT employee_id,COUNT(*) AS attendance_records,SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) AS present_records FROM attendance WHERE day BETWEEN ? AND ? GROUP BY employee_id",(first,last)),
      ("SELECT employee_id,SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END) AS pending_corrections,SUM(CASE WHEN status='Approved' THEN 1 ELSE 0 END) AS approved_corrections FROM attendance_corrections WHERE work_day BETWEEN ? AND ? GROUP BY employee_id",(first,last)),
      ("SELECT employee_id,SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END) AS pending_leave,SUM(CASE WHEN status='Approved' THEN 1 ELSE 0 END) AS approved_leave FROM leave_requests WHERE start_date<=? AND end_date>=? GROUP BY employee_id",(last,first)),
      ("SELECT employee_id,SUM(CASE WHEN status IN ('Draft','Submitted') THEN 1 ELSE 0 END) AS open_timesheets,SUM(CASE WHEN status='Approved' THEN 1 ELSE 0 END) AS approved_timesheets FROM timesheet_entries WHERE work_day BETWEEN ? AND ? GROUP BY employee_id",(first,last)),
      ("SELECT x.employee_id,SUM(CASE WHEN x.status='Pending' THEN 1 ELSE 0 END) AS pending_expenses,SUM(CASE WHEN x.status='Approved' THEN 1 ELSE 0 END) AS approved_expenses FROM expenses x LEFT JOIN expense_claim_details d ON d.expense_id=x.id WHERE COALESCE(d.expense_date,SUBSTR(x.created_at,1,10)) BETWEEN ? AND ? GROUP BY x.employee_id",(first,last)),
      ("SELECT employee_id,COUNT(*) AS saved_adjustment FROM pay_adjustments_v2 WHERE month=? GROUP BY employee_id",(month,)),
    ]
    for sql,args in queries:
        for result in rows(c.execute(sql,args)):
            r=by_id.get(result['employee_id'])
            if r is not None:
                for key,value in result.items():
                    if key in metrics:r[key]=int(value or 0)
    from compensation_settings_v32 import read_settings
    settings=read_settings(c)['settings']
    return {'month':month,'employees':roster,'totals':{k:sum(r[k] for r in roster) for k in metrics},
            'review_cutoff_day':settings['payroll_cutoff_day']}


@app.get('/api/payroll-v2/preflight')
def payroll_preflight(month: str,manual_only:bool=False,require_all:bool=False,user=Depends(require_hr)):
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',month):
        raise HTTPException(422,'Invalid payroll month')
    if int(month[:4])<1900:raise HTTPException(422,'Invalid payroll year')
    if not manual_only and not '2026-04'<=month<='2027-03':
        raise HTTPException(422,'Only the configured 2026–27 India reference period is supported in estimate mode')
    with db() as c:
        missing=rows(c.execute('''SELECT e.id,e.code FROM employees e LEFT JOIN salary_packages p
                  ON e.id=p.employee_id WHERE e.account_active=1 AND e.account_deleted_at IS NULL AND p.employee_id IS NULL ORDER BY e.code'''))
        packages=rows(c.execute('''SELECT p.employee_id,p.basic,p.hra,p.allowance,p.esi_enabled,p.tds_mode,e.code
                  FROM salary_packages p JOIN employees e ON e.id=p.employee_id
                  WHERE e.account_active=1 AND e.account_deleted_at IS NULL ORDER BY e.code'''))
        adjustments=rows(c.execute('SELECT a.employee_id,a.days_worked,a.payable_days FROM pay_adjustments_v2 a JOIN employees e ON e.id=a.employee_id WHERE a.month=? AND e.account_active=1 AND e.account_deleted_at IS NULL',(month,)))
        old=c.execute('SELECT id,status FROM pay_runs_v2 WHERE month=?',(month,)).fetchone()
        issues=[]
        if not packages:issues.append({'level':'blocker','code':'no_salary_packages','message':'No active salary packages are configured.'})
        if missing:issues.append({'level':'blocker' if require_all else 'warning','code':'missing_packages','message':f'{len(missing)} active employee(s) have no salary package.'+(' Configure them before creating a draft.' if require_all else ' They will be excluded.'),'employee_codes':[x['code'] for x in missing]})
        for p in packages:
            if not manual_only and p['esi_enabled'] and p['basic']+p['hra']+p['allowance']>21000:
                issues.append({'level':'warning','code':'esi_review','message':f'ESI wage review required for employee {p["code"]}.'})
            if not manual_only and p['tds_mode']=='estimate':
                issues.append({'level':'info','code':'estimated_tds','message':f'Employee {p["code"]} uses estimated, not final, TDS.'})
        if old:
            issues.append({'level':'info','code':'period_exists','message':f'A {old["status"].lower()} pay run already exists for this month.'})
        if packages:
            try:
                snapshots=_snapshot_for_period(c,month,manual_only=manual_only)
            except (HTTPException,ValueError) as exc:
                issues.append({'level':'blocker','code':'calculation_failed','message':str(getattr(exc,'detail',exc))})
                snapshots=[]
        else:snapshots=[]
        totals={k:round(sum(i[k] for i in snapshots),2) for k in ('gross','deductions','net','employer_total_estimate')}
        return {'month':month,'manual_only':manual_only,'require_all':require_all,'active_employee_count':len(packages)+len(missing),'configured_employee_count':len(packages),
                'missing_salary_package_count':len(missing),'adjustment_count':len(adjustments),
                'calculated_employee_count':len(snapshots),'issues':issues,'totals':totals,
                'preparation':preparation_context(c,month),
                'can_create_draft':bool(snapshots) and old is None and not any(x['level']=='blocker' for x in issues),
                'existing_run':dict(old) if old else None,
                'preview_token':snapshot_preview_token(month,manual_only,require_all,snapshots,missing),
                'publication_enabled':os.getenv('PAYROLL_PUBLICATION_ENABLED')=='1',
                'notice':'Manual mode: salary structure placeholders only; every employee needs verified amounts.' if manual_only else 'Estimates are not final payroll, tax declarations or payment instructions.'}


class PayRunIn(BaseModel):
    month:str=Field(pattern=r'^\d{4}-(0[1-9]|1[0-2])$')
    manual_only:bool=False
    require_all:bool=False
    expected_preview_token:str|None=Field(default=None,pattern=r'^[0-9a-f]{64}$')

@app.get('/api/payroll-v2/runs')
def run_list(user=Depends(require_hr)):
    with db() as c:
        return rows(c.execute('''SELECT r.*,COUNT(i.id) employee_count
            FROM pay_runs_v2 r LEFT JOIN pay_items_v2 i ON i.run_id=r.id
            GROUP BY r.id ORDER BY r.month DESC'''))


def _snapshot_for_period(c, month: str, manual_only:bool=False) -> list[dict]:
    """Compute a new simulated snapshot without writing anything to the database."""
    packages=rows(c.execute('''SELECT p.*,e.name employee_name,e.code FROM salary_packages p
         JOIN employees e ON e.id=p.employee_id WHERE e.account_active=1 AND e.account_deleted_at IS NULL ORDER BY e.id'''))
    if not packages:raise HTTPException(409,'Create at least one active salary package before starting a pay run')
    adjustments_by_employee={i['employee_id']:i for i in rows(c.execute(
        'SELECT * FROM pay_adjustments_v2 WHERE month=?',(month,)))}
    snapshots=[]
    for p in packages:
        monthly_gross=p['basic']+p['hra']+p['allowance']
        adj=adjustments_by_employee.get(p['employee_id'],{})
        earned_fraction=adj.get('days_worked',30)/adj.get('payable_days',30)
        try:
            tax={'sources':[]} if manual_only else estimate_tax('IN',monthly_gross*12,p['tax_regime'])
            tds=0 if manual_only else p['monthly_tds'] if p['tds_mode']=='manual' else tax['estimated_monthly_tax']
            if adj.get('tds_override') is not None:tds=adj['tds_override']
            statement=estimate_india_monthly_pay(p['basic'],p['hra'],p['allowance']) if manual_only else estimate_india_monthly_pay(p['basic'],p['hra'],p['allowance'],
                 bonus=adj.get('bonus',0),reimbursements=adj.get('reimbursements',0),
                 earned_fraction=earned_fraction,pf_enabled=bool(p['pf_enabled']),
                 esi_enabled=bool(p['esi_enabled']),pf_wage_cap=p['pf_cap'],
                 professional_tax=p['professional_tax'],
                 other_deductions=p['other_deductions']+adj.get('extra_deductions',0),tds=tds)
        except ValueError as e:raise HTTPException(422,f'Employee {p["code"]}: {e}') from e
        statement.update({'employee_id':p['employee_id'],'employee_name':p['employee_name'],'code':p['code'],
            'month':month,'country':'IN','currency':'INR','salary_components':{'basic':p['basic'],'hra':p['hra'],'allowance':p['allowance']},
            'tax_regime':p['tax_regime'],'tds_mode':p['tds_mode'],
            'period_adjustments':{k:adj.get(k) for k in ('bonus','reimbursements','extra_deductions','days_worked','payable_days','tds_override','notes')},
            'tax_reference':tax['sources'],
            'disclaimer':'Illustrative estimate, not validated statutory payroll; no bank transfers or tax filings.'})
        if manual_only:
            statement['manual_entry_required']=True
            statement['period_adjustments']={}
            statement['disclaimer']='Manual entry required: placeholder salary structure only; no statutory estimates.'
        snapshots.append(statement)
    return snapshots

def _draft_has_changes(c, run_id: int, month: str) -> bool:
    """Detect if saved salary packages or adjustments changed since the last snapshot."""
    try:
        run=c.execute('SELECT ruleset_version FROM pay_runs_v2 WHERE id=?',(run_id,)).fetchone()
        expected=_snapshot_for_period(c,month,manual_only=bool(run and run['ruleset_version']=='MANUAL-verified'))
    except (ValueError,HTTPException):
        return True
    stored=rows(c.execute('SELECT employee_id,data_json FROM pay_items_v2 WHERE run_id=?',(run_id,)))
    old={i['employee_id']:json.loads(i['data_json']) for i in stored}
    old={k:v.get('manual_base',v) for k,v in old.items()}
    expected_by_id={i['employee_id']:i for i in expected}
    return old != expected_by_id


@app.post('/api/payroll-v2/runs',status_code=201)
def create_run(body:PayRunIn,user=Depends(require_hr)):
    if int(body.month[:4])<1900:raise HTTPException(422,'Invalid payroll year')
    if not body.manual_only and not '2026-04'<=body.month<='2027-03':
        raise HTTPException(422,'This reference tax rule set only supports India tax year 2026-27 (Apr 2026–Mar 2027)')
    with db() as c:
        write_lock(c,DB_ENGINE)
        if c.execute('SELECT id FROM pay_runs_v2 WHERE month=?',(body.month,)).fetchone():
            raise HTTPException(409,'A pay run already exists for that period. Published snapshots are immutable.')
        missing=rows(c.execute('''SELECT e.id,e.code FROM employees e LEFT JOIN salary_packages p
                  ON e.id=p.employee_id WHERE e.account_active=1 AND e.account_deleted_at IS NULL AND p.employee_id IS NULL ORDER BY e.code'''))
        if body.require_all and missing:
            raise HTTPException(409,'An active employee has no salary package; configure all employees first')
        snapshots=_snapshot_for_period(c,body.month,manual_only=body.manual_only)
        if body.expected_preview_token is not None and body.expected_preview_token!=snapshot_preview_token(body.month,body.manual_only,body.require_all,snapshots,missing):
            raise HTTPException(409,'Payroll inputs changed since the readiness preview. Recheck readiness before creating a draft.')
        result=c.execute('INSERT INTO pay_runs_v2(month,status,created_by,created_at,ruleset_version) VALUES(?,?,?,?,?)',
                  (body.month,'Draft',user['id'],now(),'MANUAL-verified' if body.manual_only else 'INDIA-2026-27-reference'))
        run_id=result.lastrowid
        for item in snapshots:c.execute('INSERT INTO pay_items_v2(run_id,employee_id,data_json) VALUES(?,?,?)',
                    (run_id,item['employee_id'],json.dumps(item)))
        _record_run_event(c,run_id,user['id'],'created','Initial draft created',{'require_all':body.require_all})
        audit(c,user['id'],'payroll.run_created',f'run:{run_id}',f'period={body.month}, staff={len(snapshots)}')
        return {'id':run_id,'month':body.month,'status':'Draft','employee_count':len(snapshots)}

def recalculation_plan(entries, snapshots):
    """Keep exact manual corrections only when their source snapshot is unchanged."""
    old = {item['employee_id']: item for item in entries if 'manual_base' in item}
    new = {item['employee_id']: item for item in snapshots}
    conflicts = [{'employee_id': eid, 'code': item['code'], 'employee_name': item['employee_name'],
                  'reason': 'Salary or adjustment inputs changed' if eid in new else 'Employee no longer included'}
                 for eid, item in sorted(old.items()) if new.get(eid) != item['manual_base']]
    preserved = {eid: item for eid, item in old.items() if new.get(eid) == item['manual_base']}
    merged = [preserved.get(item['employee_id'], item) for item in snapshots]
    # Bind confirmation to both saved corrections and freshly computed source inputs.
    digest = hashlib.sha256(json.dumps({'entries': entries, 'snapshots': snapshots},
        sort_keys=True, separators=(',', ':'), default=str).encode()).hexdigest()
    return merged, {'preserved_count': len(preserved), 'conflicts': conflicts, 'token': digest}


@app.post('/api/payroll-v2/runs/{run_id}/recalculate')
def recalculate_draft(run_id:int,body:PayrollRunCorrection,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        run=c.execute('SELECT * FROM pay_runs_v2 WHERE id=?'+(' FOR UPDATE' if DB_ENGINE=='mysql' else ''),(run_id,)).fetchone()
        if not run:raise HTTPException(404,'Payroll run not found')
        if run['status']!='Draft':raise HTTPException(409,'Only Draft payroll runs may be recalculated. Reopen reviewed runs first; published runs are immutable.')
        check_run_token(c,run,body.expected_review_token)
        blocker=coverage_blocker(c,run_id)
        if blocker:raise HTTPException(409,blocker)
        snapshots=_snapshot_for_period(c,run['month'],manual_only=run['ruleset_version']=='MANUAL-verified')
        # An empty set or calculation error must not erase the previous draft.
        if not snapshots:raise HTTPException(409,'No salary packages are available to recalculate')
        entries=[json.loads(x['data_json']) for x in rows(c.execute('SELECT data_json FROM pay_items_v2 WHERE run_id=? ORDER BY employee_id'+lock_clause(DB_ENGINE),(run_id,)))]
        merged,plan=recalculation_plan(entries,snapshots)
        if body.expected_recalculation_token is not None and body.expected_recalculation_token != plan['token']:
            raise HTTPException(409,'Recalculation inputs changed. Reload the payroll run and inspect the correction impact before retrying.')
        if plan['conflicts'] and not (body.discard_conflicting_corrections and body.expected_recalculation_token == plan['token'] and body.expected_review_token):
            raise HTTPException(409,'Recalculation would discard conflicting manual payslip corrections. Reload the run and explicitly confirm the listed affected employees.')
        previous=len(entries)
        old_by_id={item['employee_id']:item for item in entries}
        new_ids={item['employee_id'] for item in merged}
        for eid in old_by_id.keys()-new_ids:
            c.execute('DELETE FROM pay_items_v2 WHERE run_id=? AND employee_id=?',(run_id,eid))
        for item in merged:
            eid=item['employee_id']
            if eid not in old_by_id:
                c.execute('INSERT INTO pay_items_v2(run_id,employee_id,data_json) VALUES(?,?,?)',(run_id,eid,json.dumps(item)))
            elif item!=old_by_id[eid]:
                c.execute('UPDATE pay_items_v2 SET data_json=? WHERE run_id=? AND employee_id=?',(json.dumps(item),run_id,eid))
        _record_run_event(c,run_id,user['id'],'recalculated',body.reason,{'preserved_manual_corrections':plan['preserved_count'],'discarded_manual_employee_ids':[x['employee_id'] for x in plan['conflicts']]})
        audit(c,user['id'],'payroll.run_recalculated',f'run:{run_id}',f'period={run["month"]}; staff_previous={previous}; staff_new={len(merged)}; corrections_preserved={plan["preserved_count"]}; corrections_discarded={len(plan["conflicts"])}')
        return {'id':run_id,'status':'Draft','previous_employee_count':previous,'employee_count':len(merged),
                'preserved_manual_corrections':plan['preserved_count'],'discarded_manual_corrections':len(plan['conflicts']),
                'message':'Draft updated from current salary and adjustment records; no statements were published.'}


@app.post('/api/payroll-v2/runs/{run_id}/reopen')
def reopen_review(run_id:int,body:PayrollReopen,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        run=c.execute('SELECT * FROM pay_runs_v2 WHERE id=?'+(' FOR UPDATE' if DB_ENGINE=='mysql' else ''),(run_id,)).fetchone()
        if not run:raise HTTPException(404,'Payroll run not found')
        if run['status']!='Reviewed':raise HTTPException(409,'Only Reviewed runs may be reopened. Published statements cannot be changed.')
        check_run_token(c,run,body.expected_review_token)
        c.execute("UPDATE pay_runs_v2 SET status='Draft',reviewed_by=NULL,reviewed_at=NULL WHERE id=?",(run_id,))
        _record_run_event(c,run_id,user['id'],'reopened',body.reason,{})
        audit(c,user['id'],'payroll.run_reopened',f'run:{run_id}',f'period={run["month"]}')
        return {'id':run_id,'status':'Draft','message':'Reviewed run returned to Draft for correction.'}


@app.get('/api/payroll-v2/runs/{run_id}/history')
def run_history(run_id:int,user=Depends(require_hr)):
    with db() as c:
        if not c.execute('SELECT 1 FROM pay_runs_v2 WHERE id=?',(run_id,)).fetchone():
            raise HTTPException(404,'Payroll run not found')
        return rows(c.execute('''SELECT r.id,r.action,r.note,r.checklist_json,r.actor_id,r.created_at,e.name actor_name
                  FROM payroll_run_events_v2 r LEFT JOIN employees e ON r.actor_id=e.id
                  WHERE r.run_id=? ORDER BY r.id DESC''',(run_id,)))


@app.delete('/api/payroll-v2/runs/{run_id}')
def delete_pay_run(run_id: int, body: PayrollDeleteRequest, user=Depends(require_hr)):
    """Delete only unpublished simulations. Remove children explicitly for MySQL FKs."""
    with db() as c:
        write_lock(c,DB_ENGINE)
        record = c.execute('SELECT * FROM pay_runs_v2 WHERE id=?' + (' FOR UPDATE' if DB_ENGINE == 'mysql' else ''),
                           (run_id,)).fetchone()
        if record is None:
            raise HTTPException(404, 'Payroll run not found')
        if record['status'] == 'Published':
            raise HTTPException(409, 'Published payroll statements cannot be deleted. Use the finance correction process.')
        if record['status'] not in ('Draft', 'Reviewed'):
            raise HTTPException(409, 'Only draft or reviewed payroll runs can be removed')
        check_run_token(c,record,body.expected_review_token)
        n = c.execute('SELECT COUNT(*) AS n FROM pay_items_v2 WHERE run_id=?', (run_id,)).fetchone()['n']
        c.execute('DELETE FROM payroll_run_events_v2 WHERE run_id=?', (run_id,))
        c.execute('DELETE FROM pay_items_v2 WHERE run_id=?', (run_id,))
        c.execute('DELETE FROM pay_runs_v2 WHERE id=?', (run_id,))
        audit(c, user['id'], 'payroll.unpublished_run_deleted', f'run:{run_id}',
              f'period={record["month"]}; status={record["status"]}; count={n}; reason={body.reason}')
    return {'deleted': True, 'id': run_id, 'month': record['month'],
            'removed_items': n,
            'message': 'Unpublished payroll run and its snapshot items removed. Salary packages and monthly adjustments are retained.'}


def payroll_review_token(run,entries):
    payload={'id':run['id'],'status':run['status'],'reviewed_at':run['reviewed_at'],'items':entries}
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),default=str).encode()).hexdigest()

def check_run_token(c,run,expected):
    # Optional for legacy callers. Updated workbench supplies the displayed snapshot token.
    if expected is None:return
    entries=[json.loads(x['data_json']) for x in rows(c.execute('SELECT data_json FROM pay_items_v2 WHERE run_id=? ORDER BY employee_id'+lock_clause(DB_ENGINE),(run['id'],)))]
    if payroll_review_token(run,entries)!=expected:
        raise HTTPException(409,'Payroll snapshot changed. Reload the run before recalculating, reopening or deleting it.')

@app.get('/api/payroll-v2/runs/{run_id}')
def run_detail(run_id:int,user=Depends(require_hr)):
    with db() as c:
        run=c.execute('SELECT * FROM pay_runs_v2 WHERE id=?',(run_id,)).fetchone()
        if run is None:raise HTTPException(404,'Pay run not found')
        items=rows(c.execute('SELECT data_json FROM pay_items_v2 WHERE run_id=? ORDER BY employee_id',(run_id,)))
        entries=[json.loads(i['data_json']) for i in items]
        previous=c.execute("SELECT id,month FROM pay_runs_v2 WHERE month<? AND status='Published' ORDER BY month DESC LIMIT 1",(run['month'],)).fetchone()
        variance=[]
        if previous:
            prior=rows(c.execute('SELECT employee_id,data_json FROM pay_items_v2 WHERE run_id=?',(previous['id'],)))
            old_net={r['employee_id']:json.loads(r['data_json'])['net'] for r in prior}
            for item in entries:
                before=old_net.get(item['employee_id'])
                if before is None:
                    variance.append({'employee_id':item['employee_id'],'code':item['code'],'employee_name':item['employee_name'],
                                     'prior_net':None,'current_net':item['net'],'difference':None,'change_percent':None,'flag':True,'reason':'New payroll employee'})
                    continue
                delta=round(item['net']-before,2)
                change_percent=round(delta/before*100,2) if before else None
                flag=abs(delta)>1000 and (before==0 or abs(change_percent)>20)
                variance.append({'employee_id':item['employee_id'],'code':item['code'],'employee_name':item['employee_name'],
                                 'prior_net':before,'current_net':item['net'],'difference':delta,
                                 'change_percent':change_percent,'flag':flag,'reason':'Change exceeds 20% and ₹1,000' if flag else ''})
        out_of_date=_draft_has_changes(c,run_id,run['month']) if run['status']!='Published' else False
        recalc_plan=None
        if run['status']=='Draft':
            try:
                _,recalc_plan=recalculation_plan(entries,_snapshot_for_period(c,run['month'],manual_only=run['ruleset_version']=='MANUAL-verified'))
            except (HTTPException,ValueError):
                pass  # Preserve inspection/download access even if source calculations are invalid.
        blockers=[]
        roster_blocker=coverage_blocker(c,run_id) if run['status']!='Published' else None
        if run['status']=='Reviewed':
            if roster_blocker:blockers.append(roster_blocker)
            if os.getenv('PAYROLL_PUBLICATION_ENABLED')!='1':blockers.append('Payroll publication is disabled in server configuration. Finance must validate the payroll rules and explicitly enable publication.')
            if os.getenv('PAYROLL_DUAL_APPROVAL_ENABLED')=='1' and run['reviewed_by']==user['id']:blockers.append('Independent approval is enabled. A different authorized HR administrator must publish this run.')
            if out_of_date:blockers.append('Salary inputs changed after review. Reopen and recalculate before publishing.')
        return {'run':dict(run),'items':entries,'review_token':payroll_review_token(run,entries),'manual_pending_count':sum(bool(item.get('manual_entry_required')) for item in entries),'draft_out_of_date':out_of_date,'recalculation_plan':recalc_plan,'publication_blockers':blockers,'require_all':run_requires_all(c,run_id),'coverage_blocker':roster_blocker,'comparison_period':previous['month'] if previous else None,
                'variance':variance,'flagged_variance_count':sum(1 for item in variance if item['flag']),
                'totals':{k:round(sum(item[k] for item in entries),2) for k in ('gross','deductions','net','employer_total_estimate')}}

class RunDecision(BaseModel):
    action:Literal['review','publish']
    reviewed:bool=True
    note:str=Field(default='',max_length=500)
    checklist:dict[str,bool]=Field(default_factory=dict)
    expected_review_token:str|None=Field(default=None,pattern=r'^[0-9a-f]{64}$')

    @model_validator(mode='after')
    def valid_review(self):
        self.note=self.note.strip()
        if self.action=='review':
            if len(self.note)<8:
                raise ValueError('Provide a review note of at least 8 characters')
            if not all(self.checklist.get(k) is True for k in ('roster','adjustments','statutory')):
                raise ValueError('Complete all payroll review checklist items')
        return self

@app.post('/api/payroll-v2/runs/{run_id}/transition')
def transition(run_id:int,body:RunDecision,user=Depends(require_hr)):
    if not body.reviewed:raise HTTPException(422,'Manual HR review is required')
    with db() as c:
        write_lock(c,DB_ENGINE)
        run=c.execute('SELECT * FROM pay_runs_v2 WHERE id=?'+(' FOR UPDATE' if DB_ENGINE=='mysql' else ''),(run_id,)).fetchone()
        if run is None:raise HTTPException(404,'Pay run not found')
        if body.expected_review_token is not None:
            entries=[json.loads(x['data_json']) for x in rows(c.execute('SELECT data_json FROM pay_items_v2 WHERE run_id=? ORDER BY employee_id'+lock_clause(DB_ENGINE),(run_id,)))]
            if payroll_review_token(run,entries)!=body.expected_review_token:
                raise HTTPException(409,'Payroll snapshot changed. Reload the run and review the current figures.')
        if run['status']!='Published':
            blocker=coverage_blocker(c,run_id)
            if blocker:raise HTTPException(409,blocker)
        if body.action=='review':
            if run['ruleset_version']=='MANUAL-verified' and any(json.loads(x['data_json']).get('manual_entry_required') for x in rows(c.execute('SELECT data_json FROM pay_items_v2 WHERE run_id=?',(run_id,)))):
                raise HTTPException(409,'Enter verified manual amounts for every employee before review')
            if run['status']!='Draft':raise HTTPException(409,'Only draft runs can be marked reviewed')
            if _draft_has_changes(c,run_id,run['month']):
                raise HTTPException(409,'Draft salary or attendance inputs have changed. Recalculate the draft before review.')
            c.execute('UPDATE pay_runs_v2 SET status=?,reviewed_at=?,reviewed_by=? WHERE id=?',('Reviewed',now(),user['id'],run_id))
        else:
            if os.getenv('PAYROLL_PUBLICATION_ENABLED') != '1':
                raise HTTPException(503,'Payroll publication is disabled until SASS finance validates the local statutory rule set and enables this workflow.')
            if run['status']!='Reviewed':raise HTTPException(409,'Review the pay run before publishing')
            if _draft_has_changes(c,run_id,run['month']):
                raise HTTPException(409,'Payroll inputs changed after review. Reopen and recalculate before publishing.')
            if os.getenv('PAYROLL_DUAL_APPROVAL_ENABLED')=='1' and run['reviewed_by']==user['id']:
                raise HTTPException(409,'Independent payroll approval is enabled: the reviewer cannot publish the same payroll run')
            c.execute('UPDATE pay_runs_v2 SET status=?,published_at=?,published_by=? WHERE id=?',('Published',now(),user['id'],run_id))
            # Freeze company branding with the published payroll snapshot.
            from payslip_documents import company
            brand=company(c)
            for item in rows(c.execute('SELECT id,data_json FROM pay_items_v2 WHERE run_id=?',(run_id,))):
                snapshot=json.loads(item['data_json']); snapshot['company']=brand
                c.execute('UPDATE pay_items_v2 SET data_json=? WHERE id=?',(json.dumps(snapshot),item['id']))
        _record_run_event(c,run_id,user['id'],body.action,body.note.strip(),body.checklist)
        audit(c,user['id'],f'payroll.run_{body.action}',f'run:{run_id}')
        return {'id':run_id,'status':'Reviewed' if body.action=='review' else 'Published',
                'message':'Statements are visible to staff only after publication; no payments or tax filings were sent.'}

@app.get('/api/payroll-v2/my-statements')
def my_statements(user=Depends(current_user)):
    with db() as c:
        items=rows(c.execute('''SELECT r.status,i.data_json FROM pay_items_v2 i JOIN pay_runs_v2 r ON r.id=i.run_id
             WHERE i.employee_id=? AND r.status='Published' ORDER BY r.month DESC''',(user['id'],)))
        from payslip_documents import public
        return [public(json.loads(i['data_json'])) for i in items]

@app.get('/api/payroll-v2/my-statements/{month}/export.csv')
def export_my_statement(month:str,user=Depends(current_user)):
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',month):raise HTTPException(422,'Invalid payroll month')
    with db() as c:
        statement=c.execute("""SELECT i.data_json FROM pay_items_v2 i
               JOIN pay_runs_v2 r ON r.id=i.run_id
               WHERE i.employee_id=? AND r.month=? AND r.status='Published'""",(user['id'],month)).fetchone()
        if not statement:raise HTTPException(404,'No published statement for this month')
        payload=json.loads(statement['data_json'])
    out=io.StringIO();writer=csv.writer(out)
    writer.writerow(['SASS HRM — SIMULATED PAY STATEMENT','Not proof of bank payment or statutory filing'])
    for name,key in [('Month','month'),('Employee code','code'),('Employee name','employee_name'),('Currency','currency'),
                     ('Gross','gross'),('Reimbursements','reimbursements'),('Employee PF','employee_pf'),('Employee ESI','employee_esi'),
                     ('Professional tax','professional_tax'),('Estimated TDS','income_tax_tds'),('Other deductions','other_deductions'),
                     ('Total deductions','deductions'),('Net simulated salary','net')]:
        value=payload.get(key,'')
        if isinstance(value,str) and value.startswith(('=','+','-','@','\t','\r')):value="'"+value
        writer.writerow([name,value])
    return StreamingResponse(iter([out.getvalue()]),media_type='text/csv',
          headers={'Cache-Control':'no-store, private','X-Content-Type-Options':'nosniff','Content-Disposition':f'attachment; filename="sass-own-pay-statement-{month}.csv"'})


@app.get('/api/payroll-v2/runs/{run_id}/export.csv')
def export_run(run_id:int,user=Depends(require_hr)):
    result=run_detail(run_id,user)
    out=io.StringIO();w=csv.writer(out)
    w.writerow(['Period','Employee code','Employee','Currency','Gross','Reimbursements','Total earnings','PF','ESI','Professional tax','TDS','Other deductions','Total deductions','Net'])
    for i in result['items']:
        # Prefix text to avoid spreadsheet formula injection if names/codes are unexpected.
        def safe(v):
            v=str(v)
            return "'"+v if v and v[0] in ('=','+','-','@','\t','\r') else v
        w.writerow([i['month'],safe(i['code']),safe(i['employee_name']),i['currency'],i['gross'],i.get('reimbursements',0),round(i['gross']+i.get('reimbursements',0),2),i['employee_pf'],i['employee_esi'],i['professional_tax'],i['income_tax_tds'],i['other_deductions'],i['deductions'],i['net']])
    out.seek(0)
    return StreamingResponse(iter([out.getvalue()]),media_type='text/csv',headers={'Cache-Control':'no-store, private','X-Content-Type-Options':'nosniff','Content-Disposition':f'attachment; filename="sass-payroll-{result["run"]["month"]}.csv"'})

# Register secure payslip document and manual correction routes.
import payslip_documents  # noqa: E402,F401
