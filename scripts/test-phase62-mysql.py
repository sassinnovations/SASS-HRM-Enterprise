"""Integration test with synthetic records in a new disposable MySQL database.
Requires --old-schema pointing at Phase 61 server/mysql_schema.sql.
MYSQL_* supplies a test server with CREATE/DROP DATABASE permission.
Never uses configured application database name for writes.
"""
import argparse, json, os, re, sys, uuid
from pathlib import Path
from runpy import run_path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'server'))
from mysql_backend import split_ddl
from schema_audit import get_required_schema
import pymysql
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--old-schema',required=True,type=Path);args=p.parse_args()
db='hrm_phase62_qa_'+uuid.uuid4().hex[:12]
conn=pymysql.connect(host=os.environ.get('MYSQL_HOST','127.0.0.1'),port=int(os.environ.get('MYSQL_PORT','3307')),user=os.environ.get('MYSQL_USER','root'),password=os.environ.get('MYSQL_PASSWORD',''),cursorclass=pymysql.cursors.DictCursor,autocommit=False)
cleanup=run_path(str(ROOT/'scripts/cleanup-retired-features.py'))
retired=cleanup['TABLES']
def snapshot(c):
    c.execute('SHOW TABLES')
    names={next(iter(row.values())) for row in c.fetchall()}
    result={}
    for t in names-retired:
        c.execute(f'SELECT * FROM `{t}`')
        rows=c.fetchall()
        if t=='employee_service_view_settings':rows=[r for r in rows if r['module']!='page_display']
        if t=='leave_coverage_personal_preferences':
            for row in rows:row.pop('default_department',None)
        result[t]=sorted(json.dumps(r,sort_keys=True,default=str) for r in rows)
    return result
try:
    with conn.cursor() as c:
        c.execute(f'CREATE DATABASE `{db}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
        c.execute(f'USE `{db}`')
        for sql in split_ddl(args.old_schema.read_text()):c.execute(sql)
        print('Installed Phase 61 schema in independent test database',flush=True)
        c.execute("INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash) VALUES('QA1','QA employee','qa@test.invalid','admin','HR','HR','QA','2026-01-01','qa')")
        c.execute("INSERT INTO attendance(employee_id,day,status) VALUES(1,'2026-01-01','Present')")
        c.execute("INSERT INTO payslips(employee_id,month,gross,deductions) VALUES(1,'2026-01',10000,100)")
        c.execute("INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES('QA candidate','Developer','Applied','Manual','2026-01-01')")
        c.execute("INSERT INTO jobs(title,department,location,employment_type,created_at) VALUES('QA job','HR','QA','Full-time','2026-01-01')")
        c.execute("INSERT INTO courses(title,category,duration_hours) VALUES('QA course','QA',1)")
        c.execute("INSERT INTO enrollments(employee_id,course_id,enrolled_at) VALUES(1,1,'2026-01-01')")
        c.execute("INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,created_at) VALUES(1,'2026-01-01','2026-01-01','Casual','QA',1,'2026-01-01')")
        c.execute("INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(1,'page_display','{\"calendar\":\"compact\"}'),(1,'qa_other','{}')")
        c.execute("INSERT INTO leave_coverage_personal_preferences(employee_id,default_department,show_holidays,plan_status,my_assignments_only) VALUES(1,'HR',0,'Planned',1)")
        c.execute("INSERT INTO training_course_learning_units(course_id,unit_no,unit_title,required_flag) VALUES(1,1,'QA removed unit',1)")
        c.execute("INSERT INTO training_enrollment_unit_progress(enrollment_id,unit_id,progress_percent) VALUES(1,1,50)")
        conn.commit()
        before=snapshot(c)
    cleanup['run'](conn,db,False)
    with conn.cursor() as c:assert snapshot(c)==before
    cleanup['run'](conn,db,True)
    with conn.cursor() as c:
        assert snapshot(c)==before,'A retained table or record differs'
        c.execute("SELECT COUNT(*) AS n FROM employee_service_view_settings WHERE module='page_display'")
        assert c.fetchone()['n']==0
        assert set(before)==set(get_required_schema())
    cleanup['run'](conn,db,True) # idempotent
    # Install the current schema again; verify no removed objects reappear.
    with conn.cursor() as c:
        for sql in split_ddl((ROOT/'server/mysql_schema.sql').read_text()):
            try:c.execute(sql)
            except pymysql.MySQLError as error:
                if error.args[0]!=1061 or not re.match(r'^CREATE (?:UNIQUE )?INDEX ',sql,re.I):raise
        assert snapshot(c)==before
        c.execute('SHOW TABLES');actual={next(iter(r.values())) for r in c.fetchall()}
        assert actual==set(get_required_schema()) and not actual&retired
    print('PASS: all retained table contents unchanged; cleanup idempotent; current schema did not recreate retired tables',flush=True)
    # Separate empty fresh installation verifies schema can be created from scratch.
    fresh=db+'_fresh'
    with conn.cursor() as c:
        c.execute(f'CREATE DATABASE `{fresh}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
        try:
            c.execute(f'USE `{fresh}`')
            for sql in split_ddl((ROOT/'server/mysql_schema.sql').read_text()):c.execute(sql)
            c.execute('SHOW TABLES');actual={next(iter(r.values())) for r in c.fetchall()}
            assert actual==set(get_required_schema())
            print(f'PASS: fresh MySQL install created {len(actual)} tables',flush=True)
        finally:c.execute(f'DROP DATABASE `{fresh}`')
finally:
    with conn.cursor() as c:c.execute(f'DROP DATABASE IF EXISTS `{db}`')
    conn.close()
