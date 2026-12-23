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
    import main,governance_controls as w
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
        base='/api/governance-controls'
        for path in ('/evidence','/access','/retention'):
            req('GET',path,headers={},status=401);req('GET',path,headers=e,status=403)
        evidence={'control_code':'QA-001','evidence_type':'audit','evidence_reference':'QA-2026-01','expires_on':(datetime.now(timezone.utc)+timedelta(days=1)).date().isoformat()}
        req('POST','/evidence',{**evidence,'expires_on':'2020-01-01'},status=422)
        rid=req('POST','/evidence',evidence,status=201)['id'];req('POST','/evidence',evidence,status=409)
        path='/evidence/'+str(rid);decision={'status':'Approved','note':'Synthetic independent review'}
        req('PATCH',path,decision,status=403)
        req('PATCH',path,{'status':'Cancelled','note':'Test cancel'},headers=other,status=403)
        original=w.audit
        def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
        try:
            w.audit=fail;req('PATCH',path,decision,headers=other,status=500)
        finally:w.audit=original
        assert req('GET','/evidence')[0]['review_status']=='Pending'
        req('PATCH',path,decision,headers=other);req('PATCH',path,decision,headers=other,status=409)
        assert req('GET','/evidence')[0]['review_status']=='Approved'
        rid2=req('POST','/evidence',{**evidence,'evidence_reference':'QA-2026-02'},status=201)['id']
        with main.db() as c:c.execute('UPDATE compliance_evidence_register SET expires_on=? WHERE id=?',('2020-01-01',rid2))
        req('PATCH','/evidence/'+str(rid2),decision,headers=other,status=409)
        req('PATCH','/evidence/'+str(rid2),{'status':'Cancelled','note':'Expired evidence'})
        access={'resource_type':'payroll_records','purpose':'Synthetic review of access request'}
        req('POST','/access',{**access,'resource_type':'arbitrary'},status=422)
        aid=req('POST','/access',access,status=201)['id'];req('POST','/access',access,status=409)
        ap='/access/'+str(aid);access_decision={**decision,'expected':access};req('PATCH',ap,access_decision,status=403);req('PATCH',ap,access_decision,headers=other)
        assert req('GET','/access')[0]['decision_note']==decision['note']
        req('PATCH',ap,access_decision,headers=other,status=409)
        rule={'resource_type':'employee_records','retention_days':365,'enabled':True,'legal_hold':False,'description':'Synthetic retention policy'}
        req('POST','/retention',{**rule,'retention_days':0},status=422);req('POST','/retention',{**rule,'enabled':'true'},status=422)
        tid=req('POST','/retention',rule,status=201)['id'];req('POST','/retention',rule,status=409)
        tp='/retention/'+str(tid);row=req('GET','/retention')[0];assert row['retention_days']==365
        edit={**rule,'retention_days':730,'legal_hold':True,'expected_updated_at':row['updated_at']}
        req('PATCH',tp,{**edit,'expected_updated_at':'invalid'},status=422)
        try:
            w.audit=fail;req('PATCH',tp,edit,status=500)
        finally:w.audit=original
        assert req('GET','/retention')[0]['retention_days']==365
        req('PATCH',tp,edit);req('PATCH',tp,edit,status=409)
        row=req('GET','/retention')[0];assert row['retention_days']==730 and row['legal_hold']
        req('PATCH',tp,{**edit,'legal_hold':False,'expected_updated_at':row['updated_at']},status=409)
        req('PATCH',tp,{**edit,'resource_type':'candidate_records','expected_updated_at':row['updated_at']},status=409)
        req('PATCH',tp,{**edit,'enabled':False,'expected_updated_at':row['updated_at']},headers=other)
        assert not req('GET','/retention')[0]['enabled']
        with main.db() as c:assert c.execute('SELECT COUNT(*) AS n FROM candidates').fetchone()['n']==1
        print('PASS: Phase 37 evidence, access decisions, advisory retention, independent reviews, expiry, stale edits, hold protection, rollback')
