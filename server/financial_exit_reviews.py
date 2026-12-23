"""HR review registers with explicit ownership and immutable finalized records."""
from datetime import date
from decimal import Decimal
from typing import Literal
import json
from fastapi import Depends, HTTPException, Query
from pydantic import Field, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause, leave_today
from personnel_review_workflows import Body, employee, now, pending
from payroll_attendance_reviews import Dated, duplicate
from lifecycle_compliance_reviews import active_category

base='/api/personnel-reviews'

@app.get(base+'/exit-review-parents/{eid}')
def exit_review_parents(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute("SELECT id,last_working_day AS name,status AS code FROM offboarding WHERE employee_id=? AND status IN ('Approved','Closed') ORDER BY id DESC LIMIT 101 OFFSET ?",(eid,offset)))

def exit_parent(c,eid,rid):
    r=c.execute('SELECT status FROM offboarding WHERE id=? AND employee_id=?'+lock_clause(DB_ENGINE),(rid,eid)).fetchone()
    if not r or r['status'] not in ('Approved','Closed'): raise HTTPException(422,'Select an approved or closed exit request for this employee')







class Create3(Dated):
    leave_category:str=Field(min_length=1,max_length=64)
    reconciliation_on:date
    previously_reported_days:str=Field(pattern=r"^[0-9]{1,3}(\.[0-9]{1,2})?$")
    corrected_days:str=Field(pattern=r"^[0-9]{1,3}(\.[0-9]{1,2})?$")
    explanation:str=Field(min_length=1,max_length=1000)
class Decision3(Body):
    status:Literal['Approved','Rejected','Cancelled']

@app.get(base+'/leave-reconciliations/{eid}')
def list_leave_reconciliations(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,leave_category,reconciliation_on,previously_reported_days,corrected_days,explanation,status,reviewed_by,reviewed_at FROM leave_balance_reconciliations WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/leave-reconciliations/{eid}',status_code=201)
def create_leave_reconciliations(eid:int,body:Create3,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        category=active_category(c,body.leave_category)
        if len(category)>64: raise HTTPException(422,"Category exceeds 64 characters")
        if body.reconciliation_on>leave_today(c): raise HTTPException(422,"Reconciliation date cannot be in the future")
        if any(Decimal(v)>366 for v in (body.previously_reported_days,body.corrected_days)) or Decimal(body.previously_reported_days)==Decimal(body.corrected_days): raise HTTPException(422,"Enter different balances between 0 and 366 days")
        duplicate(c,"SELECT id FROM leave_balance_reconciliations WHERE employee_id=? AND LOWER(leave_category)=LOWER(?) AND reconciliation_on=? AND status='Pending'",(eid,category,str(body.reconciliation_on)))
        rid=c.execute('INSERT INTO leave_balance_reconciliations(employee_id,leave_category,reconciliation_on,previously_reported_days,corrected_days,explanation) VALUES(?,?,?,?,?,?)',(eid,category,str(body.reconciliation_on),body.previously_reported_days,body.corrected_days,body.explanation)).lastrowid
        audit(c,user['id'],'phase25.leave_reconciliations.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/leave-reconciliations/{eid}/{rid}')
def decide_leave_reconciliations(eid:int,rid:int,body:Decision3,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=c.execute('SELECT * FROM leave_balance_reconciliations WHERE employee_id=? AND id=?'+lock_clause(DB_ENGINE),(eid,rid)).fetchone();pending(r,'status','Pending')
        if body.status=="Approved": active_category(c,r["leave_category"])
        c.execute('UPDATE leave_balance_reconciliations SET status=?,reviewed_by=?,reviewed_at=? WHERE employee_id=? AND id=?',(body.status,user['id'],now(),eid,rid))
        audit(c,user['id'],'phase25.leave_reconciliations.finalized',f'{eid}:{rid}',body.status);return {'id':rid}



@app.on_event("startup")
def initialize_phase25():
    if DB_ENGINE!="sqlite": return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS leave_balance_reconciliations (
id INTEGER PRIMARY KEY,
 employee_id BIGINT NOT NULL,
 leave_category VARCHAR(64) NOT NULL,
 reconciliation_on DATE NOT NULL,
 previously_reported_days DECIMAL(8,2) NOT NULL,
 corrected_days DECIMAL(8,2) NOT NULL,
 explanation VARCHAR(1000) NOT NULL,
 status VARCHAR(24) NOT NULL DEFAULT 'Pending',
 reviewed_by BIGINT NULL,
 reviewed_at TEXT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (employee_id) REFERENCES employees(id),
 FOREIGN KEY (reviewed_by) REFERENCES employees(id)
);
''')
