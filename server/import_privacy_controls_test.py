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
    import main,import_privacy_controls as w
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
        base='/api/import-privacy-controls'
        for path in ('/holds','/exports'):
            req('GET',path,headers={},status=401);req('GET',path,headers=e,status=403)
        with main.db() as c:
            eid=c.execute('SELECT id FROM employees WHERE code=?',('RP3',)).fetchone()['id']
        hold={'resource_type':'employee_records','resource_id':eid,'reason':'Synthetic hold review'}
        req('POST','/holds',{**hold,'resource_id':99999999},status=404)
        rid=req('POST','/holds',hold,status=201)['id'];req('POST','/holds',hold,status=409)
        path='/holds/'+str(rid);decision={'status':'Approved','note':'Independent synthetic review'}
        req('PATCH',path,{**decision,'expected':hold},status=403)
        original=w.audit
        def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
        try:
            w.audit=fail;req('PATCH',path,{**decision,'expected':hold},headers=other,status=500)
        finally:w.audit=original
        assert req('GET','/holds')[0]['status']=='Pending'
        req('PATCH',path,{**decision,'expected':hold},headers=other);req('PATCH',path,{**decision,'expected':hold},headers=other,status=409)
        assert req('GET','/holds')[0]['status']=='Approved'
        exp={'employee_id':eid,'export_scope':'profile','purpose':'Synthetic export review'}
        req('POST','/exports',{**exp,'export_scope':'all'},status=422)
        rid=req('POST','/exports',exp,status=201)['id'];req('POST','/exports',exp,status=409)
        path='/exports/'+str(rid);req('PATCH',path,{**decision,'expected':exp},status=403)
        req('PATCH',path,{**decision,'expected':exp},headers=other);assert req('GET','/exports')[0]['status']=='Approved'
        with main.db() as c:
            r=c.execute('SELECT secure_export_reference,expires_at FROM employee_data_export_requests WHERE id=?',(rid,)).fetchone();assert r['secure_export_reference'] is None and r['expires_at'] is None
        print('PASS: privacy holds and export reviews, authorization, independent approval and rollback')
