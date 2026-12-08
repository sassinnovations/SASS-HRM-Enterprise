"""Idempotent scheduled draft creation. Requires existing configured production MySQL.
Use a daily/weekly Windows Task Scheduler job; no automatic publishing or payment.
"""
import argparse, sys, re
from datetime import datetime
from zoneinfo import ZoneInfo

def main():
    p=argparse.ArgumentParser();p.add_argument('--admin-code',required=True);p.add_argument('--month');p.add_argument('--manual-only',action='store_true',help='Create placeholders requiring exact manual amounts; no tax estimate');p.add_argument('--run',action='store_true',help='Actually create draft; otherwise show readiness');args=p.parse_args()
    from main import db,DB_ENGINE
    from payroll_plus import payroll_preflight,create_run,PayRunIn
    if DB_ENGINE!='mysql':raise SystemExit('Scheduled generation requires MySQL; use API tests for isolated SQLite.')
    month=args.month or datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m')
    with db() as c:
        r=c.execute("SELECT id,role,account_active,account_deleted_at FROM employees WHERE code=?",(args.admin_code,)).fetchone()
        if not r or r['role']!='admin' or not r['account_active'] or r['account_deleted_at']:raise SystemExit('Active HR administrator code required')
        actor=dict(r)
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',month) or int(month[:4])<1900:raise SystemExit('Invalid payroll month')
    if args.manual_only:
        with db() as c:
            existing=c.execute('SELECT id FROM pay_runs_v2 WHERE month=?',(month,)).fetchone()
            missing=c.execute('SELECT COUNT(*) n FROM employees e LEFT JOIN salary_packages p ON p.employee_id=e.id WHERE e.account_active=1 AND p.employee_id IS NULL').fetchone()['n']
            count=c.execute('SELECT COUNT(*) n FROM salary_packages p JOIN employees e ON e.id=p.employee_id WHERE e.account_active=1').fetchone()['n']
        readiness={'existing_run':existing,'missing_salary_package_count':missing,'calculated_employee_count':count,'can_create_draft':bool(count) and not missing}
    else:
        readiness=payroll_preflight(month,actor)
    if readiness['existing_run']:
        print(f'{month}: payroll already exists; no changes made.');return 0
    if readiness['missing_salary_package_count'] or not readiness['can_create_draft']:
        print(f'{month}: blocked; {readiness["missing_salary_package_count"]} active employees lack salary packages or other readiness checks failed.');return 2
    if not args.run:
        print(f'{month}: ready for {readiness["calculated_employee_count"]} employee records. Use --run to create draft.');return 0
    result=create_run(PayRunIn(month=month,require_all=True,manual_only=args.manual_only),actor)
    print(f'{month}: draft created for {result["employee_count"]} employees. Finance review and publication required.');return 0
if __name__=='__main__':sys.exit(main())
