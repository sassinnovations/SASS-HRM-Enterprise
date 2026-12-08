"""Synthetic concurrency and rollback probe; never target an existing deployment."""
import os, re, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from datetime import date
from fastapi.testclient import TestClient

engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql':
    if not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test':
        raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-concurrency-probe-not-for-deployment-0123456789',AI_COPILOT_GENERATION='0',AI_API_KEY='')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'probe.sqlite')
    import main
    with TestClient(main.app) as client:
        with main.db() as c:
            emp=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',('RACE12','Synthetic race','race12@example.test','employee','QA','QA','QA','2026-01-01',main.hash_password('SyntheticRace123!'))).lastrowid
            plan=c.execute('INSERT INTO benefit_plans(name,category,description,active) VALUES(?,?,?,1)',('Race12 benefit','Test','Synthetic only')).lastrowid
        r=client.post('/api/auth/login',json={'email':'race12@example.test','password':'SyntheticRace123!'})
        assert r.status_code==200,r.status_code
        headers={'Authorization':'Bearer '+r.json()['token']}
        def race(path,bodies):
            barrier=Barrier(len(bodies),timeout=15)
            def call(body):
                barrier.wait()
                return client.post(path,json=body,headers=headers).status_code
            with ThreadPoolExecutor(max_workers=len(bodies)) as pool:
                return sorted(pool.map(call,bodies))
        today=date.today().isoformat()
        codes=race('/api/timesheets',[{'work_day':today,'project':'Race A','hours':10},{'work_day':today,'project':'Race B','hours':10}])
        assert codes==[201,422],codes
        codes=race('/api/benefits/enrollments',[{'plan_id':plan},{'plan_id':plan}])
        assert codes==[201,409],codes
        with main.db() as c:
            assert int(c.execute('SELECT COUNT(*) FROM timesheet_entries WHERE employee_id=?',(emp,)).fetchone()[0])==1
            assert float(c.execute('SELECT SUM(hours) FROM timesheet_entries WHERE employee_id=?',(emp,)).fetchone()[0])==10
            assert int(c.execute('SELECT COUNT(*) FROM benefit_enrollments WHERE employee_id=? AND plan_id=?',(emp,plan)).fetchone()[0])==1
        try:
            with main.db() as c:
                c.execute('UPDATE employees SET designation=? WHERE id=?',('Rollback sentinel',emp))
                raise RuntimeError('synthetic forced rollback')
        except RuntimeError as e:
            assert str(e)=='synthetic forced rollback'
        with main.db() as c:
            assert c.execute('SELECT designation FROM employees WHERE id=?',(emp,)).fetchone()[0]=='QA'
        print(f'PASS ({engine}): concurrent daily limit, duplicate enrollment prevention, commit visibility, rollback')
