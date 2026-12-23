"""HR-only lifecycle and compliance registers. Decisions do not execute downstream changes."""
from datetime import date
from decimal import Decimal
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, field_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause, leave_today, category_by_name
from personnel_review_workflows import Body, employee, now, pending
from payroll_attendance_reviews import Dated, duplicate

base='/api/personnel-reviews'

def active_category(c,name):
    row=category_by_name(c,name,lock_clause(DB_ENGINE))
    if not row or not row['active']: raise HTTPException(422,'Select an existing active leave category')
    return row['leave_type']






class CreateLeaveEncashment(Dated):
    leave_category:str=Field(min_length=1,max_length=64)
    days_requested:str=Field(pattern=r"^[0-9]{1,3}(\.[0-9]{1,2})?$")
    calculation_period:str=Field(pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$")
class CreateLeaveEncashmentDecision(Body):
    request_status:Literal['Approved','Rejected','Cancelled']

@app.get(base+'/leave-encashment/{eid}')
def list_leave_encashment(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,leave_category,days_requested,calculation_period,request_status,requested_by,reviewed_by,reviewed_at FROM leave_encashment_requests WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/leave-encashment/{eid}',status_code=201)
def create_leave_encashment(eid:int,body:CreateLeaveEncashment,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        category=active_category(c,body.leave_category)
        if len(category)>64: raise HTTPException(422,"Category name exceeds 64 characters")
        if not (Decimal(0)<Decimal(body.days_requested)<=366): raise HTTPException(422,'Days must be nonzero and within 366 days')
        duplicate(c,"SELECT id FROM leave_encashment_requests WHERE employee_id=? AND LOWER(leave_category)=LOWER(?) AND calculation_period=? AND request_status='Pending'",(eid,category,body.calculation_period))
        rid=c.execute('INSERT INTO leave_encashment_requests(employee_id,leave_category,days_requested,calculation_period,request_status,requested_by) VALUES(?,?,?,?,?,?)',(eid,category,body.days_requested,body.calculation_period,'Pending',user['id'])).lastrowid
        audit(c,user['id'],'review.leave_encashment.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/leave-encashment/{eid}/{rid}')
def decide_leave_encashment(eid:int,rid:int,body:CreateLeaveEncashmentDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        old=c.execute('SELECT request_status,leave_category FROM leave_encashment_requests WHERE id=? AND employee_id=?'+lock_clause(DB_ENGINE),(rid,eid)).fetchone()
        pending(old,'request_status','Pending')
        if body.request_status=='Approved': active_category(c,old['leave_category'])
        c.execute('UPDATE leave_encashment_requests SET request_status=?,reviewed_by=?,reviewed_at=? WHERE id=? AND employee_id=?',(body.request_status,user['id'],now(),rid,eid))
        audit(c,user['id'],'review.leave_encashment.finalized',f'{eid}:{rid}',body.request_status);return {'id':rid}
class CreateLeaveAdjustments(Dated):
    leave_category:str=Field(min_length=1,max_length=80)
    effective_date:date
    delta_days:str=Field(pattern=r"^-?[0-9]{1,3}(\.[0-9]{1,2})?$")
    reason:str=Field(min_length=1,max_length=500)
class CreateLeaveAdjustmentsDecision(Body):
    status:Literal['approved','rejected']

@app.get(base+'/leave-adjustments/{eid}')
def list_leave_adjustments(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,leave_category,effective_date,delta_days,reason,status FROM leave_entitlement_adjustment_requests WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/leave-adjustments/{eid}',status_code=201)
def create_leave_adjustments(eid:int,body:CreateLeaveAdjustments,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        category=active_category(c,body.leave_category)
        if len(category)>80: raise HTTPException(422,"Category name exceeds 80 characters")
        if not (Decimal(0)<abs(Decimal(body.delta_days))<=366): raise HTTPException(422,'Days must be nonzero and within 366 days')
        duplicate(c,"SELECT id FROM leave_entitlement_adjustment_requests WHERE employee_id=? AND LOWER(leave_category)=LOWER(?) AND effective_date=? AND status='pending'",(eid,category,str(body.effective_date) if body.effective_date is not None else None))
        rid=c.execute('INSERT INTO leave_entitlement_adjustment_requests(employee_id,leave_category,effective_date,delta_days,reason,status) VALUES(?,?,?,?,?,?)',(eid,category,str(body.effective_date) if body.effective_date is not None else None,body.delta_days,body.reason,'pending')).lastrowid
        audit(c,user['id'],'review.leave_adjustments.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/leave-adjustments/{eid}/{rid}')
def decide_leave_adjustments(eid:int,rid:int,body:CreateLeaveAdjustmentsDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        old=c.execute('SELECT status,leave_category FROM leave_entitlement_adjustment_requests WHERE id=? AND employee_id=?'+lock_clause(DB_ENGINE),(rid,eid)).fetchone()
        pending(old,'status','pending')
        if body.status=='approved': active_category(c,old['leave_category'])
        c.execute('UPDATE leave_entitlement_adjustment_requests SET status=? WHERE id=? AND employee_id=?',(body.status,rid,eid))
        audit(c,user['id'],'review.leave_adjustments.finalized',f'{eid}:{rid}',body.status);return {'id':rid}

@app.on_event('startup')
def init_lifecycle_schema():
    if DB_ENGINE!='sqlite':return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS leave_encashment_requests (
  id INTEGER PRIMARY KEY,
  employee_id BIGINT NOT NULL,
  leave_category VARCHAR(64) NOT NULL,
  days_requested DECIMAL(7,2) NOT NULL,
  calculation_period VARCHAR(24) NOT NULL,
  request_status VARCHAR(24) NOT NULL DEFAULT 'Pending',
  requested_by BIGINT NOT NULL,
  reviewed_by BIGINT NULL,
  reviewed_at TEXT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (employee_id) REFERENCES employees(id),
  FOREIGN KEY (requested_by) REFERENCES employees(id),
  FOREIGN KEY (reviewed_by) REFERENCES employees(id),
  CHECK (days_requested > 0)
);
CREATE TABLE IF NOT EXISTS leave_entitlement_adjustment_requests (
  id INTEGER PRIMARY KEY,
  employee_id BIGINT NOT NULL,
  leave_category VARCHAR(80) NOT NULL,
  effective_date DATE NOT NULL,
  delta_days DECIMAL(7,2) NOT NULL CHECK (delta_days <> 0),
  reason VARCHAR(500) NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('pending','approved','rejected')),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (employee_id) REFERENCES employees(id)
);
''')
