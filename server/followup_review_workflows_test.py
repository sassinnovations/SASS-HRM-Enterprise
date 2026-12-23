"""Isolated API workflow, authorization, ownership, audit and finalization regression."""
import os,re,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from concurrent.futures import ThreadPoolExecutor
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-personnel-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main, followup_review_workflows as workflows
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={}
        with main.db() as c:
            for code,role in [('PRA','admin'),('PRB','admin'),('PRE','employee'),('PRO','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('SyntheticPersonnel123!'))).lastrowid
            c_id=c.execute('INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES(?,?,?,?,?)',('Synthetic Candidate','QA','Applied','Test','2026-01-01')).lastrowid
            iid=c.execute('INSERT INTO interviews(candidate_id,interviewer_id,scheduled_at,duration_minutes,mode,created_at) VALUES(?,?,?,?,?,?)',(c_id,ids['PRA'],'2026-01-02T09:00:00+00:00',45,'Video','2026-01-01')).lastrowid
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e,o=map(login,ids); eid=ids['PRE']; other=ids['PRO']; base='/api/personnel-reviews'
        def req(method,path,body=None,h=a,expected=200):
            r=client.request(method,base+path,headers=h,json=body);assert r.status_code==expected,(method,path,r.status_code,r.text);return r.json() if expected!=500 else None
        with main.db() as c:
            cid2=c.execute('INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES(?,?,?,?,?)',('Another Candidate','QA','Applied','Test','2026-01-01')).lastrowid
            lid=c.execute('INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at) VALUES(?,?,?,?,?,?,?,?)',(eid,'2025-01-01','2025-01-03','Annual','Synthetic',3,'Approved','2025-01-01')).lastrowid
            lid2=c.execute('INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at) VALUES(?,?,?,?,?,?,?,?)',(eid,'2025-02-01','2025-02-03','Annual','Synthetic',3,'Pending','2025-01-01')).lastrowid
        ap=f'/assessments/{c_id}'; rp=f'/references/{c_id}'; lp=f'/return-to-work/{lid}'
        for p in [ap,rp,lp]:
            req('GET',p,h={},expected=401);req('GET',p,h=e,expected=403);req('POST',p,{},h=e,expected=403)
        for kind, target in [('candidates',c_id),('leave',lid)]:
            assert target in [r['id'] for r in req('GET','/followup-parents/'+kind)]
            req('GET','/followup-parents/'+kind,h=e,expected=403)
        assert lid2 not in [r['id'] for r in req('GET','/followup-parents/leave')]
        req('POST',ap,{'assessment_type':'   '},expected=422)
        def create(h):return client.post(base+ap,headers=h,json={'assessment_type':'Technical'})
        with ThreadPoolExecutor(max_workers=2) as ex: results=list(ex.map(create,(a,b)))
        assert sorted(r.status_code for r in results)==[201,409],[(r.status_code,r.text) for r in results]
        aid=req('GET',ap)[0]['id'];decision={'result_status':'Passed','score_percent':87,'evaluation_note':'Manual test'}
        req('PUT',f'/assessments/{cid2}/{aid}',decision,expected=404)
        req('PUT',ap+'/'+str(aid),{**decision,'score_percent':101},expected=422)
        req('PUT',ap+'/'+str(aid),decision);req('PUT',ap+'/'+str(aid),decision,expected=409)
        assert float(req('GET',ap)[0]['score_percent'])==87
        ref=req('POST',rp,{'review_method':'Employer reference'},expected=201)['id']
        req('POST',rp,{'review_method':'Employer reference'},expected=409)
        req('PUT',rp+'/'+str(ref),{'review_status':'Verified','review_summary':'Consent and reference verified'})
        req('PUT',rp+'/'+str(ref),{'review_status':'Cancelled','review_summary':'Test'},expected=409)
        req('POST',f'/return-to-work/{lid2}',{'expected_return_on':'2025-02-04'},expected=409)
        req('POST',lp,{'expected_return_on':'2025-01-03'},expected=422)
        ret=req('POST',lp,{'expected_return_on':'2025-01-04'},expected=201)['id']
        req('POST',lp,{'expected_return_on':'2025-01-04'},expected=409)
        req('PUT',lp+'/'+str(ret),{'confirmation_status':'Confirmed','actual_return_on':'2025-01-02'},expected=422)
        req('PUT',lp+'/'+str(ret),{'confirmation_status':'Confirmed','actual_return_on':'9999-01-01'},expected=422)
        req('PUT',lp+'/'+str(ret),{'confirmation_status':'Confirmed','actual_return_on':'2025-01-04'})
        req('PUT',lp+'/'+str(ret),{'confirmation_status':'Cancelled'},expected=409)
        assert req('GET',lp)[0]['confirmed_by']==ids['PRA']
        # Protect even candidates whose only related record is a cascading assessment.
        req('POST',f'/assessments/{cid2}',{'assessment_type':'Test'},expected=201)
        assert client.delete(f'/api/candidate-library/{cid2}',headers=a).status_code==409
        preview=client.get('/api/candidate-library/clear-all/preview',headers=a).json();assert preview['blocked'] and preview['counts']['assessments']==2 and preview['counts']['reference_checks']==1
        clear=client.post('/api/candidate-library/clear-all',headers=a,json={'confirmation':'CLEAR ALL CANDIDATES','reason':'Synthetic safety test','expected_candidates':preview['counts']['candidates'],'expected_import_batches':preview['counts']['import_batches']});assert clear.status_code==409,clear.text
        orig=workflows.audit
        def fail(*args,**kwargs):raise RuntimeError('synthetic audit failure')
        try:
            workflows.audit=fail;req('POST',ap,{'assessment_type':'Rollback test'},expected=500)
        finally:workflows.audit=orig
        assert len(req('GET',ap))==1
        with main.db() as c:
            assert c.execute('SELECT stage FROM candidates WHERE id=?',(c_id,)).fetchone()['stage']=='Applied'
            assert c.execute('SELECT status,days FROM leave_requests WHERE id=?',(lid,)).fetchone()['days']==3
            assert c.execute('SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE ?',('followup.%',)).fetchone()['n']==7
            c.execute('UPDATE employees SET account_deleted_at=? WHERE id=?',('2026-01-03',eid))
        req('GET',lp,expected=404)
        print('PASS: candidate assessments, references and return-to-work, authorization, concurrency, audit rollback')
