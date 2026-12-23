"""HR-only operational evidence workflows with explicit record ownership."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, field_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause, leave_today
from personnel_review_workflows import Body, employee, now, pending
from payroll_attendance_reviews import Dated, duplicate

base='/api/personnel-reviews'

def asset_parent(c,eid,aid,states):
    r=c.execute('SELECT status FROM assets WHERE id=? AND employee_id=?'+lock_clause(DB_ENGINE),(aid,eid)).fetchone()
    if not r: raise HTTPException(422,'Select an asset belonging to this employee')
    if r['status'] not in states: raise HTTPException(409,'Asset lifecycle status does not permit this action')

def expense_parent(c,eid,xid):
    if not c.execute('SELECT id FROM expenses WHERE id=? AND employee_id=?'+lock_clause(DB_ENGINE),(xid,eid)).fetchone(): raise HTTPException(422,'Select an expense belonging to this employee')

def exit_eligible(c,eid):
    if not c.execute("SELECT id FROM offboarding WHERE employee_id=? AND status IN ('Approved','Closed') LIMIT 1"+lock_clause(DB_ENGINE),(eid,)).fetchone(): raise HTTPException(422,'Employee must have an approved or closed exit')


@app.get(base+'/asset-review-parents/{eid}')
def asset_review_parents(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute("SELECT id,asset_name AS name,status AS code FROM assets WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?",(eid,offset)))

@app.get(base+'/expense-review-parents/{eid}')
def expense_review_parents(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute("SELECT id,title AS name,status AS code FROM expenses WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?",(eid,offset)))


class Create0(Dated):
    asset_id:int=Field(gt=0,strict=True)
class Decision0(Dated):
    acknowledgement_status:Literal['Acknowledged','Cancelled']
    acknowledgement_reference:str=Field(default='',max_length=191)

@app.get(base+'/asset-custody/{eid}')
def list_asset_custody(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,asset_id,acknowledgement_status,acknowledgement_reference,issued_by,acknowledged_at,created_at FROM asset_custody_acknowledgements WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/asset-custody/{eid}',status_code=201)
def create_asset_custody(eid:int,body:Create0,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        asset_parent(c,eid,body.asset_id,('Assigned',))
        duplicate(c,"SELECT id FROM asset_custody_acknowledgements WHERE employee_id=? AND asset_id=? AND acknowledgement_status='Pending'",(eid,body.asset_id))
        rid=c.execute('INSERT INTO asset_custody_acknowledgements(employee_id,asset_id,issued_by) VALUES(?,?,?)',(eid,body.asset_id,user['id'])).lastrowid
        audit(c,user['id'],'phase26.asset_custody.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/asset-custody/{eid}/{rid}')
def decide_asset_custody(eid:int,rid:int,body:Decision0,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=c.execute('SELECT * FROM asset_custody_acknowledgements WHERE employee_id=? AND id=?'+lock_clause(DB_ENGINE),(eid,rid)).fetchone();pending(r,'acknowledgement_status','Pending')
        if body.acknowledgement_status=='Acknowledged':
            asset_parent(c,eid,r['asset_id'],('Assigned',))
            if not body.acknowledgement_reference: raise HTTPException(422,'Acknowledgement evidence reference is required')
        c.execute('UPDATE asset_custody_acknowledgements SET acknowledgement_status=?,acknowledgement_reference=?,acknowledged_at=? WHERE id=?',(body.acknowledgement_status,body.acknowledgement_reference or None,now() if body.acknowledgement_status=='Acknowledged' else None,rid))
        audit(c,user['id'],'phase26.asset_custody.finalized',f'{eid}:{rid}',body.acknowledgement_status);return {'id':rid}

class Create1(Dated):
    asset_id:int=Field(gt=0,strict=True)
class Decision1(Dated):
    return_status:Literal['Confirmed','Cancelled']
    returned_on:date|None=None
    confirmation_note:str=Field(default='',max_length=1000)
    @field_validator('returned_on',mode='before')
    @classmethod
    def blank_date(cls,v): return None if v=='' else v

@app.get(base+'/asset-return-confirmations/{eid}')
def list_asset_return_confirmations(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,asset_id,return_status,returned_on,confirmed_by,confirmation_note,created_at FROM asset_return_confirmations WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/asset-return-confirmations/{eid}',status_code=201)
def create_asset_return_confirmations(eid:int,body:Create1,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        asset_parent(c,eid,body.asset_id,('Assigned','Maintenance','Returned'))
        duplicate(c,"SELECT id FROM asset_return_confirmations WHERE employee_id=? AND asset_id=? AND return_status='Pending'",(eid,body.asset_id))
        rid=c.execute('INSERT INTO asset_return_confirmations(employee_id,asset_id) VALUES(?,?)',(eid,body.asset_id)).lastrowid
        audit(c,user['id'],'phase26.asset_return_confirmations.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/asset-return-confirmations/{eid}/{rid}')
def decide_asset_return_confirmations(eid:int,rid:int,body:Decision1,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=c.execute('SELECT * FROM asset_return_confirmations WHERE employee_id=? AND id=?'+lock_clause(DB_ENGINE),(eid,rid)).fetchone();pending(r,'return_status','Pending')
        if body.return_status=='Confirmed':
            asset_parent(c,eid,r['asset_id'],('Returned',))
            if not body.returned_on or body.returned_on>leave_today(c) or body.returned_on.year<1000 or not body.confirmation_note: raise HTTPException(422,'Valid actual return date and evidence note are required')
        c.execute('UPDATE asset_return_confirmations SET return_status=?,returned_on=?,confirmed_by=?,confirmation_note=? WHERE id=?',(body.return_status,str(body.returned_on) if body.return_status=='Confirmed' else None,user['id'] if body.return_status=='Confirmed' else None,body.confirmation_note,rid))
        audit(c,user['id'],'phase26.asset_return_confirmations.finalized',f'{eid}:{rid}',body.return_status);return {'id':rid}

class Create2(Dated):
    expense_id:int=Field(gt=0,strict=True)
    receipt_reference:str=Field(min_length=1,max_length=191)
class Decision2(Dated):
    verification_status:Literal['Verified','Rejected','Cancelled']
    exception_code:str=Field(default='',max_length=64)

@app.get(base+'/expense-receipts/{eid}')
def list_expense_receipts(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,expense_id,receipt_reference,verification_status,exception_code,reviewed_by,verified_at,created_at FROM expense_receipt_verification_cases WHERE expense_id IN (SELECT id FROM expenses WHERE employee_id=?) ORDER BY id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/expense-receipts/{eid}',status_code=201)
def create_expense_receipts(eid:int,body:Create2,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        expense_parent(c,eid,body.expense_id)
        duplicate(c,"SELECT id FROM expense_receipt_verification_cases WHERE expense_id=? AND LOWER(receipt_reference)=LOWER(?) AND verification_status='Pending'",(body.expense_id,body.receipt_reference))
        rid=c.execute('INSERT INTO expense_receipt_verification_cases(expense_id,receipt_reference) VALUES(?,?)',(body.expense_id,body.receipt_reference)).lastrowid
        audit(c,user['id'],'phase26.expense_receipts.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/expense-receipts/{eid}/{rid}')
def decide_expense_receipts(eid:int,rid:int,body:Decision2,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=c.execute('SELECT * FROM expense_receipt_verification_cases WHERE expense_id IN (SELECT id FROM expenses WHERE employee_id=?) AND id=?'+lock_clause(DB_ENGINE),(eid,rid)).fetchone();pending(r,'verification_status','Pending')
        expense_parent(c,eid,r['expense_id'])
        if body.verification_status=='Rejected' and not body.exception_code: raise HTTPException(422,'Rejection requires an exception code')
        c.execute('UPDATE expense_receipt_verification_cases SET verification_status=?,exception_code=?,reviewed_by=?,verified_at=? WHERE id=?',(body.verification_status,body.exception_code,user['id'],now(),rid))
        audit(c,user['id'],'phase26.expense_receipts.finalized',f'{eid}:{rid}',body.verification_status);return {'id':rid}

class Create3(Dated):
    clearance_type:Literal['IT equipment','Finance','HR documents','Knowledge handover','Other']
class Decision3(Dated):
    clearance_status:Literal['Completed','Cancelled']
    evidence_reference:str=Field(default='',max_length=191)

@app.get(base+'/exit-clearance/{eid}')
def list_exit_clearance(eid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        employee(c,eid)
        return rows(c.execute('SELECT id,clearance_type,clearance_status,assigned_to,completed_by,completed_at,evidence_reference,created_at FROM employee_exit_clearance_signoffs WHERE employee_id=? ORDER BY id DESC LIMIT 101 OFFSET ?',(eid,offset)))
@app.post(base+'/exit-clearance/{eid}',status_code=201)
def create_exit_clearance(eid:int,body:Create3,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        exit_eligible(c,eid)
        duplicate(c,"SELECT id FROM employee_exit_clearance_signoffs WHERE employee_id=? AND LOWER(clearance_type)=LOWER(?) AND clearance_status='Pending'",(eid,body.clearance_type))
        rid=c.execute('INSERT INTO employee_exit_clearance_signoffs(employee_id,clearance_type,assigned_to) VALUES(?,?,?)',(eid,body.clearance_type,user['id'])).lastrowid
        audit(c,user['id'],'phase26.exit_clearance.created',f'{eid}:{rid}');return {'id':rid}
@app.put(base+'/exit-clearance/{eid}/{rid}')
def decide_exit_clearance(eid:int,rid:int,body:Decision3,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);employee(c,eid,True)
        r=c.execute('SELECT * FROM employee_exit_clearance_signoffs WHERE employee_id=? AND id=?'+lock_clause(DB_ENGINE),(eid,rid)).fetchone();pending(r,'clearance_status','Pending')
        if body.clearance_status=='Completed':
            exit_eligible(c,eid)
            if not body.evidence_reference: raise HTTPException(422,'Clearance evidence reference is required')
        c.execute('UPDATE employee_exit_clearance_signoffs SET clearance_status=?,completed_by=?,completed_at=?,evidence_reference=? WHERE id=?',(body.clearance_status,user['id'] if body.clearance_status=='Completed' else None,now() if body.clearance_status=='Completed' else None,body.evidence_reference or None,rid))
        audit(c,user['id'],'phase26.exit_clearance.finalized',f'{eid}:{rid}',body.clearance_status);return {'id':rid}

    


@app.on_event("startup")
def initialize_phase26():
    if DB_ENGINE!="sqlite": return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS asset_custody_acknowledgements (
id INTEGER PRIMARY KEY,
  asset_id BIGINT NOT NULL,
  employee_id BIGINT NOT NULL,
  acknowledgement_status VARCHAR(24) NOT NULL DEFAULT 'Pending',
  acknowledgement_reference VARCHAR(191) NULL,
  issued_by BIGINT NOT NULL,
  acknowledged_at TEXT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (asset_id) REFERENCES assets(id),
  FOREIGN KEY (employee_id) REFERENCES employees(id),
  FOREIGN KEY (issued_by) REFERENCES employees(id)
);
CREATE TABLE IF NOT EXISTS asset_return_confirmations (
id INTEGER PRIMARY KEY,
 asset_id BIGINT NOT NULL,
 employee_id BIGINT NOT NULL,
 offboarding_id BIGINT NULL,
 return_status VARCHAR(24) NOT NULL DEFAULT 'Pending',
 returned_on DATE NULL,
 confirmed_by BIGINT NULL,
 confirmation_note VARCHAR(1000) NOT NULL DEFAULT '',
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (asset_id) REFERENCES assets(id),
 FOREIGN KEY (employee_id) REFERENCES employees(id),
 FOREIGN KEY (offboarding_id) REFERENCES offboarding(id),
 FOREIGN KEY (confirmed_by) REFERENCES employees(id)
);
CREATE TABLE IF NOT EXISTS expense_receipt_verification_cases (
id INTEGER PRIMARY KEY,
  expense_id BIGINT NOT NULL,
  receipt_reference VARCHAR(191) NOT NULL DEFAULT '',
  verification_status VARCHAR(24) NOT NULL DEFAULT 'Pending',
  exception_code VARCHAR(64) NOT NULL DEFAULT '',
  reviewed_by BIGINT NULL,
  verified_at TEXT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (expense_id) REFERENCES expenses(id),
  FOREIGN KEY (reviewed_by) REFERENCES employees(id)
);
CREATE TABLE IF NOT EXISTS employee_exit_clearance_signoffs (
id INTEGER PRIMARY KEY,
  employee_id BIGINT NOT NULL,
  clearance_type VARCHAR(80) NOT NULL,
  clearance_status VARCHAR(24) NOT NULL DEFAULT 'Pending',
  assigned_to BIGINT NOT NULL,
  completed_by BIGINT NULL,
  completed_at TEXT NULL,
  evidence_reference VARCHAR(191) NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (employee_id) REFERENCES employees(id),
  FOREIGN KEY (assigned_to) REFERENCES employees(id),
  FOREIGN KEY (completed_by) REFERENCES employees(id)
);
''')
