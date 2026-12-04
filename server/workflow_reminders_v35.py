"""v3.5: Manual, permission-scoped workflow deadline reminders.

No background runner, automatic approvals, emails, or demo records. Reminders
are sent only by an authorized administrator clicking the explicit dispatch
control, and are deduplicated per calendar day, record and recipient.
"""
from __future__ import annotations
from datetime import date, datetime, timedelta, timezone
from typing import Literal
from sqlite3 import IntegrityError
from fastapi import Depends, Query, HTTPException
from pydantic import BaseModel, Field
from main import DB_ENGINE, app, db, rows, current_user, require_hr, audit
from leave_rules import write_lock, lock_clause
from workspace_v30 import settings_row


def utc_now():
    return datetime.now(timezone.utc).isoformat()


@app.on_event('startup')
def init_workflow_reminders():
    with db() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS workflow_reminder_dispatches (
            id INTEGER PRIMARY KEY,
            kind TEXT NOT NULL,
            record_id INTEGER NOT NULL,
            employee_id INTEGER NOT NULL,
            dispatch_day TEXT NOT NULL,
            dispatched_by INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(kind,record_id,employee_id,dispatch_day),
            FOREIGN KEY(employee_id) REFERENCES employees(id),
            FOREIGN KEY(dispatched_by) REFERENCES employees(id)
        );
        ''')
        if DB_ENGINE == 'sqlite':
            c.executescript('''
            CREATE TABLE IF NOT EXISTS notification_delivery_attempts (
                id INTEGER PRIMARY KEY, notification_id INTEGER NOT NULL REFERENCES notifications(id),
                channel TEXT NOT NULL CHECK(channel IN ('email','in_app','push')),
                attempted_at TEXT NOT NULL, result TEXT NOT NULL CHECK(result IN ('pending','sent','failed')),
                error_code TEXT, attempt_number INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(notification_id,channel,attempt_number));
            CREATE INDEX IF NOT EXISTS idx_notification_delivery_attempts_parent ON notification_delivery_attempts(notification_id);
            ''')


TYPES={
    'task': {'label':'HR task', 'page':'tasks'},
    'onboarding': {'label':'Onboarding task', 'page':'onboarding'},
    'helpdesk': {'label':'Helpdesk ticket', 'page':'helpdesk'},
}


def _work_items(conn, user, *, status='all', only_kind=None, record_id=None):
    admin=user['role']=='admin'
    settings=settings_row(conn)
    all_items=[]
    # Bounded, joined queries exclude inactive accounts and prevent stale reminders.
    datasets=[
      ('task', 't.due_date', 't.id', '''SELECT t.id,t.title,t.due_date,t.assignee_id AS employee_id,e.name AS employee_name
        FROM hr_tasks t JOIN employees e ON e.id=t.assignee_id
        WHERE e.account_active=1 AND e.account_deleted_at IS NULL AND t.status IN ('Open','In Progress')''',int(settings['task_warning_days'])),
      ('onboarding', 'o.due_date', 'o.id', '''SELECT o.id,o.title,o.due_date,o.employee_id,e.name AS employee_name
        FROM onboarding o JOIN employees e ON e.id=o.employee_id
        WHERE e.account_active=1 AND e.account_deleted_at IS NULL AND o.status='Pending' ''',int(settings['onboarding_warning_days'])),
      ('helpdesk', 'a.due_date', 't.id', '''SELECT t.id,t.subject AS title,a.due_date,a.assignee_id AS employee_id,e.name AS employee_name
        FROM ticket_assignments a JOIN tickets t ON t.id=a.ticket_id
        JOIN employees e ON e.id=a.assignee_id
        WHERE e.account_active=1 AND e.account_deleted_at IS NULL AND t.status IN ('Open','In Progress')''',int(settings['helpdesk_target_days'])),
    ]
    now=date.today()
    for kind, due_column, id_column, statement, warning in datasets:
        if only_kind is not None and kind != only_kind:
            continue
        where=[f'{due_column} IS NOT NULL', f'{due_column}<?']
        params=[(now+timedelta(days=warning+1)).isoformat()]
        if not admin:
            where.append('e.id=?')
            params.append(user['id'])
        if status in ('overdue','upcoming'):
            where.append(f'{due_column}'+(' < ?' if status=='overdue' else ' >= ?'))
            params.append(now.isoformat())
        if record_id is not None:
            where.append(f'{id_column}=?')
            params.append(record_id)
        sql=statement+' AND '+' AND '.join(where)+f' ORDER BY {due_column} ASC,{id_column} ASC LIMIT 500'
        for item in rows(conn.execute(sql,tuple(params))):
            try:
                deadline=date.fromisoformat(str(item['due_date'])[:10])
            except (ValueError,TypeError):
                continue
            days=(deadline-now).days
            if days>warning:
                continue
            all_items.append({
                'kind':kind,'id':item['id'],'title':item['title'],
                'employee_id':item['employee_id'],'employee_name':item['employee_name'],
                'due_date':deadline.isoformat(),'days_remaining':days,
                'status':'Overdue' if days<0 else ('Due today' if days==0 else 'Upcoming'),
                'page':TYPES[kind]['page']
            })
    all_items.sort(key=lambda x:(x['days_remaining'],x['kind'],x['id']))
    return all_items


@app.get('/api/workflow/reminders')
def list_workflow_reminders(
    status:Literal['all','overdue','upcoming']='all',
    limit:int=Query(default=200,ge=1,le=500),
    user=Depends(current_user)
):
    with db() as c:
        items=_work_items(c,user,status=status)
        ids={(x['kind'],x['id'],x['employee_id']) for x in items}
        # Stored dispatches are used for user-visible today-sent state.
        sent=set()
        if ids:
            recent=rows(c.execute('SELECT kind,record_id,employee_id FROM workflow_reminder_dispatches WHERE dispatch_day=?' + ('' if user['role']=='admin' else ' AND employee_id=?'), (date.today().isoformat(),) if user['role']=='admin' else (date.today().isoformat(),user['id'])))
            sent={(r['kind'],r['record_id'],r['employee_id']) for r in recent}
        for x in items:
            x['sent_today']=(x['kind'],x['id'],x['employee_id']) in sent
        return {'scope':'organization' if user['role']=='admin' else 'personal',
                'total':len(items),'overdue_count':sum(x['days_remaining']<0 for x in items),
                'items':items[:limit], 'manual_delivery_only':True}


class DispatchOptions(BaseModel):
    max_items:int=Field(default=100,ge=1,le=500)
    kind:Literal['task','onboarding','helpdesk']|None=None
    record_id:int|None=Field(default=None,ge=1)


@app.post('/api/workflow/reminders/dispatch')
def dispatch_workflow_reminders(body:DispatchOptions,user=Depends(require_hr)):
    if (body.kind is None)!=(body.record_id is None):
        raise HTTPException(422,'Specify both reminder type and record id for targeted delivery')
    now=utc_now(); day=date.today().isoformat()
    sent=0; already=0
    with db() as c:
        write_lock(c, DB_ENGINE)
        eligible=_work_items(c,user,only_kind=body.kind,record_id=body.record_id)
        if body.kind is not None and not eligible:
            raise HTTPException(404,'No eligible reminder found for this record')
        # Claim the unique dispatch key first. A concurrent MySQL writer may win;
        # only treat an integrity error as a duplicate if the exact key exists.
        # Stable key ordering minimizes lock-order conflicts across batches.
        recent=rows(c.execute('SELECT kind,record_id,employee_id FROM workflow_reminder_dispatches WHERE dispatch_day=?',(day,)))
        known={(r['kind'],r['record_id'],r['employee_id']) for r in recent}
        pending=[x for x in eligible if (x['kind'],x['id'],x['employee_id']) not in known]
        already=len(eligible)-len(pending)
        # Select unsent items by deadline priority, then acquire unique keys in stable order.
        for item in sorted(pending[:body.max_items], key=lambda x: (x['kind'], x['id'], x['employee_id'])):
            key=(item['kind'],item['id'],item['employee_id'],day)
            try:
                c.execute('''INSERT INTO workflow_reminder_dispatches
                  (kind,record_id,employee_id,dispatch_day,dispatched_by,created_at)
                  VALUES(?,?,?,?,?,?)''', (*key,user['id'],now))
            except IntegrityError:
                exists=c.execute('SELECT id FROM workflow_reminder_dispatches WHERE kind=? AND record_id=? AND employee_id=? AND dispatch_day=?' + lock_clause(DB_ENGINE), key).fetchone()
                if not exists:
                    raise
                already+=1
                continue
            label=TYPES[item['kind']]['label']
            timing='overdue' if item['days_remaining']<0 else 'approaching its due date'
            notice=c.execute('''INSERT INTO notifications(employee_id,title,body,created_at)
              VALUES(?,?,?,?)''',
              (item['employee_id'],f'{label} reminder',
               f'Your {label.lower()} #{item["id"]} is {timing}. Review the {label.lower()} section in SASS HRM.',now))
            c.execute("INSERT INTO notification_delivery_attempts(notification_id,channel,attempted_at,result,attempt_number) VALUES(?,?,?,?,?)",
                      (notice.lastrowid,'in_app',datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S'),'sent',1))
            sent+=1
        audit(c,user['id'],'workflow.reminders.dispatched','workflow:manual',f'sent={sent};previously_sent_today={already}')
    return {'sent':sent,'already_sent_today':already,'manual_delivery_only':True}


@app.get('/api/workflow/reminders/my-deliveries')
def my_reminder_deliveries(limit: int=Query(default=30,ge=1,le=100), user=Depends(current_user)):
    """Only the signed-in employee's actual recorded in-app delivery attempts."""
    with db() as c:
        items=rows(c.execute("""SELECT n.id AS notification_id,n.title,a.attempted_at,a.result,a.attempt_number
            FROM notification_delivery_attempts a JOIN notifications n ON n.id=a.notification_id
            WHERE n.employee_id=? AND a.channel='in_app' ORDER BY a.attempted_at DESC,a.id DESC LIMIT ?""",
            (user['id'],limit)))
    return {'items':items,'scope':'personal','note':'Recorded in-app delivery only; does not prove reading or email delivery.'}
