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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-mapping-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,screening_template_management as w,attendance_device_operations as devices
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
        with main.db() as c:
            jid=c.execute("INSERT INTO jobs(title,department,location,employment_type,openings,status,created_at) VALUES(?,?,?,?,?,?,?)",('QA','QA','Office','Full-time',1,'Open','2026-01-01')).lastrowid
            jid2=c.execute("INSERT INTO jobs(title,department,location,employment_type,openings,status,created_at) VALUES(?,?,?,?,?,?,?)",('Other','QA','Office','Full-time',1,'Open','2026-01-01')).lastrowid
            cid=c.execute("SELECT id FROM candidates WHERE name='Test Candidate'").fetchone()['id']
        base='/api/screening-template-management';path='/'+str(jid)
        req('GET',path,headers=e,status=403);req('GET',path,headers={},status=401)
        payload={'template_name':'Python assessment','instruction_reference':'Guide v1'}
        rid=req('POST',path,payload,status=201)['id'];req('POST',path,{**payload,'template_name':'python assessment'},status=409)
        def row(rid):return next(r for r in req('GET',path) if r['id']==rid)
        def target(rid):return path+'/'+str(rid)
        def remove(rid,headers=h,status=200):return req('DELETE',target(rid)+'?confirm=DELETE&expected='+row(rid)['expected'],headers=headers,status=status)
        def action(rid,action,headers=h,status=200):return req('POST',target(rid)+'/decision',{'action':action,'expected':row(rid)['expected']},headers=headers,status=status)
        expected=row(rid)['expected'];edit={**payload,'instruction_reference':'Guide v2','expected':expected}
        req('PATCH',target(rid),edit,headers=other,status=403)
        req('PATCH','/'+str(jid2)+'/'+str(rid),edit,status=404)
        req('PATCH',target(rid),edit);req('PATCH',target(rid),edit,status=409)
        action(rid,'approve',status=403);action(rid,'approve',headers=other);remove(rid,status=409)
        draft=action(rid,'revise')['id'];assert row(draft)['version_no']==2
        action(rid,'revise',status=409);action(draft,'approve',headers=other,status=409)
        action(rid,'retire',headers=other);action(draft,'approve',headers=other);assert row(draft)['template_status']=='Approved'
        disposable=req('POST',path,{'template_name':'Unused'},status=201)['id'];remove(disposable,headers=other,status=403);remove(disposable)
        guarded=req('POST',path,{'template_name':'Linked'},status=201)['id']
        with main.db() as c:c.execute('INSERT INTO recruitment_screening_responses(template_id,candidate_id) VALUES(?,?)',(guarded,cid))
        remove(guarded,status=409)
        base='/api';req('DELETE','/candidate-library/'+str(cid),status=409);assert req('GET','/candidate-library/clear-all/preview')['blocked']
        base='/api/screening-template-management';original=w.audit
        def fail(*a,**kw):raise RuntimeError('synthetic rollback')
        try:
            w.audit=fail;req('POST',path,{'template_name':'Rollback'},status=500)
        finally:w.audit=original
        assert not req('GET',path+'?q=Rollback')
        base='/api/device-mapping-evidence';req('GET','/eligible-employees',headers=e,status=403)
        assert [v['code'] for v in req('GET','/eligible-employees?q=RP3')]==['RP3']
        with main.db() as c:c.execute("UPDATE employees SET account_active=0 WHERE code='RP3'")
        assert req('GET','/eligible-employees?q=RP3')==[]
        with main.db() as c:c.execute("UPDATE employees SET account_active=1 WHERE code='RP3'")
        base='/api/attendance-device-operations';dev={'device_code':'QA-46','device_type':'card','display_name':'QA','location':'Office','vendor':''}
        did=req('POST','/devices',dev,status=201)['id'];delete='/devices/'+str(did)+'?confirm=DELETE'
        req('DELETE',delete,headers=e,status=403)
        original=devices.audit
        try:
            devices.audit=fail;req('DELETE',delete,status=500)
        finally:devices.audit=original
        assert any(d['id']==did for d in req('GET','/devices'));req('DELETE',delete);req('DELETE',delete,status=404)
        did=req('POST','/devices',{**dev,'device_code':'QA-LINKED'},status=201)['id'];delete='/devices/'+str(did)+'?confirm=DELETE'
        req('POST','/maintenance',{'device_id':did,'fault_code':'FAULT','severity':'Low'},status=201);req('DELETE',delete,status=409)
        did=req('POST','/devices',{**dev,'device_code':'QA-ACTIVE'},status=201)['id'];req('PATCH','/devices/'+str(did),{**dev,'device_code':'QA-ACTIVE','status':'Active','expected':{**dev,'device_code':'QA-ACTIVE'},'expected_status':'Inactive'});req('DELETE','/devices/'+str(did)+'?confirm=DELETE',status=409)
        print('PASS: template CRUD, version history, approval, stale protection, linked candidate protection, device deletion and transactional rollback')
