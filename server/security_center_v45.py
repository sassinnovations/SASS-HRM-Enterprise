"""Account security activity: successful logins, user revocation, HR review.

No raw JWT tokens, passwords, IP addresses or device identifiers are collected.
Individual logout retains a non-reusable digest of the signed token body.
"""
import csv
import io
from datetime import date, datetime, timedelta, timezone
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from fastapi import Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator
from leave_rules import write_lock, lock_clause
from main import DB_ENGINE, SESSION_HOURS, app, audit, current_user, db, require_hr, session_claims

LOGIN_RETENTION_DAYS = 180


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@app.on_event('startup')
def init_security_activity_v45():
    with db() as conn:
        conn.executescript('''
        CREATE TABLE IF NOT EXISTS account_login_events (
            id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(employee_id) REFERENCES employees(id));
        CREATE INDEX IF NOT EXISTS idx_login_events_employee_date
            ON account_login_events(employee_id,created_at);
        ''')


    # MySQL creates these additive tables during its normal schema install.
    if DB_ENGINE == 'sqlite':
        with db() as conn:
            conn.executescript('''
            CREATE TABLE IF NOT EXISTS employee_security_session_revocations (
                id INTEGER PRIMARY KEY,
                employee_id INTEGER REFERENCES employees(id) ON DELETE SET NULL,
                session_digest TEXT NOT NULL UNIQUE,
                revoked_at TEXT NOT NULL,
                reason_code TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS ix_employee_security_session_revocations_1
                ON employee_security_session_revocations(employee_id);
            CREATE TABLE IF NOT EXISTS account_login_investigation_notes (
                id INTEGER PRIMARY KEY,
                login_event_id INTEGER REFERENCES account_login_events(id) ON DELETE SET NULL,
                reviewer_id INTEGER REFERENCES employees(id) ON DELETE SET NULL,
                finding_code TEXT NOT NULL,
                review_status TEXT NOT NULL DEFAULT 'open' CHECK(review_status IN ('open','resolved','dismissed')),
                reviewed_at TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS ix_account_login_investigation_notes_1 ON account_login_investigation_notes(login_event_id);
            CREATE INDEX IF NOT EXISTS ix_account_login_investigation_notes_2 ON account_login_investigation_notes(reviewer_id);
            CREATE TABLE IF NOT EXISTS employee_security_preferences (
                employee_id INTEGER PRIMARY KEY REFERENCES employees(id) ON DELETE CASCADE,
                history_limit INTEGER NOT NULL DEFAULT 30,
                display_timezone TEXT NOT NULL DEFAULT 'local'
            );
            CREATE TABLE IF NOT EXISTS employee_security_checklist_settings (
                employee_id INTEGER PRIMARY KEY REFERENCES employees(id) ON DELETE CASCADE,
                status_filter TEXT NOT NULL DEFAULT 'all',
                sort_order TEXT NOT NULL DEFAULT 'due',
                default_due TEXT NOT NULL DEFAULT 'none'
            );
            CREATE TABLE IF NOT EXISTS employee_security_checklist (
                id INTEGER PRIMARY KEY,
                employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                due_on TEXT,
                completed INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_sec_checklist_employee
                ON employee_security_checklist(employee_id,completed,due_on,id);
            ''')


class SecurityDisplayPreferences(BaseModel):
    model_config = ConfigDict(extra='forbid')
    history_limit: Literal[10, 20, 30] = 30
    display_timezone: str = Field(default='local', min_length=2, max_length=80)

    @field_validator('display_timezone')
    @classmethod
    def valid_display_timezone(cls, value: str) -> str:
        # Do not rewrite saved preferences that predate the worldwide selector.
        if value in ('local', 'utc'):
            return value
        try:
            if value.split('/')[0] in ('posix', 'right', 'localtime', 'posixrules'):
                raise ValueError
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ValueError('Select a recognized IANA time zone') from exc
        return value


class SecurityChecklistSettings(BaseModel):
    model_config = ConfigDict(extra='forbid')
    status_filter: Literal['all', 'open', 'completed', 'due'] = 'all'
    sort_order: Literal['due', 'newest', 'title'] = 'due'
    default_due: Literal['none', 'today', 'week'] = 'none'


class SecurityChecklistCompletion(BaseModel):
    model_config = ConfigDict(extra='forbid')
    completed: bool = Field(strict=True)


class SecurityChecklistInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    title: str = Field(min_length=1, max_length=120)
    due_on: date | None = None
    completed: bool = False


def _checklist_values(body: SecurityChecklistInput):
    title = body.title.strip()
    if not title:
        raise HTTPException(422, 'Enter a checklist item title')
    return title, body.due_on.isoformat() if body.due_on else None, int(body.completed), utc_now()


def _checklist_record(conn, employee_id: int, item_id: int):
    row = conn.execute('''SELECT id,title,due_on,completed,updated_at
        FROM employee_security_checklist WHERE employee_id=? AND id=?''',
        (employee_id, item_id)).fetchone()
    if row is None:
        raise HTTPException(404, 'Checklist item not found')
    return {**dict(row), 'completed': bool(row['completed'])}


@app.get('/api/security/me/preferences')
def get_security_preferences(user=Depends(current_user)):
    with db() as conn:
        row = conn.execute('''SELECT history_limit,display_timezone
            FROM employee_security_preferences WHERE employee_id=?''', (user['id'],)).fetchone()
    return SecurityDisplayPreferences(**dict(row)) if row else SecurityDisplayPreferences()


@app.put('/api/security/me/preferences')
def save_security_preferences(body: SecurityDisplayPreferences, user=Depends(current_user)):
    with db() as conn:
        if DB_ENGINE == 'mysql':
            sql = '''INSERT INTO employee_security_preferences
                (employee_id,history_limit,display_timezone) VALUES(?,?,?)
                ON DUPLICATE KEY UPDATE history_limit=?,display_timezone=?'''
        else:
            sql = '''INSERT INTO employee_security_preferences
                (employee_id,history_limit,display_timezone) VALUES(?,?,?)
                ON CONFLICT(employee_id) DO UPDATE SET history_limit=?,display_timezone=?'''
        conn.execute(sql, (user['id'], body.history_limit, body.display_timezone,
                          body.history_limit, body.display_timezone))
    return body


@app.get('/api/security/me/checklist-settings')
def get_security_checklist_settings(user=Depends(current_user)):
    with db() as conn:
        row = conn.execute("""SELECT status_filter,sort_order,default_due
            FROM employee_security_checklist_settings WHERE employee_id=?""", (user['id'],)).fetchone()
    return SecurityChecklistSettings(**dict(row)) if row else SecurityChecklistSettings()


@app.put('/api/security/me/checklist-settings')
def save_security_checklist_settings(body: SecurityChecklistSettings, user=Depends(current_user)):
    values = (body.status_filter, body.sort_order, body.default_due)
    with db() as conn:
        upsert = ('ON DUPLICATE KEY UPDATE' if DB_ENGINE == 'mysql'
                  else 'ON CONFLICT(employee_id) DO UPDATE SET')
        conn.execute(f"""INSERT INTO employee_security_checklist_settings
            (employee_id,status_filter,sort_order,default_due) VALUES(?,?,?,?)
            {upsert} status_filter=?,sort_order=?,default_due=?""", (user['id'], *values, *values))
    return body


@app.get('/api/security/me/checklist')
def my_security_checklist(user=Depends(current_user)):
    with db() as conn:
        entries = conn.execute('''SELECT id,title,due_on,completed,updated_at
           FROM employee_security_checklist WHERE employee_id=?
           ORDER BY completed,CASE WHEN due_on IS NULL THEN 1 ELSE 0 END,due_on,id DESC''',
           (user['id'],)).fetchall()
    return {'items': [{**dict(row), 'completed': bool(row['completed'])} for row in entries]}


@app.post('/api/security/me/checklist', status_code=201)
def add_security_checklist_item(body: SecurityChecklistInput, user=Depends(current_user)):
    values = _checklist_values(body)
    with db() as conn:
        if DB_ENGINE == 'mysql':
            conn.execute('SELECT id FROM employees WHERE id=? FOR UPDATE', (user['id'],)).fetchone()
        else:
            conn.execute('BEGIN IMMEDIATE')
        existing = conn.execute('SELECT COUNT(*) AS total FROM employee_security_checklist WHERE employee_id=?',
                                (user['id'],)).fetchone()
        if existing['total'] >= 100:
            raise HTTPException(409, 'Delete a checklist item before adding another (100 maximum)')
        row = conn.execute('''INSERT INTO employee_security_checklist
            (employee_id,title,due_on,completed,updated_at) VALUES(?,?,?,?,?)''',
            (user['id'], *values))
        return _checklist_record(conn, user['id'], row.lastrowid)


@app.put('/api/security/me/checklist/{item_id}')
def update_security_checklist_item(item_id: int, body: SecurityChecklistInput, user=Depends(current_user)):
    with db() as conn:
        conn.execute('''UPDATE employee_security_checklist
            SET title=?,due_on=?,completed=?,updated_at=? WHERE employee_id=? AND id=?''',
            (*_checklist_values(body), user['id'], item_id))
        return _checklist_record(conn, user['id'], item_id)


@app.patch('/api/security/me/checklist/{item_id}/completion')
def change_security_checklist_completion(item_id: int, body: SecurityChecklistCompletion,
                                         user=Depends(current_user)):
    with db() as conn:
        conn.execute("""UPDATE employee_security_checklist SET completed=?,updated_at=?
            WHERE employee_id=? AND id=?""", (int(body.completed), utc_now(), user['id'], item_id))
        return _checklist_record(conn, user['id'], item_id)


@app.delete('/api/security/me/checklist/{item_id}')
def delete_security_checklist_item(item_id: int, user=Depends(current_user)):
    with db() as conn:
        result = conn.execute('DELETE FROM employee_security_checklist WHERE employee_id=? AND id=?',
                              (user['id'], item_id))
        if not result.rowcount:
            raise HTTPException(404, 'Checklist item not found')
    return {'deleted': True}


def record_successful_login(conn, employee_id: int) -> None:
    """Called only after credentials, account state and rate limit all pass."""
    employee_id = int(employee_id)
    cutoff = (datetime.now(timezone.utc) - timedelta(days=LOGIN_RETENTION_DAYS)).isoformat()
    conn.execute('DELETE FROM account_login_events WHERE employee_id=? AND created_at<?',
                 (employee_id, cutoff))
    conn.execute('INSERT INTO account_login_events(employee_id,created_at) VALUES(?,?)',
                 (employee_id, utc_now()))


@app.get('/api/security/me/activity')
def my_security_activity(response: Response,user=Depends(current_user),session=Depends(session_claims)):
    response.headers['Cache-Control']='private, no-store'
    with db() as conn:
        entries = conn.execute('''SELECT id,created_at FROM account_login_events
            WHERE employee_id=? ORDER BY created_at DESC,id DESC LIMIT 30''',
            (user['id'],)).fetchall()
    return {'events':[dict(e) for e in entries],
            'retention_days':LOGIN_RETENTION_DAYS, 'session_hours':SESSION_HOURS,
            'current_session_expires_at':datetime.fromtimestamp(int(session['exp']),timezone.utc).isoformat(),
            'note':'Only successful account sign-ins are recorded; passwords, devices and IP addresses are not stored.'}


@app.get('/api/security/me/activity/export.csv')
def export_my_sign_ins(start_date: date | None = None, end_date: date | None = None,
                       user=Depends(current_user)):
    """Export the signed-in user's UTC sign-in timestamps only."""
    if start_date and end_date and start_date > end_date:
        raise HTTPException(422, 'The start date cannot be after the end date.')
    cutoff = (datetime.now(timezone.utc) - timedelta(days=LOGIN_RETENTION_DAYS)).isoformat()
    lower = f'{start_date.isoformat()}T00:00:00' if start_date else cutoff
    conditions = ['employee_id=?', 'created_at>=?']
    values = [user['id'], max(cutoff, lower)]
    if end_date:
        conditions.append('created_at<=?')
        values.append(f'{end_date.isoformat()}T23:59:59.999999+00:00')
    statement = ('SELECT created_at FROM account_login_events WHERE ' + ' AND '.join(conditions)
                 + ' ORDER BY created_at DESC,id DESC')
    with db() as conn:
        entries = conn.execute(statement, values).fetchall()
    buffer = io.StringIO(newline='')
    writer = csv.writer(buffer)
    writer.writerow(['signed_in_at_utc'])
    for entry in entries:
        try:
            stamp = datetime.fromisoformat(entry['created_at'])
        except (ValueError, TypeError):
            continue
        if stamp.tzinfo is not None:
            writer.writerow([stamp.astimezone(timezone.utc).isoformat()])
    return Response(content=buffer.getvalue(), media_type='text/csv', headers={
        'Content-Disposition': 'attachment; filename="sass-my-sign-ins.csv"',
        'Cache-Control': 'private, no-store',
        'X-Content-Type-Options': 'nosniff',
    })


@app.post('/api/auth/logout-current')
def revoke_current_session(user=Depends(current_user), session=Depends(session_claims)):
    """Revoke only the presented signed session; keep other sign-ins valid."""
    from leave_rules import write_lock, lock_clause
    with db() as conn:
        write_lock(conn, DB_ENGINE)
        # Serialize duplicate requests for the same employee.
        row = conn.execute('SELECT session_version,account_active,account_deleted_at FROM employees WHERE id=?'
                           + lock_clause(DB_ENGINE), (user['id'],)).fetchone()
        if not row or not row['account_active'] or row['account_deleted_at'] or row['session_version'] != session.get('ver', 0):
            raise HTTPException(401, 'Session is no longer active')
        digest = session['_session_digest']
        if not conn.execute('SELECT id FROM employee_security_session_revocations WHERE session_digest=?', (digest,)).fetchone():
            # MySQL DATETIME uses UTC without an offset; no token or digest is returned.
            stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
            conn.execute('INSERT INTO employee_security_session_revocations(employee_id,session_digest,revoked_at,reason_code) VALUES(?,?,?,?)',
                         (user['id'], digest, stamp, 'owner_logout'))
            audit(conn, user['id'], 'auth.logout_current', f"employee:{user['id']}")
    return {'revoked': True, 'message': 'This session was signed out.'}


@app.post('/api/security/me/revoke-all')
def revoke_my_sessions(user=Depends(current_user)):
    """Revokes current token too; frontend should clear session and return to login."""
    with db() as conn:
        conn.execute('UPDATE employees SET session_version=session_version+1 WHERE id=?',
                     (user['id'],))
        audit(conn, user['id'], 'security.sessions_revoked_by_owner', f"employee:{user['id']}")
    return {'revoked':True, 'message':'All previous sessions revoked. Please sign in again.'}


def _review_window(days: int) -> str:
    if days not in (7, 30, 90, LOGIN_RETENTION_DAYS):
        raise HTTPException(422, 'Review window must be 7, 30, 90 or 180 days')
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


_ACCOUNT_SORTS = {
    'newest': 'id DESC', 'name': 'name ASC,id ASC',
    'recent': 'CASE WHEN last_login IS NULL THEN 1 ELSE 0 END,last_login DESC,id DESC',
    'signins': 'successful_logins DESC,id DESC', 'findings': 'open_reviews DESC,id DESC',
}


def _account_activity_query(q, status, review, days, role, sort):
    q=q.strip().lower()
    if len(q)>100:
        raise HTTPException(422,'Search must be 100 characters or fewer')
    if status not in ('all','active','inactive','never','deleted'):
        raise HTTPException(422,'Invalid account status filter')
    if review not in ('all','open','resolved','dismissed'):
        raise HTTPException(422,'Invalid review filter')
    if role not in ('all','admin','manager','employee') or sort not in _ACCOUNT_SORTS:
        raise HTTPException(422,'Invalid role or sort filter')
    cutoff=_review_window(days)
    where=['e.account_deleted_at IS NOT NULL' if status=='deleted' else 'e.account_deleted_at IS NULL'];params=[]
    if q:
        term=q.replace('!','!!').replace('%','!%').replace('_','!_')
        where.append("(lower(e.name) LIKE ? ESCAPE '!' OR lower(e.email) LIKE ? ESCAPE '!' OR lower(e.code) LIKE ? ESCAPE '!')")
        params.extend(['%'+term+'%']*3)
    if role!='all':where.append('e.role=?');params.append(role)
    if status=='active':where.append('e.account_active=1')
    if status=='inactive':where.append('e.account_active=0')
    if status=='never':
        where.append('NOT EXISTS (SELECT 1 FROM account_login_events n WHERE n.employee_id=e.id AND n.created_at>=?)')
        params.append(cutoff)
    if review!='all':
        where.append('EXISTS (SELECT 1 FROM account_login_events ev JOIN account_login_investigation_notes n ON n.login_event_id=ev.id WHERE ev.employee_id=e.id AND ev.created_at>=? AND n.review_status=?)')
        params.extend([cutoff,review])
    sql=('''SELECT e.id,e.code,e.name,e.email,e.role,e.account_active,e.account_deleted_at,
         (SELECT MAX(n.created_at) FROM account_login_events n WHERE n.employee_id=e.id AND n.created_at>=?) AS last_login,
         (SELECT COUNT(*) FROM account_login_events n WHERE n.employee_id=e.id AND n.created_at>=?) AS successful_logins,
         (SELECT COUNT(*) FROM account_login_events ev JOIN account_login_investigation_notes n ON n.login_event_id=ev.id WHERE ev.employee_id=e.id AND ev.created_at>=? AND n.review_status='open') AS open_reviews
         FROM employees e WHERE '''+ ' AND '.join(where))
    return sql,(cutoff,cutoff,cutoff,*params),_ACCOUNT_SORTS[sort]


@app.get('/api/security/admin/activity')
def review_account_activity(response: Response, q: str='', status: str='all', limit: int=100,
                            offset: int=0, review: str='all', days: int=180, role: str='all',
                            sort: str='newest', actor=Depends(require_hr)):
    response.headers['Cache-Control']='private, no-store'
    if limit<1 or limit>200 or offset<0 or offset>1000000:
        raise HTTPException(422,'Invalid pagination')
    sql,params,order=_account_activity_query(q,status,review,days,role,sort)
    with db() as conn:
        summary=conn.execute('''SELECT COUNT(*) AS matching_accounts,
          COALESCE(SUM(successful_logins),0) AS successful_logins,
          COALESCE(SUM(open_reviews),0) AS open_reviews,
          COALESCE(SUM(CASE WHEN successful_logins=0 THEN 1 ELSE 0 END),0) AS without_signins
          FROM ('''+sql+') AS matched',params).fetchone()
        entries=conn.execute(sql+' ORDER BY '+order+' LIMIT ? OFFSET ?',(*params,limit+1,offset)).fetchall()
    return {'items':[dict(e) for e in entries[:limit]], 'limit':limit, 'offset':offset,
            'has_more':len(entries)>limit, 'retention_days':LOGIN_RETENTION_DAYS,
            'window_days':days,'summary':{k:int(summary[k]) for k in ('matching_accounts','successful_logins','open_reviews','without_signins')},
            'note':f'Counts cover the last {days} days. No device tracking.'}


_REPORT_LIMIT=10000


def _csv_safe(value):
    # Prevent user-controlled names/codes from executing spreadsheet formulas.
    text='' if value is None else str(value)
    return "'"+text if text.lstrip().startswith(('=','+','-','@')) or text.startswith(('\t','\r','\n')) else text


def _security_csv(filename, headers, records):
    output=io.StringIO(newline='')
    writer=csv.writer(output)
    writer.writerow(headers)
    writer.writerows([_csv_safe(v) for v in row] for row in records)
    return Response(content='\ufeff'+output.getvalue(),media_type='text/csv',headers={
        'Content-Disposition':f'attachment; filename="{filename}"',
        'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'})


@app.get('/api/security/admin/activity/export.csv')
def export_admin_activity(q: str='', status: str='all', review: str='all', days: int=180,
                          role: str='all', sort: str='newest', actor=Depends(require_hr)):
    sql,params,order=_account_activity_query(q,status,review,days,role,sort)
    with db() as conn:
        entries=conn.execute(sql+' ORDER BY '+order+' LIMIT ?',(*params,_REPORT_LIMIT+1)).fetchall()
        if len(entries)>_REPORT_LIMIT:
            raise HTTPException(422,'Report exceeds 10,000 accounts. Narrow the filters.')
        audit(conn,actor['id'],'security.admin_activity_exported','security:account_activity',f'window={days}; rows={len(entries)}')
    return _security_csv('sass-account-signin-summary.csv',
        ['employee_code','employee_name','role','account_status','window_days','last_signin_utc','successful_signins','open_findings'],
        [(r['code'],r['name'],r['role'],'deleted' if r['account_deleted_at'] else 'active' if r['account_active'] else 'inactive',days,r['last_login'],r['successful_logins'],r['open_reviews']) for r in entries])


class LoginFinding(BaseModel):
    model_config = ConfigDict(extra='forbid')
    finding_code: Literal['employee_reported', 'unexpected_time', 'manual_review']


class LoginFindingDecision(BaseModel):
    model_config = ConfigDict(extra='forbid')
    review_status: Literal['resolved', 'dismissed']


def review_cutoff():
    return (datetime.now(timezone.utc) - timedelta(days=LOGIN_RETENTION_DAYS)).isoformat()


def _login_review_query(employee_id, status, days, category):
    if status not in ('all','unreviewed','open','resolved','dismissed'):
        raise HTTPException(422, 'Invalid review filter')
    if category not in ('all','employee_reported','unexpected_time','manual_review'):
        raise HTTPException(422, 'Invalid finding category')
    where=['e.employee_id=?','e.created_at>=?'];params=[employee_id,_review_window(days)]
    if status=='unreviewed':where.append('n.id IS NULL')
    elif status!='all':where.append('n.review_status=?');params.append(status)
    if category!='all':where.append('n.finding_code=?');params.append(category)
    sql='''SELECT e.id,e.created_at,n.id AS finding_id,n.finding_code,n.review_status,n.reviewed_at,
            n.created_at AS finding_created_at,r.name AS opened_by
            FROM account_login_events e LEFT JOIN account_login_investigation_notes n ON n.login_event_id=e.id
            LEFT JOIN employees r ON r.id=n.reviewer_id WHERE '''+ ' AND '.join(where)
    return sql,params


def _require_review_account(conn,employee_id):
    if not conn.execute('SELECT id FROM employees WHERE id=? AND account_deleted_at IS NULL',(employee_id,)).fetchone():
        raise HTTPException(404,'Account not found')


@app.get('/api/security/admin/accounts/{employee_id}/login-review')
def login_review_events(employee_id: int, response: Response, limit: int=100, offset: int=0,
                        status: str='all', days: int=180, category: str='all', actor=Depends(require_hr)):
    response.headers['Cache-Control'] = 'private, no-store'
    if limit<1 or limit>200 or offset<0 or offset>1000000:
        raise HTTPException(422, 'Invalid pagination')
    sql,params=_login_review_query(employee_id,status,days,category)
    with db() as conn:
        _require_review_account(conn,employee_id)
        total=conn.execute('SELECT COUNT(*) AS total FROM ('+sql+') AS matched',params).fetchone()['total']
        events=conn.execute(sql+' ORDER BY e.created_at DESC,e.id DESC LIMIT ? OFFSET ?',(*params,limit+1,offset)).fetchall()
    return {'items': [dict(e) for e in events[:limit]], 'retention_days': LOGIN_RETENTION_DAYS,
            'window_days':days,'total':int(total),'limit':limit,'offset':offset,'has_more':len(events)>limit}


@app.get('/api/security/admin/accounts/{employee_id}/login-review/export.csv')
def export_login_review(employee_id: int,status: str='all',days: int=180,category: str='all',actor=Depends(require_hr)):
    sql,params=_login_review_query(employee_id,status,days,category)
    with db() as conn:
        _require_review_account(conn,employee_id)
        events=conn.execute(sql+' ORDER BY e.created_at DESC,e.id DESC LIMIT ?',(*params,_REPORT_LIMIT+1)).fetchall()
        if len(events)>_REPORT_LIMIT:
            raise HTTPException(422,'Report exceeds 10,000 sign-ins. Narrow the filters.')
        audit(conn,actor['id'],'security.login_review_exported',f'employee:{employee_id}',f'window={days}; rows={len(events)}')
    return _security_csv(f'sass-signin-review-{employee_id}.csv',
        ['event_id','signed_in_at_utc','finding','review_status','opened_by','finding_created_at_utc','reviewed_at_utc'],
        [(r['id'],r['created_at'],r['finding_code'],r['review_status'] or 'unreviewed',r['opened_by'],r['finding_created_at'],r['reviewed_at']) for r in events])


def lock_review_event(conn, employee_id, event_id):
    write_lock(conn, DB_ENGINE)
    # Lock the account first, then the event. This serializes duplicate reviews.
    if not conn.execute('SELECT id FROM employees WHERE id=? AND account_deleted_at IS NULL' + lock_clause(DB_ENGINE), (employee_id,)).fetchone():
        raise HTTPException(404, 'Account not found')
    event = conn.execute('SELECT id FROM account_login_events WHERE id=? AND employee_id=? AND created_at>=?' + lock_clause(DB_ENGINE),
                         (event_id, employee_id, review_cutoff())).fetchone()
    if not event:
        raise HTTPException(404, 'Recent sign-in event not found')


@app.post('/api/security/admin/accounts/{employee_id}/login-review/{event_id}', status_code=201)
def open_login_finding(employee_id: int, event_id: int, body: LoginFinding, actor=Depends(require_hr)):
    with db() as conn:
        lock_review_event(conn, employee_id, event_id)
        if conn.execute('SELECT id FROM account_login_investigation_notes WHERE login_event_id=?' + lock_clause(DB_ENGINE), (event_id,)).fetchone():
            raise HTTPException(409, 'This sign-in already has a review record')
        result = conn.execute('INSERT INTO account_login_investigation_notes(login_event_id,reviewer_id,finding_code,review_status) VALUES(?,?,?,?)',
                              (event_id, actor['id'], body.finding_code, 'open'))
        audit(conn, actor['id'], 'security.login_review_opened', f'login_event:{event_id}', body.finding_code)
        return {'id': result.lastrowid, 'review_status': 'open'}


@app.patch('/api/security/admin/accounts/{employee_id}/login-review/{event_id}')
def close_login_finding(employee_id: int, event_id: int, body: LoginFindingDecision, actor=Depends(require_hr)):
    with db() as conn:
        lock_review_event(conn, employee_id, event_id)
        row = conn.execute('SELECT id,review_status FROM account_login_investigation_notes WHERE login_event_id=?' + lock_clause(DB_ENGINE), (event_id,)).fetchone()
        if not row:
            raise HTTPException(404, 'Review record not found')
        if row['review_status'] != 'open':
            raise HTTPException(409, 'Review already finalized; refresh before proceeding')
        stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        conn.execute('UPDATE account_login_investigation_notes SET review_status=?,reviewed_at=? WHERE id=?', (body.review_status, stamp, row['id']))
        audit(conn, actor['id'], 'security.login_review_closed', f'login_event:{event_id}', body.review_status)
        return {'id': row['id'], 'review_status': body.review_status}


@app.get('/api/security/admin/activity/insights')
def admin_activity_insights(response: Response, q: str='', status: str='all', review: str='all',
                            days: int=180, role: str='all', sort: str='newest',
                            finding_status: str='open', category: str='all', limit: int=25, offset: int=0,
                            actor=Depends(require_hr)):
    """Daily successful sign-ins and a cross-account investigation queue."""
    response.headers['Cache-Control']='private, no-store'
    if not 1 <= limit <= 100 or not 0 <= offset <= 1000000:
        raise HTTPException(422, 'Invalid pagination')
    if finding_status not in ('all','open','resolved','dismissed'):
        raise HTTPException(422, 'Invalid finding status')
    if category not in ('all','employee_reported','unexpected_time','manual_review'):
        raise HTTPException(422, 'Invalid finding category')
    matched, params, _ = _account_activity_query(q,status,review,days,role,sort)
    cutoff = _review_window(days)
    joined = ' FROM account_login_events ev JOIN (' + matched + ') AS matched ON matched.id=ev.employee_id'
    window = ' WHERE ev.created_at>=?'
    query = '''SELECT ev.id AS event_id,ev.employee_id,ev.created_at AS sign_in_at,
       matched.code AS employee_code,matched.name AS employee_name,matched.account_deleted_at,
       n.finding_code,n.review_status,n.created_at AS opened_at,n.reviewed_at,r.name AS opened_by'''+joined+'''
       JOIN account_login_investigation_notes n ON n.login_event_id=ev.id
       LEFT JOIN employees r ON r.id=n.reviewer_id'''+window
    queue_params = [*params,cutoff]
    if finding_status!='all':
        query+=' AND n.review_status=?';queue_params.append(finding_status)
    if category!='all':
        query+=' AND n.finding_code=?';queue_params.append(category)
    with db() as conn:
        daily = conn.execute('SELECT substr(ev.created_at,1,10) AS day,COUNT(*) AS signins,COUNT(DISTINCT ev.employee_id) AS accounts'+joined+window+' GROUP BY substr(ev.created_at,1,10) ORDER BY day DESC',(*params,cutoff)).fetchall()
        total=conn.execute('SELECT COUNT(*) FROM ('+query+') AS findings',queue_params).fetchone()[0]
        findings=conn.execute(query+' ORDER BY n.created_at ASC,n.id ASC LIMIT ? OFFSET ?',(*queue_params,limit,offset)).fetchall()
    return {'daily':[{'day':r['day'],'signins':int(r['signins']),'accounts':int(r['accounts'])} for r in daily],
            'items':[dict(r) for r in findings],'total':int(total),'limit':limit,'offset':offset,
            'window_days':days,'cutoff_utc':cutoff}
