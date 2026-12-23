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
    import main,attendance_device_operations as w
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
        base='/api/attendance-device-operations'
        for path in ('/devices','/maintenance','/drift'):
            req('GET',path,headers={},status=401);req('GET',path,headers=e,status=403)
        payload={'device_code':'QA-DEV','device_type':'card','display_name':'QA device','location':'Office','vendor':'QA'}
        did=req('POST','/devices',payload,status=201)['id'];req('POST','/devices',{**payload,'device_code':'qa-dev'},status=409)
        req('POST','/devices',{**payload,'key_reference':'secret'},status=422)
        assert req('GET','/devices?q=QA')[0]['status']=='Inactive';assert req('GET','/devices?q=%25')==[]
        edit={**payload,'display_name':'QA revised','status':'Active','expected':payload,'expected_status':'Inactive'}
        req('PATCH','/devices/'+str(did),edit);req('PATCH','/devices/'+str(did),edit,status=409)
        assert req('GET','/devices')[0]['display_name']=='QA revised';assert 'key_reference' not in req('GET','/devices')[0]
        case={'device_id':did,'fault_code':'POWER','severity':'High'}
        req('POST','/maintenance',{**case,'device_id':999999},status=404)
        mid=req('POST','/maintenance',case,status=201)['id'];req('POST','/maintenance',case,status=409)
        path='/maintenance/'+str(mid);action={'action':'assign','note':'QA assignment'}
        req('PATCH',path,action,headers=other);req('PATCH',path,action,status=409)
        resolve={'action':'resolve','note':'QA resolution'}
        req('PATCH',path,resolve,status=403)
        original=w.audit
        def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
        try:
            w.audit=fail;req('PATCH',path,resolve,headers=other,status=500)
        finally:w.audit=original
        assert req('GET','/maintenance')[0]['case_status']=='Assigned'
        req('PATCH',path,resolve,headers=other);req('PATCH',path,resolve,headers=other,status=409)
        payload={'device_id':did,'observed_at':'2026-01-01T05:30:00+05:30','drift_seconds':-90,'threshold_seconds':60}
        req('POST','/drift',{**payload,'observed_at':'2026-01-01T00:00:00'},status=422)
        req('POST','/drift',{**payload,'threshold_seconds':-1},status=422)
        did2=req('POST','/drift',payload,status=201)['id'];req('POST','/drift',{**payload,'observed_at':'2026-01-01T00:00:00Z'},status=409)
        assert req('GET','/drift')[0]['outside_threshold'] is True
        req('PATCH','/drift/'+str(did2),{'status':'Reviewed','note':'QA note'},status=422)
        req('PATCH','/drift/'+str(did2),{'status':'Investigated','note':'QA note'},headers=other)
        assert req('GET','/drift')[0]['investigation_status']=='Investigated'
        cancelled=req('POST','/maintenance',case,status=201)['id']
        req('PATCH','/maintenance/'+str(cancelled),{'action':'cancel','note':'QA cancellation'},headers=other,status=403)
        req('PATCH','/maintenance/'+str(cancelled),{'action':'cancel','note':'QA cancellation'})
        in_range=req('POST','/drift',{**payload,'observed_at':'2026-01-02T00:00:00Z','drift_seconds':60},status=201)['id']
        assert req('GET','/drift')[0]['outside_threshold'] is False
        req('PATCH','/drift/'+str(in_range),{'status':'Reviewed','note':'QA threshold review'})
        print('PASS: Phase 39 administrative inventory, stale edits, maintenance assignment, authorization, audit rollback and UTC drift review')
