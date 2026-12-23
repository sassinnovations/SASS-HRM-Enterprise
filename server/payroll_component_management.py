"""HR-only planned compensation components. Never changes payroll runs or salary packages."""
from datetime import date
from decimal import Decimal
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from personnel_review_workflows import Body
from leave_rules import lock_clause, write_lock, leave_today
from interview_management import tagged, token

BASE='/api/compensation/components'
LOCK=lock_clause(DB_ENGINE)
C_FIELDS=('id','component_code','display_name','component_kind','taxable','active')
A_FIELDS=('id','employee_id','component_id','amount','currency','effective_from','effective_to','recorded_by')
class Component(Body):
    component_code:str=Field(min_length=1,max_length=64,pattern=r'^[A-Za-z0-9][A-Za-z0-9_-]*$')
    display_name:str=Field(min_length=1,max_length=191)
    component_kind:Literal['Earning','Deduction','Employer contribution']
    taxable:bool=False
    active:bool=True
class ComponentEdit(Component):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')
class Assignment(Body):
    component_id:int=Field(gt=0)
    amount:Decimal=Field(ge=0,max_digits=14,decimal_places=2,allow_inf_nan=False)
    currency:str=Field(pattern=r'^[A-Z]{3}$')
    effective_from:date
    effective_to:date|None=None
    @model_validator(mode='after')
    def dates(self):
        if self.effective_from.year<1000 or (self.effective_to and self.effective_to<self.effective_from):raise ValueError('Choose a valid effective date range')
        return self
class AssignmentEdit(Assignment):
    expected:str=Field(pattern=r'^[0-9a-f]{64}$')

def component(c,cid,write=False):
    r=c.execute('SELECT * FROM payroll_component_catalog WHERE id=?'+(LOCK if write else ''),(cid,)).fetchone()
    if not r:raise HTTPException(404,'Component not found')
    return r

def employee(c,eid,write=False,active=False):
    r=c.execute('SELECT id,account_active,account_deleted_at FROM employees WHERE id=?'+(LOCK if write else ''),(eid,)).fetchone()
    if not r:raise HTTPException(404,'Employee not found')
    if active and (not r['account_active'] or r['account_deleted_at']):raise HTTPException(422,'Select an active employee')
    return r

def linked(c,cid):
    return bool(c.execute('SELECT id FROM payroll_employee_components WHERE component_id=? LIMIT 1'+LOCK,(cid,)).fetchone() or c.execute('SELECT id FROM payroll_run_component_totals WHERE component_id=? LIMIT 1'+LOCK,(cid,)).fetchone())

def unique(c,code,ignore=0):
    if c.execute('SELECT id FROM payroll_component_catalog WHERE component_code=? AND id<>?'+LOCK,(code.upper(),ignore)).fetchone():raise HTTPException(409,'Component code already exists')

def assignment(c,eid,rid,expected):
    r=c.execute('SELECT * FROM payroll_employee_components WHERE employee_id=? AND id=?'+LOCK,(eid,rid)).fetchone()
    if not r:raise HTTPException(404,'Assignment not found')
    if token(r,A_FIELDS)!=expected:raise HTTPException(409,'Assignment changed; refresh before editing')
    if str(r['effective_from'])<=leave_today(c).isoformat():raise HTTPException(409,'Current and historical assignments are protected')
    return r

def validate_assignment(c,eid,b,ignore=0):
    r=component(c,b.component_id,True)
    if not r['active']:raise HTTPException(422,'Select an active component')
    if b.effective_from<=leave_today(c):raise HTTPException(422,'Planning assignments must start on a future organization date')
    if c.execute('SELECT id FROM payroll_employee_components WHERE employee_id=? AND component_id=? AND id<>? AND effective_from<=? AND (effective_to IS NULL OR effective_to>=?)'+LOCK,(eid,b.component_id,ignore,b.effective_to.isoformat() if b.effective_to else '9999-12-31',b.effective_from.isoformat())).fetchone():raise HTTPException(409,'This component already has an overlapping assignment')

def term(q):return '%'+q.replace('!','!!').replace('%','!%').replace('_','!_')+'%'

@app.get(BASE)
def list_components(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        return [tagged(r,C_FIELDS) for r in c.execute("SELECT * FROM payroll_component_catalog WHERE (component_code LIKE ? ESCAPE '!' OR display_name LIKE ? ESCAPE '!') ORDER BY component_code,id LIMIT 101 OFFSET ?",(term(q),term(q),offset)).fetchall()]

@app.get(BASE+'/employees')
def list_employees(q:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        return rows(c.execute("SELECT id,name,code,department,account_active FROM employees WHERE account_deleted_at IS NULL AND (name LIKE ? ESCAPE '!' OR code LIKE ? ESCAPE '!') ORDER BY name,id LIMIT 101 OFFSET ?",(term(q),term(q),offset)))

@app.post(BASE,status_code=201)
def add_component(b:Component,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);unique(c,b.component_code)
        rid=c.execute('INSERT INTO payroll_component_catalog(component_code,display_name,component_kind,taxable,active,created_by) VALUES(?,?,?,?,?,?)',(b.component_code.upper(),b.display_name,b.component_kind,int(b.taxable),int(b.active),user['id'])).lastrowid
        audit(c,user['id'],'payroll.component.created',str(rid));return {'id':rid}

@app.patch(BASE+'/{cid}')
def edit_component(cid:int,b:ComponentEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=component(c,cid,True)
        if token(r,C_FIELDS)!=b.expected:raise HTTPException(409,'Component changed; refresh before editing')
        if linked(c,cid) and (r['component_code'],r['display_name'],r['component_kind'],bool(r['taxable']))!=(b.component_code.upper(),b.display_name,b.component_kind,b.taxable):raise HTTPException(409,'Linked component metadata is protected; retire it and create a replacement instead')
        unique(c,b.component_code,cid)
        c.execute('UPDATE payroll_component_catalog SET component_code=?,display_name=?,component_kind=?,taxable=?,active=? WHERE id=?',(b.component_code.upper(),b.display_name,b.component_kind,int(b.taxable),int(b.active),cid));audit(c,user['id'],'payroll.component.edited',str(cid));return {'id':cid}

@app.delete(BASE+'/{cid}')
def delete_component(cid:int,expected:str=Query(pattern=r'^[0-9a-f]{64}$'),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);r=component(c,cid,True)
        if token(r,C_FIELDS)!=expected:raise HTTPException(409,'Component changed; refresh before deleting')
        if r['active'] or linked(c,cid):raise HTTPException(409,'Only unused inactive components can be deleted')
        c.execute('DELETE FROM payroll_component_catalog WHERE id=?',(cid,));audit(c,user['id'],'payroll.component.deleted',str(cid));return {'id':cid}

@app.get(BASE+'/employees/{eid}/assignments')
def list_assignments(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid);today=leave_today(c).isoformat()
        result=[]
        for r in c.execute('SELECT a.*,p.display_name,p.component_code,p.active AS component_active FROM payroll_employee_components a JOIN payroll_component_catalog p ON p.id=a.component_id WHERE a.employee_id=? ORDER BY a.effective_from DESC,a.id DESC LIMIT 101 OFFSET ?',(eid,offset)).fetchall():
            item=tagged(r,A_FIELDS);item['amount']=str(r['amount']);item['editable']=str(r['effective_from'])>today;result.append(item)
        return result

@app.post(BASE+'/employees/{eid}/assignments',status_code=201)
def add_assignment(eid:int,b:Assignment,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True,True);validate_assignment(c,eid,b)
        rid=c.execute('INSERT INTO payroll_employee_components(employee_id,component_id,amount,currency,effective_from,effective_to,recorded_by) VALUES(?,?,?,?,?,?,?)',(eid,b.component_id,str(b.amount),b.currency,b.effective_from.isoformat(),b.effective_to.isoformat() if b.effective_to else None,user['id'])).lastrowid
        audit(c,user['id'],'payroll.component.assignment.created',str(rid));return {'id':rid}

@app.patch(BASE+'/employees/{eid}/assignments/{rid}')
def edit_assignment(eid:int,rid:int,b:AssignmentEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True,True);assignment(c,eid,rid,b.expected);validate_assignment(c,eid,b,rid)
        c.execute('UPDATE payroll_employee_components SET component_id=?,amount=?,currency=?,effective_from=?,effective_to=?,recorded_by=? WHERE id=?',(b.component_id,str(b.amount),b.currency,b.effective_from.isoformat(),b.effective_to.isoformat() if b.effective_to else None,user['id'],rid));audit(c,user['id'],'payroll.component.assignment.edited',str(rid));return {'id':rid}

@app.delete(BASE+'/employees/{eid}/assignments/{rid}')
def delete_assignment(eid:int,rid:int,expected:str=Query(pattern=r'^[0-9a-f]{64}$'),confirm:Literal['DELETE']=Query(),user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True);assignment(c,eid,rid,expected)
        c.execute('DELETE FROM payroll_employee_components WHERE id=?',(rid,));audit(c,user['id'],'payroll.component.assignment.deleted',str(rid));return {'id':rid}

@app.on_event('startup')
def sqlite_schema():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS payroll_component_catalog(id INTEGER PRIMARY KEY,component_code TEXT NOT NULL UNIQUE,display_name TEXT NOT NULL,component_kind TEXT NOT NULL,taxable INTEGER NOT NULL DEFAULT 0,active INTEGER NOT NULL DEFAULT 1,created_by INTEGER REFERENCES employees(id),created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS payroll_employee_components(id INTEGER PRIMARY KEY,employee_id INTEGER NOT NULL REFERENCES employees(id),component_id INTEGER NOT NULL REFERENCES payroll_component_catalog(id),amount DECIMAL(14,2) NOT NULL CHECK(amount>=0),currency TEXT NOT NULL,effective_from TEXT NOT NULL,effective_to TEXT,recorded_by INTEGER NOT NULL REFERENCES employees(id),recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(employee_id,component_id,effective_from));
CREATE TABLE IF NOT EXISTS payroll_run_component_totals(id INTEGER PRIMARY KEY,pay_run_id INTEGER REFERENCES pay_runs_v2(id) ON DELETE SET NULL,component_id INTEGER REFERENCES payroll_component_catalog(id) ON DELETE SET NULL,currency_code TEXT NOT NULL,total_amount DECIMAL(18,4) NOT NULL,employee_count INTEGER NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(pay_run_id,component_id,currency_code));
''')
