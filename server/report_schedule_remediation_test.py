"""Isolated SQLite or disposable MySQL; never use existing HR data."""
import os,re,tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from fastapi.testclient import TestClient
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql':
    assert re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) and os.getenv('MYSQL_HOST')=='127.0.0.1' and os.getenv('MYSQL_USER')=='sass_test'
    from mysql_backend import raw_mysql_connection
    raw=raw_mysql_connection()
    try:
        with raw.cursor() as cur:
            cur.execute('SELECT COUNT(*) AS n FROM information_schema.tables WHERE table_schema=DATABASE()')
            assert cur.fetchone()['n']==0,'Refusing nonempty database'
    finally:raw.close()
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-schedule-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,report_schedule_remediation as w
    with TestClient(main.app,raise_server_exceptions=False) as client:
        with main.db() as c:
            for code,role,department in [('RP1','admin','QA'),('RP2','admin','QA'),('RP3','employee','')]:
                c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA',department,'Office','2026-01-01',main.hash_password('SyntheticPersonnel123!')))
            c.execute('INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES(?,?,?,?,?)',('Test Candidate','QA','Applied','Test','2026-01-01'))
            c.execute('UPDATE employees SET work_email=NULL WHERE code=?',('RP3',))
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        h=login('RP1');other=login('RP2');e=login('RP3');base='/api'
        def req(method,path,body=None,headers=h,status=200):
            r=client.request(method,base+path,headers=headers,json=body);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json() if status!=500 else None
        original=w.audit
        def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
        with main.db() as c:
            run=c.execute('INSERT INTO database_verification_runs(run_status,requested_by,checked_at) VALUES(?,(SELECT id FROM employees WHERE code=?),?)',('NeedsReview','RP1','2026-12-10 00:00:00')).lastrowid
            finding=c.execute('INSERT INTO database_verification_findings(run_id,finding_type,object_name,checked_at) VALUES(?,?,?,?)',(run,'missing_columns','synthetic.column','2026-12-10 00:00:00')).lastrowid
        fix='/database-remediation';req('GET',fix+'/findings',headers=e,status=403)
        assert req('GET',fix+'/findings?run_id='+str(run))[0]['id']==finding
        action={'finding_id':finding,'action_title':'Inspect synthetic schema finding','due_date':(datetime.now(timezone.utc)+timedelta(days=2)).date().isoformat()}
        req('POST',fix+'/actions',{**action,'finding_id':999999},status=404)
        aid=req('POST',fix+'/actions',action,status=201)['id'];req('POST',fix+'/actions',action,headers=other,status=409)
        ap=fix+'/actions/'+str(aid);decision={'resolution_status':'resolved','note':'Synthetic manual verification note'}
        req('PATCH',ap,decision,headers=other,status=403);req('PATCH',ap,{**decision,'note':''},status=422)
        try:
            w.audit=fail;req('PATCH',ap,decision,status=500)
        finally:w.audit=original
        assert req('GET',fix+'/actions')[0]['resolution_status']=='open'
        req('PATCH',ap,decision);req('PATCH',ap,decision,status=409);assert req('GET',fix+'/actions')[0]['resolution_status']=='resolved'
        assert req('GET',fix+'/findings?run_id='+str(run))[0]['object_name']=='synthetic.column'
        print('PASS: database remediation ownership, access control, resolution and audit rollback')
