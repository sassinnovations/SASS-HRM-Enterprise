"""Shared validation and write locking for the existing leave workflow."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from types import MappingProxyType

from fastapi import HTTPException

# Same fixed column definitions are used by fresh schema and both upgrade paths.
CATEGORY_COLUMNS = MappingProxyType({
    'active': 'INTEGER NOT NULL DEFAULT 1',
    'description': "VARCHAR(500) NOT NULL DEFAULT ''",
    'max_days': 'INTEGER NOT NULL DEFAULT 30',
    'notice_days': 'INTEGER NOT NULL DEFAULT 0',
})


def write_lock(conn, engine):
    if engine == 'sqlite':
        conn.execute('BEGIN IMMEDIATE')


def lock_clause(engine):
    return ' FOR UPDATE' if engine == 'mysql' else ''


def category_by_name(conn, name, lock=''):
    return conn.execute('''SELECT leave_type,days,active,max_days,notice_days,description
        FROM leave_entitlements WHERE leave_type=?''' + lock, (name.strip(),)).fetchone()


def request_for_write(conn, engine, leave_id):
    write_lock(conn, engine)
    lock = lock_clause(engine)
    row = conn.execute('SELECT * FROM leave_requests WHERE id=?' + lock, (leave_id,)).fetchone()
    if not row:
        raise HTTPException(404, 'Leave request not found')
    owner = conn.execute('SELECT manager_id FROM employees WHERE id=?' + lock, (row['employee_id'],)).fetchone()
    return row, owner


def leave_timezone(conn):
    """The saved organization time zone defines calendar dates for leave."""
    setting = conn.execute('SELECT timezone FROM organization_profile WHERE id=1').fetchone()
    try:
        return ZoneInfo(setting['timezone'] if setting and setting['timezone'] else 'UTC')
    except (ValueError, ZoneInfoNotFoundError):
        return ZoneInfo('UTC')


def leave_today(conn):
    return datetime.now(leave_timezone(conn)).date()


def approved_leave_days(conn, employee_id, year, category):
    return int(conn.execute(
        """SELECT COALESCE(SUM(days),0) FROM leave_requests
           WHERE employee_id=? AND status='Approved' AND substr(start_date,1,4)=?
             AND leave_type=?""", (employee_id, str(year), category)).fetchone()[0])


def leave_balances_for(conn, employee_id, year):
    entries = conn.execute(
        """SELECT e.leave_type, e.days, COALESCE(SUM(l.days),0) AS used
             FROM leave_entitlements e LEFT JOIN leave_requests l
               ON l.leave_type=e.leave_type AND l.employee_id=? AND l.status='Approved'
                  AND substr(l.start_date,1,4)=?
             GROUP BY e.leave_type,e.days ORDER BY e.leave_type""",
        (employee_id, str(year))).fetchall()
    return [{'type': r['leave_type'], 'entitled': r['days'], 'used': int(r['used']),
             'remaining': max(0, r['days'] - int(r['used']))} for r in entries]


def personal_leave_summary(conn, employee_id):
    year = leave_today(conn).year
    balances = leave_balances_for(conn, employee_id, year)
    pending = conn.execute(
        """SELECT COUNT(*) FROM leave_requests WHERE employee_id=? AND status='Pending'
           AND substr(start_date,1,4)=?""", (employee_id, str(year))).fetchone()[0]
    summary = '; '.join(f"{r['type']}: {r['remaining']} remaining of {r['entitled']} days ({r['used']} approved)"
                        for r in balances) or 'no configured leave categories'
    return (f'Your {year} leave balances under the current policy (estimated remaining): {summary}. '
            f'Pending requests in {year}: {pending}. Accrual and carryover are not included.')


def validate_leave(conn, body, *, lock='', prior=None):
    days = (body.end_date-body.start_date).days+1
    if not 1 <= days <= 365:
        raise HTTPException(422, 'Choose 1–365 inclusive days with end date not before start date')
    if body.start_date.year != body.end_date.year:
        raise HTTPException(422, 'Submit separate leave requests for each calendar year')
    category = category_by_name(conn, body.leave_type, lock)
    if not category:
        raise HTTPException(422, 'This leave category has not been configured by HR')
    unchanged_schedule = bool(prior is not None and prior['leave_type'] == category['leave_type']
        and str(prior['start_date']) == body.start_date.isoformat()
        and str(prior['end_date']) == body.end_date.isoformat())
    if not unchanged_schedule:
        today = leave_today(conn)
        if body.start_date < today:
            raise HTTPException(422, 'Leave start date cannot be in the past')
        if not category['active']:
            raise HTTPException(422, 'Select an active leave category')
        if days > category['max_days']:
            raise HTTPException(422, f"This category allows up to {category['max_days']} days per request")
        if (body.start_date-today).days < category['notice_days']:
            raise HTTPException(422, f"This category requires {category['notice_days']} days’ notice")
    return days, category['leave_type']


def check_overlap(conn, employee_id, body, exclude_id=0):
    if conn.execute('''SELECT id FROM leave_requests WHERE employee_id=? AND id<>?
        AND status IN ('Pending','Approved') AND start_date<=? AND end_date>=? LIMIT 1''',
        (employee_id, exclude_id, body.end_date.isoformat(), body.start_date.isoformat())).fetchone():
        raise HTTPException(409, 'Overlapping leave request exists')


def clear_leave_review(conn, leave_id, keep_id=None):
    """Remove only this request's old inbox items, including any archive links."""
    query = 'SELECT id FROM notifications WHERE leave_request_id=?'
    params = [leave_id]
    if keep_id is not None:
        query += ' AND id<>?'
        params.append(keep_id)
    conn.execute('DELETE FROM archived_notifications WHERE notification_id IN (' + query + ')', params)
    conn.execute(query.replace('SELECT id FROM', 'DELETE FROM'), params)


def sync_leave_review(conn, leave_id, engine, renew=False):
    """Link one pending alert to the current direct manager in the leave transaction."""
    row = conn.execute("""SELECT l.start_date,l.end_date,l.leave_type,l.days,e.name,e.code,
            m.id AS recipient FROM leave_requests l JOIN employees e ON e.id=l.employee_id
            LEFT JOIN employees m ON m.id=e.manager_id AND m.id<>e.id
            AND m.account_active=1 AND m.account_deleted_at IS NULL AND m.role IN ('manager','admin')
            WHERE l.id=? AND l.status='Pending'""" + lock_clause(engine), (leave_id,)).fetchone()
    if not row:
        return
    if row['recipient'] is None:
        # Requests without an eligible manager remain in the existing HR approval queue.
        clear_leave_review(conn, leave_id)
        return
    title = f"Leave approval requested · #{leave_id}"
    message = (f"{row['name']} ({row['code']}) requested {row['leave_type']} "
               f"from {row['start_date']} to {row['end_date']} "
               f"({row['days']} {'day' if row['days']==1 else 'days'}).")
    if not renew:
        current = conn.execute('SELECT employee_id,body FROM notifications WHERE leave_request_id=?'
                               + lock_clause(engine), (leave_id,)).fetchall()
        if len(current)==1 and current[0]['employee_id']==row['recipient'] and current[0]['body']==message:
            return
    alert = conn.execute('''INSERT INTO notifications(employee_id,title,body,created_at,leave_request_id)
                            VALUES(?,?,?,?,?)''',
                         (row['recipient'], title, message, datetime.now(timezone.utc).isoformat(), leave_id))
    clear_leave_review(conn, leave_id, keep_id=alert.lastrowid)
