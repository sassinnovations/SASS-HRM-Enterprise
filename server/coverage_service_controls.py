"""Phase 32: coverage task execution, service escalation tracking and advisory blackout planning."""
from datetime import date
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import ConfigDict, Field, ValidationError, model_validator
from main import app, db, DB_ENGINE, require_hr, rows, audit
from personnel_review_workflows import Body, pending, now
from leave_rules import write_lock, lock_clause, leave_today

base='/api/coverage-service-controls'
class Handover(Body):
    assignee_id:int=Field(gt=0,strict=True)
    task_title:str=Field(min_length=1,max_length=191)
    due_date:date
class HandoverSnapshot(Body):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=False)
    assignee_id:int|None=Field(gt=0,strict=True)
    task_title:str=Field(min_length=1,max_length=191)
    due_date:date|None
class HandoverEdit(Handover):
    expected:HandoverSnapshot
class HandoverDecision(Body):
    task_status:Literal['done','cancelled']
    expected:HandoverSnapshot|None=None

TaskFilter=Literal['all','open','overdue','done','cancelled']
TaskSort=Literal['newest','oldest','due']
HANDOVER_VIEW_KEY='coverage_handover'
class HandoverView(Body):
    status:TaskFilter='all'
    sort:TaskSort='newest'
    page_size:Literal[10,25,50]=25
class HandoverViewUpdate(Body):
    settings:HandoverView
    expected:HandoverView

def read_handover_view(c,uid):
    r=c.execute('SELECT settings_json FROM employee_service_view_settings WHERE employee_id=? AND module=?',
                (uid,HANDOVER_VIEW_KEY)).fetchone()
    if not r:
        return HandoverView()
    try:
        return HandoverView.model_validate_json(r['settings_json'])
    except (ValidationError,TypeError):
        return HandoverView()

class Escalation(Body):
    assigned_to:int=Field(gt=0,strict=True)
    escalation_level:int=Field(ge=1,le=5,strict=True)
    reason:str=Field(min_length=1,max_length=1000)
class EscalationDecision(Body):
    resolution_status:Literal['Resolved','Cancelled']
class Blackout(Body):
    department_id:int|None=Field(default=None,gt=0,strict=True)
    starts_on:date
    ends_on:date
    reason:str=Field(min_length=1,max_length=500)
    @model_validator(mode='after')
    def validate_dates(self):
        if not date(2000,1,1)<=self.starts_on<=self.ends_on<=date(2100,12,31) or (self.ends_on-self.starts_on).days>365:
            raise ValueError('Enter a valid date range of at most 366 days')
        return self
class BlackoutDecision(Body):
    review_status:Literal['Approved','Rejected','Cancelled']

def plan(c,pid,lock=False):
    r=c.execute('SELECT id,label,status,primary_employee_id,backup_employee_id,starts_on,ends_on FROM leave_coverage_manual_plans WHERE id=? AND deleted_at IS NULL'+(lock_clause(DB_ENGINE) if lock else ''),(pid,)).fetchone()
    if not r: raise HTTPException(404,'Active coverage plan not found')
    return r

def ticket(c,tid,lock=False):
    r=c.execute('SELECT id,status FROM tickets WHERE id=?'+(lock_clause(DB_ENGINE) if lock else ''),(tid,)).fetchone()
    if not r: raise HTTPException(404,'Service ticket not found')
    return r

def active_person(c,eid,admin=False):
    r=c.execute('SELECT id,role FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL'+lock_clause(DB_ENGINE),(eid,)).fetchone()
    if not r or (admin and r['role']!='admin'):raise HTTPException(422,'Select an active authorized assignee')

def handover_fields(c,p,body):
    if body.assignee_id not in (p['primary_employee_id'],p['backup_employee_id']):raise HTTPException(422,'Select the primary or backup employee from this plan')
    active_person(c,body.assignee_id)
    if not str(p['starts_on'])<=body.due_date.isoformat()<=str(p['ends_on']):raise HTTPException(422,'Due date must be within the coverage plan')

def department(c,did):
    if did is not None and not c.execute('SELECT id FROM departments WHERE id=?'+lock_clause(DB_ENGINE),(did,)).fetchone():raise HTTPException(422,'Department not found')

@app.get(base+'/parents/{kind}')
def parents(kind:Literal['coverage','tickets','admins','departments'],search:str=Query('',max_length=191),offset:int=Query(0,ge=0),user=Depends(require_hr)):
    term='%'+search+'%'
    with db() as c:
        if kind=='coverage':
            exact_id=int(search.strip()) if search.strip().isascii() and search.strip().isdigit() and len(search.strip())<=18 else 0
            value=literal_search(search.strip())
            return rows(c.execute("""SELECT p.id,p.label AS name,p.starts_on AS code,p.ends_on,p.status,
                e.name AS primary_name,b.name AS backup_name FROM leave_coverage_manual_plans p
                LEFT JOIN employees e ON e.id=p.primary_employee_id LEFT JOIN employees b ON b.id=p.backup_employee_id
                WHERE p.deleted_at IS NULL AND (p.id=? OR p.label LIKE ? ESCAPE '!' OR e.name LIKE ? ESCAPE '!'
                    OR e.code LIKE ? ESCAPE '!' OR b.name LIKE ? ESCAPE '!' OR b.code LIKE ? ESCAPE '!')
                ORDER BY p.id DESC LIMIT 101 OFFSET ?""",(exact_id,*[value]*5,offset)))
        if kind=='tickets':return rows(c.execute('SELECT id,subject AS name,status AS code FROM tickets WHERE subject LIKE ? ORDER BY id DESC LIMIT 101 OFFSET ?',(term,offset)))
        if kind=='admins':return rows(c.execute("SELECT id,name,code FROM employees WHERE role='admin' AND account_active=1 AND account_deleted_at IS NULL AND (name LIKE ? OR code LIKE ?) ORDER BY name,id LIMIT 101 OFFSET ?",(term,term,offset)))
        return rows(c.execute("SELECT id,name,location AS code FROM departments WHERE name LIKE ? ORDER BY name,id LIMIT 101 OFFSET ?",(term,offset)))

def literal_search(value):
    return '%' + value.replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'


def list_plan_people(c,p):
    return rows(c.execute("""SELECT id,name,code,CASE WHEN id=? THEN 'Primary' ELSE 'Backup' END AS plan_role
        FROM employees WHERE id IN (?,?) AND account_active=1 AND account_deleted_at IS NULL
        ORDER BY CASE WHEN id=? THEN 0 ELSE 1 END,id""",
        (p['primary_employee_id'],p['primary_employee_id'],p['backup_employee_id'],p['primary_employee_id'])))


@app.get(base+'/coverage/{pid}/assignees')
def assignees(pid:int,user=Depends(require_hr)):
    with db() as c:
        return list_plan_people(c,plan(c,pid))


@app.get(base+'/handover-view')
def get_handover_view(user=Depends(require_hr)):
    with db() as c:
        return read_handover_view(c,user['id'])


@app.put(base+'/handover-view')
def save_handover_view(body:HandoverViewUpdate,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        c.execute('SELECT id FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(user['id'],)).fetchone()
        if read_handover_view(c,user['id'])!=body.expected:
            raise HTTPException(409,'Your saved handover view changed. Reload before saving.')
        if body.settings==HandoverView():
            c.execute('DELETE FROM employee_service_view_settings WHERE employee_id=? AND module=?',(user['id'],HANDOVER_VIEW_KEY))
        else:
            c.execute("""INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(?,?,?)
                ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json""",
                (user['id'],HANDOVER_VIEW_KEY,body.settings.model_dump_json()))
        return body.settings


@app.get(base+'/coverage/{pid}/overview')
def handover_overview(pid:int,user=Depends(require_hr)):
    with db() as c:
        p=plan(c,pid)
        today=leave_today(c).isoformat()
        counts=c.execute("""SELECT COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN task_status='open' THEN 1 ELSE 0 END),0) AS open_count,
            COALESCE(SUM(CASE WHEN task_status='open' AND due_date<? THEN 1 ELSE 0 END),0) AS overdue_count,
            COALESCE(SUM(CASE WHEN task_status='done' THEN 1 ELSE 0 END),0) AS done_count,
            COALESCE(SUM(CASE WHEN task_status='cancelled' THEN 1 ELSE 0 END),0) AS cancelled_count
            FROM leave_coverage_handover_tasks WHERE plan_id=?""",(today,pid)).fetchone()
        return {'plan':dict(p),'today':today,'counts':{k:int(counts[k]) for k in counts.keys()},
                'assignees':list_plan_people(c,p)}


@app.get(base+'/coverage/{pid}')
def handovers(pid:int,offset:int=Query(0,ge=0),limit:int=Query(100,ge=1,le=100),
              search:str=Query('',max_length=191),status:TaskFilter='all',sort:TaskSort='newest',
              assignee_id:int|None=Query(None,gt=0),user=Depends(require_hr)):
    with db() as c:
        plan(c,pid)
        today=leave_today(c).isoformat()
        where=['t.plan_id=?'];params=[pid]
        if status=='overdue':
            where.append("t.task_status='open' AND t.due_date<?");params.append(today)
        elif status!='all':
            where.append('t.task_status=?');params.append(status)
        if assignee_id is not None:
            where.append('t.assignee_id=?');params.append(assignee_id)
        if search.strip():
            term=literal_search(search.strip())
            where.append("(t.task_title LIKE ? ESCAPE '!' OR e.name LIKE ? ESCAPE '!' OR e.code LIKE ? ESCAPE '!')")
            params.extend([term]*3)
        order={'newest':'t.id DESC','oldest':'t.id ASC',
               'due':'CASE WHEN t.due_date IS NULL THEN 1 ELSE 0 END,t.due_date ASC,t.id DESC'}[sort]
        return rows(c.execute(f"""SELECT t.id,t.assignee_id,e.name AS assignee,t.task_title,t.due_date,t.task_status,t.created_at,
            CASE WHEN t.task_status='open' AND t.due_date<? THEN 1 ELSE 0 END AS overdue
            FROM leave_coverage_handover_tasks t LEFT JOIN employees e ON e.id=t.assignee_id
            WHERE {' AND '.join(where)} ORDER BY {order} LIMIT ? OFFSET ?""",[today,*params,limit+1,offset]))


def duplicate_handover(c,pid,body,excluding=None):
    query="""SELECT id FROM leave_coverage_handover_tasks WHERE plan_id=? AND assignee_id=?
        AND LOWER(task_title)=LOWER(?) AND task_status='open'"""
    args=[pid,body.assignee_id,body.task_title]
    if excluding is not None:
        query+=' AND id<>?';args.append(excluding)
    if c.execute(query,args).fetchone():
        raise HTTPException(409,'An open matching task already exists')


@app.post(base+'/coverage/{pid}',status_code=201)
def add_handover(pid:int,body:Handover,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);p=plan(c,pid,True);handover_fields(c,p,body)
        duplicate_handover(c,pid,body)
        rid=c.execute('INSERT INTO leave_coverage_handover_tasks(plan_id,assignee_id,task_title,due_date) VALUES(?,?,?,?)',(pid,body.assignee_id,body.task_title,body.due_date.isoformat())).lastrowid
        audit(c,user['id'],'phase32.handover.created',f'{pid}:{rid}');return {'id':rid}


def locked_task(c,pid,rid,expected):
    r=c.execute('SELECT task_status,task_title,assignee_id,due_date FROM leave_coverage_handover_tasks WHERE id=? AND plan_id=?'+lock_clause(DB_ENGINE),(rid,pid)).fetchone()
    pending(r,'task_status','open')
    if expected is not None:
        due=expected.due_date.isoformat() if expected.due_date else None
        if (r['assignee_id'],r['task_title'],str(r['due_date']) if r['due_date'] else None)!=(expected.assignee_id,expected.task_title,due):
            raise HTTPException(409,'This task changed in another session. Reload it before continuing.')
    return r


@app.patch(base+'/coverage/{pid}/{rid}')
def edit_handover(pid:int,rid:int,body:HandoverEdit,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);p=plan(c,pid,True)
        row=locked_task(c,pid,rid,body.expected);handover_fields(c,p,body);duplicate_handover(c,pid,body,rid)
        due=body.due_date.isoformat()
        changes=[name for name,before,after in (
            ('Assignee',row['assignee_id'],body.assignee_id),('Title',row['task_title'],body.task_title),
            ('Due date',str(row['due_date']) if row['due_date'] else None,due)
        ) if before!=after]
        if changes:
            c.execute('UPDATE leave_coverage_handover_tasks SET assignee_id=?,task_title=?,due_date=? WHERE id=? AND plan_id=?',
                      (body.assignee_id,body.task_title,due,rid,pid))
            audit(c,user['id'],'phase55.handover.edited',f'{pid}:{rid}',', '.join(changes))
        return {'id':rid}


@app.put(base+'/coverage/{pid}/{rid}')
def finish_handover(pid:int,rid:int,body:HandoverDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);p=plan(c,pid,True)
        r=locked_task(c,pid,rid,body.expected)
        if body.task_status=='done':
            if r['assignee_id'] not in (p['primary_employee_id'],p['backup_employee_id']):raise HTTPException(409,'Coverage assignee changed; edit or cancel the stale task')
            if not r['due_date'] or not str(p['starts_on'])<=str(r['due_date'])<=str(p['ends_on']):raise HTTPException(409,'Coverage dates changed; edit or cancel the stale task')
            active_person(c,r['assignee_id'])
        c.execute('UPDATE leave_coverage_handover_tasks SET task_status=? WHERE id=? AND plan_id=?',(body.task_status,rid,pid))
        audit(c,user['id'],'phase32.handover.finalized',f'{pid}:{rid}',body.task_status);return {'id':rid}


@app.get(base+'/coverage/{pid}/{rid}/history')
def handover_history(pid:int,rid:int,user=Depends(require_hr)):
    with db() as c:
        plan(c,pid)
        if not c.execute('SELECT id FROM leave_coverage_handover_tasks WHERE id=? AND plan_id=?',(rid,pid)).fetchone():
            raise HTTPException(404,'Handover task not found')
        return rows(c.execute("""SELECT a.id,a.action,a.details,a.created_at,e.name AS actor
            FROM audit_events a LEFT JOIN employees e ON e.id=a.actor_id WHERE a.target=?
            AND a.action IN ('phase32.handover.created','phase32.handover.finalized','phase55.handover.edited')
            ORDER BY a.id DESC LIMIT 100""",(f'{pid}:{rid}',)))

@app.get(base+'/tickets/{tid}')
def escalations(tid:int,offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        ticket(c,tid)
        return rows(c.execute('SELECT t.id,t.assigned_to,e.name AS assignee,t.escalation_level,t.reason,t.resolution_status,t.resolved_at,t.created_at FROM hr_ticket_escalation_records t LEFT JOIN employees e ON e.id=t.assigned_to WHERE t.ticket_id=? ORDER BY t.id DESC LIMIT 101 OFFSET ?',(tid,offset)))
@app.post(base+'/tickets/{tid}',status_code=201)
def add_escalation(tid:int,body:Escalation,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);t=ticket(c,tid,True);active_person(c,body.assigned_to,True)
        if t['status'] in ('Closed','Resolved','Fulfilled','Declined'):raise HTTPException(409,'Cannot escalate a closed or resolved ticket')
        if c.execute("SELECT id FROM hr_ticket_escalation_records WHERE ticket_id=? AND resolution_status='Open'",(tid,)).fetchone():raise HTTPException(409,'Resolve or cancel the existing open escalation first')
        rid=c.execute('INSERT INTO hr_ticket_escalation_records(ticket_id,escalated_by,assigned_to,escalation_level,reason) VALUES(?,?,?,?,?)',(tid,user['id'],body.assigned_to,body.escalation_level,body.reason)).lastrowid
        audit(c,user['id'],'phase32.escalation.created',f'{tid}:{rid}');return {'id':rid}
@app.put(base+'/tickets/{tid}/{rid}')
def finish_escalation(tid:int,rid:int,body:EscalationDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);ticket(c,tid,True)
        r=c.execute('SELECT resolution_status,assigned_to FROM hr_ticket_escalation_records WHERE id=? AND ticket_id=?'+lock_clause(DB_ENGINE),(rid,tid)).fetchone();pending(r,'resolution_status','Open')
        if body.resolution_status=='Resolved' and r['assigned_to']!=user['id']:raise HTTPException(403,'Only the assigned HR administrator may resolve this escalation')
        c.execute('UPDATE hr_ticket_escalation_records SET resolution_status=?,resolved_at=? WHERE id=? AND ticket_id=?',(body.resolution_status,now(),rid,tid))
        audit(c,user['id'],'phase32.escalation.finalized',f'{tid}:{rid}',body.resolution_status);return {'id':rid}

@app.get(base+'/blackouts')
def blackouts(offset:int=Query(0,ge=0),user=Depends(require_hr)):
    with db() as c:
        return rows(c.execute("SELECT b.id,b.department_id,COALESCE(d.name,'Company-wide') AS department,b.starts_on,b.ends_on,b.reason,b.review_status,b.requested_by,b.approved_by FROM leave_blackout_periods b LEFT JOIN departments d ON d.id=b.department_id ORDER BY b.id DESC LIMIT 101 OFFSET ?",(offset,)))
@app.post(base+'/blackouts',status_code=201)
def add_blackout(body:Blackout,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE);department(c,body.department_id)
        rid=c.execute('INSERT INTO leave_blackout_periods(department_id,starts_on,ends_on,reason,requested_by) VALUES(?,?,?,?,?)',(body.department_id,body.starts_on.isoformat(),body.ends_on.isoformat(),body.reason,user['id'])).lastrowid
        audit(c,user['id'],'phase32.blackout.created',str(rid));return {'id':rid}
@app.put(base+'/blackouts/{rid}')
def decide_blackout(rid:int,body:BlackoutDecision,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        r=c.execute('SELECT review_status,requested_by,department_id FROM leave_blackout_periods WHERE id=?'+lock_clause(DB_ENGINE),(rid,)).fetchone()
        if not r:raise HTTPException(404,'Blackout period not found')
        if r['review_status']!='Draft' and not (r['review_status']=='Approved' and body.review_status=='Cancelled'):raise HTTPException(409,'Invalid review transition')
        if body.review_status!='Cancelled' and r['requested_by']==user['id']:raise HTTPException(403,'Independent HR reviewer required')
        if body.review_status=='Approved':department(c,r['department_id'])
        c.execute('UPDATE leave_blackout_periods SET review_status=?,approved_by=? WHERE id=?',(body.review_status,user['id'] if body.review_status=='Approved' else None,rid))
        audit(c,user['id'],'phase32.blackout.finalized',str(rid),body.review_status);return {'id':rid}

@app.on_event('startup')
def initialize_phase32():
    if DB_ENGINE!='sqlite':return
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS leave_coverage_handover_tasks(id INTEGER PRIMARY KEY,plan_id BIGINT REFERENCES leave_coverage_manual_plans(id) ON DELETE SET NULL,assignee_id BIGINT REFERENCES employees(id) ON DELETE SET NULL,task_title VARCHAR(191) NOT NULL,due_date DATE,task_status VARCHAR(24) NOT NULL DEFAULT 'open',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS hr_ticket_escalation_records(id INTEGER PRIMARY KEY,ticket_id BIGINT NOT NULL REFERENCES tickets(id),escalated_by BIGINT NOT NULL REFERENCES employees(id),assigned_to BIGINT REFERENCES employees(id),escalation_level INT NOT NULL DEFAULT 1,due_at TEXT,reason VARCHAR(1000) NOT NULL,resolution_status VARCHAR(24) NOT NULL DEFAULT 'Open',resolved_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,CHECK(escalation_level>0));
CREATE TABLE IF NOT EXISTS leave_blackout_periods(id INTEGER PRIMARY KEY,department_id BIGINT REFERENCES departments(id),starts_on DATE NOT NULL,ends_on DATE NOT NULL,reason VARCHAR(500) NOT NULL,review_status VARCHAR(24) NOT NULL DEFAULT 'Draft',requested_by BIGINT NOT NULL REFERENCES employees(id),approved_by BIGINT REFERENCES employees(id),created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,CHECK(ends_on>=starts_on));
''')
