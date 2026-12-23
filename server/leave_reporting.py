"""Role-scoped leave balance and request reports backed by the existing database."""
from fastapi import Depends, HTTPException, Query, Response
from main import app, audit, db, require_manager, rows
from leave_rules import leave_today
from exports_v24 import csv_response

REPORT_LIMIT = 10000


def _scope(actor, q):
    clauses = ['e.account_deleted_at IS NULL']
    params = []
    if actor['role'] == 'manager':
        clauses.append('(e.id=? OR e.manager_id=?)')
        params.extend([actor['id'], actor['id']])
    q = q.strip().lower()
    if q:
        term = '%' + q.replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'
        clauses.append("(lower(e.name) LIKE ? ESCAPE '!' OR lower(e.code) LIKE ? ESCAPE '!' OR lower(e.department) LIKE ? ESCAPE '!')")
        params.extend([term] * 3)
    return clauses, params


def _balance_query(actor, year, q, category):
    where, params = _scope(actor, q)
    if category:
        where.append('t.leave_type=?')
        params.append(category)
    # Current policy, just like the personal balance service. Pending is advisory.
    sql = '''SELECT e.id AS employee_id,e.code AS employee_code,e.name AS employee_name,
        e.department,t.leave_type,t.active AS category_active,t.days AS allowance,
        COALESCE(SUM(CASE WHEN l.status='Approved' THEN l.days ELSE 0 END),0) AS approved_days,
        COALESCE(SUM(CASE WHEN l.status='Pending' THEN l.days ELSE 0 END),0) AS pending_days
        FROM employees e CROSS JOIN leave_entitlements t
        LEFT JOIN leave_requests l ON l.employee_id=e.id AND l.leave_type=t.leave_type
        AND substr(l.start_date,1,4)=? AND l.status IN ('Approved','Pending')
        WHERE ''' + ' AND '.join(where) + ''' GROUP BY e.id,e.code,e.name,e.department,t.leave_type,t.active,t.days
        HAVING t.active=1 OR COALESCE(SUM(l.days),0)>0'''
    return sql, (str(year), *params)


def _decorate(row):
    item = dict(row)
    for name in ('allowance','approved_days','pending_days'):
        item[name] = int(item[name])
    item['remaining_days'] = max(0, item['allowance'] - item['approved_days'])
    item['projected_days'] = item['allowance'] - item['approved_days'] - item['pending_days']
    return item


@app.get('/api/leave/reports/balances')
def report_balances(response: Response, year: int | None = Query(None, ge=1900, le=9999),
                    q: str = Query('', max_length=100), category: str = Query('', max_length=191),
                    limit: int = Query(25, ge=1, le=100), offset: int = Query(0, ge=0, le=1000000),
                    actor=Depends(require_manager)):
    response.headers['Cache-Control'] = 'private, no-store'
    with db() as conn:
        year = year if year is not None else leave_today(conn).year
        sql, params = _balance_query(actor, year, q, category)
        total = conn.execute('SELECT COUNT(*) FROM (' + sql + ') AS matched', params).fetchone()[0]
        data = conn.execute(sql + ' ORDER BY e.name,e.id,t.leave_type LIMIT ? OFFSET ?', (*params, limit, offset)).fetchall()
    return {'year':year,'items':[_decorate(r) for r in data],'total':int(total),'limit':limit,'offset':offset}


@app.get('/api/leave/reports/balances/export.csv')
def export_balances(year: int | None = Query(None, ge=1900, le=9999), q: str = Query('', max_length=100),
                    category: str = Query('', max_length=191), actor=Depends(require_manager)):
    with db() as conn:
        year = year if year is not None else leave_today(conn).year
        sql, params = _balance_query(actor, year, q, category)
        data = conn.execute(sql + ' ORDER BY e.name,e.id,t.leave_type LIMIT ?', (*params, REPORT_LIMIT+1)).fetchall()
        if len(data) > REPORT_LIMIT:
            raise HTTPException(422, 'Report exceeds 10,000 rows. Narrow the search or category.')
        audit(conn, actor['id'], 'leave.balances_exported', 'leave:balances', f'year={year}; rows={len(data)}')
    return csv_response(['employee_code','employee_name','department','leave_type','category_active','allowance','approved_days','pending_days','remaining_days','projected_days'], [_decorate(r) for r in data], f'sass-leave-balances-{year}.csv')


@app.get('/api/leave/reports/requests/export.csv')
def export_requests(year: int | None = Query(None, ge=1900, le=9999), q: str = Query('', max_length=100),
                    category: str = Query('', max_length=191), status: str = 'all', actor=Depends(require_manager)):
    if status not in ('all','Pending','Approved','Rejected','Cancelled'):
        raise HTTPException(422, 'Invalid leave status')
    with db() as conn:
        year = year if year is not None else leave_today(conn).year
        where, params = _scope(actor, q)
        where.append('substr(l.start_date,1,4)=?'); params.append(str(year))
        if category:
            where.append('l.leave_type=?'); params.append(category)
        if status != 'all':
            where.append('l.status=?'); params.append(status)
        data = rows(conn.execute('''SELECT e.code AS employee_code,e.name AS employee_name,e.department,
            l.id AS request_id,l.leave_type,l.start_date,l.end_date,l.days,l.status
            FROM leave_requests l JOIN employees e ON e.id=l.employee_id WHERE ''' + ' AND '.join(where)
            + ' ORDER BY l.start_date DESC,l.id DESC LIMIT ?', (*params, REPORT_LIMIT+1)))
        if len(data) > REPORT_LIMIT:
            raise HTTPException(422, 'Report exceeds 10,000 rows. Narrow the filters.')
        audit(conn, actor['id'], 'leave.requests_exported', 'leave:requests', f'year={year}; rows={len(data)}')
    # Exclude confidential leave reasons from administrative bulk exports.
    return csv_response(['employee_code','employee_name','department','request_id','leave_type','start_date','end_date','days','status'], data, f'sass-leave-requests-{year}.csv')
