"""Phase 66 cumulative targeted cleanup of the database configured for SASS HRM.

Read-only unless --apply is passed with an explicit database name and backup.
Stop all app processes before applying. MySQL DDL commits individually.
"""
from pathlib import Path
import argparse
import json
import os
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'server'))
from mysql_backend import raw_mysql_connection
from dotenv import load_dotenv

TABLES = frozenset(json.loads((ROOT/'database/PHASE62_RETIRED_TABLES.json').read_text()) + json.loads((ROOT/'database/PHASE65_RETIRED_TABLES.json').read_text()) + json.loads((ROOT/'database/PHASE66_RETIRED_TABLES.json').read_text()))
PREFS = 'leave_coverage_personal_preferences'
VIEW = 'employee_service_view_settings'
CORE = ('employees', 'attendance', 'leave_requests', 'payslips', 'candidates', 'jobs',
        'courses', 'enrollments', 'goals', 'performance_review_cycles', 'performance_appraisals',
        'hrm_work_catalog', 'employee_voice_cases')

def inspect(cur, expected):
    cur.execute('SELECT DATABASE() AS db')
    db = cur.fetchone()['db']
    if db != expected:
        raise ValueError('Connected database differs from --expected-database')
    cur.execute('SELECT TABLE_NAME AS name FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s AND TABLE_TYPE=%s', (db,'BASE TABLE'))
    names={r['name'] for r in cur.fetchall()}
    if not set(CORE)<=names:
        raise ValueError('Required core HRM tables missing. Verify this is the intended existing SASS HRM database.')
    cur.execute('''SELECT TABLE_SCHEMA AS child_schema,TABLE_NAME AS child,REFERENCED_TABLE_NAME AS parent
                   FROM information_schema.KEY_COLUMN_USAGE WHERE REFERENCED_TABLE_SCHEMA=%s AND REFERENCED_TABLE_NAME IS NOT NULL''',(db,))
    edges=[(r['child_schema'],r['child'],r['parent']) for r in cur.fetchall() if r['parent'] in TABLES]
    blocked=[(sc,c,p) for sc,c,p in edges if sc!=db or c not in TABLES]
    if blocked: raise ValueError(f'Unexpected retained foreign keys reference retired tables: {blocked}')
    pending=names&TABLES
    order=[]
    while pending:
        leaves=sorted(t for t in pending if not any(c in pending and c!=t and p==t for _,c,p in edges))
        if not leaves:raise ValueError('Unexpected circular references in retired tables')
        order.extend(leaves);pending.difference_update(leaves)
    cur.execute('SELECT 1 AS present FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s AND COLUMN_NAME=%s',(db,PREFS,'default_department'))
    department=bool(cur.fetchone())
    views=VIEW in names
    return order, department, views

def run(connection, expected, apply=False):
    with connection.cursor() as c:
        order,department,views=inspect(c,expected)
        print(f'Database {expected}: {len(order)} retired tables present')
        for t in order:print('  DROP TABLE',t)
        if department:print('  Remove saved planner department column (other preferences retained)')
        if views:
            c.execute(f"SELECT COUNT(*) AS n FROM `{VIEW}` WHERE module=%s",('page_display',))
            print('  Personal page display settings rows:',c.fetchone()['n'])
        if not apply:
            connection.rollback();return
        c.execute("SELECT TABLE_NAME AS name FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s AND TABLE_TYPE=%s",(expected,'BASE TABLE'))
        retained=sorted(r['name'] for r in c.fetchall() if r['name'] not in TABLES)
        # Refuse unanticipated identifiers instead of interpolating them into SQL.
        import re
        if any(not re.fullmatch(r'[A-Za-z0-9_]+',t) for t in retained):
            raise ValueError('Unexpected table identifier; inspect the database first')
        counts={}
        for table in retained:
            c.execute(f'SELECT COUNT(*) AS n FROM `{table}`')
            counts[table]=c.fetchone()['n']
            if table==VIEW and views:
                c.execute(f"SELECT COUNT(*) AS n FROM `{VIEW}` WHERE module=%s",('page_display',))
                counts[table]-=c.fetchone()['n']
        # FK checks stay enabled. Drop only dedicated tables, children before parents.
        for t in order:c.execute(f'DROP TABLE `{t}`')
        if department:c.execute(f'ALTER TABLE `{PREFS}` DROP COLUMN default_department')
        if views:c.execute(f'DELETE FROM `{VIEW}` WHERE module=%s',('page_display',))
        connection.commit()
        for table,n in counts.items():
            c.execute(f'SELECT COUNT(*) AS n FROM `{table}`')
            if c.fetchone()['n']!=n:raise RuntimeError(f'Core table count changed: {table}')
        remaining,col,_=inspect(c,expected)
        if remaining or col:raise RuntimeError('Cleanup incomplete')
        if views:
            c.execute(f'SELECT COUNT(*) AS n FROM `{VIEW}` WHERE module=%s',('page_display',))
            if c.fetchone()['n']:raise RuntimeError('Retired personal page display settings remain')
        print('PASS: retired feature tables absent and core HR record counts preserved')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--expected-database',required=True)
    p.add_argument('--apply',action='store_true')
    p.add_argument('--backup-file',type=Path,help='Full verified MySQL dump created with the app stopped')
    args=p.parse_args()
    if args.apply and (args.backup_file is None or not args.backup_file.is_file() or args.backup_file.stat().st_size<100):
        p.error('--apply requires an existing full database backup; verify it can be restored first')
    load_dotenv(ROOT/'.env')
    load_dotenv(ROOT/'server/.env')
    conn=raw_mysql_connection()
    try:run(conn,args.expected_database,args.apply)
    finally:conn.close()
if __name__=='__main__':main()
