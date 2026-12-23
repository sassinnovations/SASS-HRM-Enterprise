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
    import main,device_mapping_evidence as w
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
        dev={'device_code':'TEST-DEV45','device_type':'card','display_name':'Test device','location':'Office','vendor':'QA'}
        did=req('POST','/attendance-device-operations/devices',dev,status=201)['id']
        with main.db() as c:
            eid=c.execute("SELECT id FROM employees WHERE code='RP3'").fetchone()['id']
            aid=c.execute("SELECT id FROM employees WHERE code='RP1'").fetchone()['id']
        base='/api/device-mapping-evidence'
        for path in ('/mappings','/batches','/checkpoints'):
            req('GET',path,headers={},status=401);req('GET',path,headers=e,status=403)
        payload={'device_id':did,'employee_id':eid,'subject_uuid':'d9b941c7-3fdc-450a-98c1-42b3867579ca'}
        req('POST','/mappings',payload,status=409)
        base='/api'
        req('PATCH','/attendance-device-operations/devices/'+str(did),{**dev,'status':'Active','expected':dev,'expected_status':'Inactive'})
        base='/api/device-mapping-evidence'
        req('POST','/mappings',payload,headers=e,status=403)
        req('POST','/mappings',{**payload,'employee_id':999999},status=404)
        req('POST','/mappings',{**payload,'subject_uuid':'not-a-uuid'},status=422)
        mid=req('POST','/mappings',payload,status=201)['id']
        req('POST','/mappings',payload,status=409)
        req('POST','/mappings',{**payload,'employee_id':aid},status=409)
        req('PATCH',f'/mappings/{mid}/revoke',{'reason':'Test revocation'},headers=e,status=403)
        req('PATCH',f'/mappings/{mid}/revoke',{'reason':'Test revocation'},headers=other)
        assert not req('GET','/mappings')[0]['active']
        req('POST','/mappings',payload,status=409)
        req('PATCH',f'/mappings/{mid}/revoke',{'reason':'Test revocation'},status=409)
        batch={'device_id':did,'batch_key':'A-01','event_count':12,'accepted_count':10,'received_at':'2026-01-02T05:30:00+05:30','processing_status':'processed'}
        req('POST','/batches',{**batch,'accepted_count':13},status=422)
        req('POST','/batches',{**batch,'processing_status':'received'},status=422)
        req('POST','/batches',{**batch,'received_at':'2026-01-02T05:30:00'},status=422)
        req('POST','/batches',batch,headers=e,status=403)
        req('POST','/batches',batch,status=201)
        req('POST','/batches',{**batch,'batch_key':'a-01'},status=409)
        assert req('GET','/checkpoints')[0]['sync_state']=='ok'
        req('POST','/batches',{**batch,'batch_key':'OLD','received_at':'2026-01-01T00:00:00Z','processing_status':'failed','accepted_count':0},status=201)
        assert req('GET','/checkpoints')[0]['sync_state']=='ok'
        req('POST','/batches',{**batch,'batch_key':'SAME'},status=409)
        newer={**batch,'batch_key':'NEW','received_at':'2026-01-03T00:00:00Z','processing_status':'failed','accepted_count':0}
        original=w.audit
        def fail(*a,**kw):raise RuntimeError('Synthetic audit failure')
        try:
            w.audit=fail;req('POST','/batches',newer,status=500)
        finally:w.audit=original
        assert len(req('GET','/batches'))==2 and req('GET','/checkpoints')[0]['sync_state']=='ok'
        req('POST','/batches',newer,status=201)
        assert req('GET','/checkpoints')[0]['sync_state']=='error'
        assert len(req('GET','/batches'))==3
        print('PASS: device mappings, reserved revocations, external batch counts, monotonic checkpoint, audit rollback and HR authorization')
