"""Isolated offer approval management API regression; never production data."""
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
            cur.execute('SELECT COUNT(*) AS n FROM information_schema.tables WHERE table_schema=DATABASE()');assert cur.fetchone()['n']==0,'Refusing nonempty database'
    finally:raw.close()
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase51-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,offer_management as w
    with TestClient(main.app,raise_server_exceptions=False) as client:
        with main.db() as c:
            ids={}
            for code,role,active in [('P50A','admin',1),('P50E','employee',1),('P50M','manager',1),('P50B','admin',1),('P50I','employee',0)]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,?)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('Synthetic50Test123!'),active)).lastrowid
            runs=c.execute('SELECT COUNT(*) AS n FROM pay_runs_v2').fetchone()['n']
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'Synthetic50Test123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        h=login('P50A');emp=login('P50E');mgr=login('P50M')
        other=login('P50B')
        def req(method,path,body=None,headers=h,status=200):
            r=client.request(method,'/api'+path,headers=headers,json=body);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json() if status!=500 else None
        with main.db() as c:
            cid=c.execute('INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES(?,?,?,?,?)',('Phase51 Applicant','QA','Applied','Test','2026-01-01')).lastrowid
            jid=c.execute('INSERT INTO jobs(title,department,location,employment_type,openings,created_at) VALUES(?,?,?,?,?,?)',('QA','Quality','Office','Full-time',2,'2026-01-01')).lastrowid
            bad=c.execute('INSERT INTO jobs(title,department,location,employment_type,openings,created_at) VALUES(?,?,?,?,?,?)',('Unrelated','Quality','Office','Full-time',2,'2026-01-01')).lastrowid
        base='/offer-management';a=base+'/approvals';e=base+'/responses'
        def record(rid):return next(v for v in req('GET',a) if v['id']==rid)
        def delete(rid,headers=h,status=200):return req('DELETE',f'{a}/{rid}?confirm=DELETE&expected='+record(rid)['expected'],headers=headers,status=status)
        def decision(rid,value,headers=h,status=200):return req('POST',f'{a}/{rid}/decision',{'expected':record(rid)['expected'],'decision':value,'decision_note':'Independent decision note'},headers=headers,status=status)
        for url in (a,e,base+'/candidates',base+f'/candidates/{cid}/jobs'):
            req('GET',url,headers={},status=401);req('GET',url,headers=emp,status=403);req('GET',url,headers=mgr,status=403)
        assert [x['id'] for x in req('GET',base+'/candidates?q=Phase51')]==[cid]
        assert [x['id'] for x in req('GET',base+f'/candidates/{cid}/jobs')]==[jid]
        b={'candidate_id':cid,'job_id':jid,'approval_level':'HR','decision_note':'Initial offer justification'}
        req('POST',a,{**b,'job_id':bad},status=422);req('POST',a,{**b,'approval_level':'Invalid'},status=422)
        rid=req('POST',a,b,status=201)['id'];req('POST',a,b,status=409)
        ev={'approval_id':rid,'event_type':'Accepted','secure_offer_reference':'offer-reference-51'}
        req('POST',e,ev,status=422)
        edit={**b,'decision_note':'Revised offer justification','expected':record(rid)['expected']}
        req('PATCH',f'{a}/{rid}',edit,headers=other,status=403);req('PATCH',f'{a}/{rid}',edit);req('PATCH',f'{a}/{rid}',edit,status=409)
        delete(rid,headers=other,status=403);decision(rid,'Approved',status=403)
        assert req('GET','/candidate-library/clear-all/preview')['blocked']
        req('DELETE',f'/candidate-library/{cid}',status=409)
        draft=req('POST',a,{**b,'approval_level':'Finance'},status=201)['id'];delete(draft)
        cancelled=req('POST',a,{**b,'approval_level':'Management'},status=201)['id'];decision(cancelled,'Cancelled');delete(cancelled,status=409)
        decision(rid,'Approved',headers=other);delete(rid,status=409)
        req('POST',e,ev,headers=emp,status=403)
        def fail(*a,**k):raise RuntimeError('synthetic audit failure')
        original=w.audit
        try:
            w.audit=fail;req('POST',e,ev,status=500)
        finally:w.audit=original
        assert req('GET',e)==[]
        req('POST',e,ev,status=201);req('POST',e,ev,status=409)
        assert req('GET',e)[0]['event_type']=='Accepted'
        with main.db() as c:
            assert c.execute('SELECT stage FROM candidates WHERE id=?',(cid,)).fetchone()['stage']=='Applied'
            assert c.execute('SELECT openings FROM jobs WHERE id=?',(jid,)).fetchone()['openings']==2
        print('PASS: offer approval draft CRUD, searchable selectors, independent review, response history, protected candidate deletion and audit rollback')
