"""Isolated SQLite or disposable MySQL; never use existing HR data."""
import os,re,tempfile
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-report-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,report_quality_workflows as w
    with TestClient(main.app,raise_server_exceptions=False) as client:
        with main.db() as c:
            for code,role,department in [('RP1','admin','QA'),('RP2','admin','QA'),('RP3','employee','')]:
                c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA',department,'Office','2026-01-01',main.hash_password('SyntheticPersonnel123!')))
            c.execute('INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES(?,?,?,?,?)',('Test Candidate','QA','Applied','Test','2026-01-01'))
            c.execute('UPDATE employees SET work_email=NULL WHERE code=?',('RP3',))
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        h=login('RP1');other=login('RP2');e=login('RP3');base='/api/report-quality'
        def req(method,path,body=None,headers=h,status=200):
            r=client.request(method,base+path,headers=headers,json=body);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json() if status!=500 else None
        original=w.audit
        def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
        req('POST','/checks',{'rule_code':'missing_work_details'},headers=e,status=403)
        req('POST','/checks',{'rule_code':'unknown'},status=422)
        result=req('POST','/checks',{'rule_code':'missing_work_details'},status=201);assert result['checked_count']>=3 and result['failed_count']>=1,result
        result=req('POST','/checks',{'rule_code':'missing_work_email'},status=201);assert result['failed_count']>=1,result
        try:
            w.audit=fail;req('POST','/checks',{'rule_code':'missing_work_email'},status=500)
        finally:w.audit=original
        assert len(req('GET','/checks'))==2
        print('PASS: data quality checks, access restrictions, validation and audit rollback')
