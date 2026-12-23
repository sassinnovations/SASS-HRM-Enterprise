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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-recruit-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,recruitment_quality_controls as w
    with TestClient(main.app,raise_server_exceptions=False) as client:
        with main.db() as c:
            for code,role in [('RQCA','admin'),('RQCE','employee')]:
                c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('SyntheticPersonnel123!')))
            ids=[c.execute('INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES(?,?,?,?,?)',(name,'QA','Applied','Test','2026-01-01')).lastrowid for name in ('Test A','Test B','Test C')]
        a,b,cid=ids
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        h=login('RQCA');e=login('RQCE');base='/api/recruitment-quality'
        def req(method,path,body=None,headers=h,status=200):
            r=client.request(method,base+path,headers=headers,json=body);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json() if status!=500 else None
        req('GET','/candidates',headers={},status=401);req('GET','/candidates',headers=e,status=403)
        assert len(req('GET','/candidates?search=Test'))==3
        p=f'/tags/{a}';body={'tag_name':'Python'}
        req('POST',p,body,headers=e,status=403);req('POST','/tags/999999',body,status=404)
        tag=req('POST',p,body,status=201)['id'];req('POST',p,{'tag_name':'python'},status=409)
        req('DELETE',f'/tags/{b}/{tag}',status=404);req('DELETE',p+'/'+str(tag));assert not req('GET',p)
        p=f'/duplicates/{a}';body={'possible_duplicate_id':b,'match_reason':'Similar contact details'}
        req('POST',p,{**body,'possible_duplicate_id':a},status=422)
        rid=req('POST',p,body,status=201)['id'];req('POST',f'/duplicates/{b}',{**body,'possible_duplicate_id':a},status=409)
        assert req('GET',f'/duplicates/{b}')[0]['id']==rid
        req('PUT',f'/duplicates/{cid}/{rid}',{'status':'Distinct'},status=404)
        original=w.audit
        try:
            def fail(*args,**kwargs):raise RuntimeError('Synthetic failure')
            w.audit=fail;req('PUT',p+'/'+str(rid),{'status':'Distinct'},status=500)
        finally:w.audit=original
        assert req('GET',p)[0]['status']=='Open'
        req('PUT',p+'/'+str(rid),{'status':'Distinct'});req('PUT',p+'/'+str(rid),{'status':'Cancelled'},status=409)
        p=f'/deadlines/{a}';body={'stage':'Applied','due_on':'2020-01-01'}
        req('POST',p,{**body,'stage':'Hired'},status=409);req('POST',p,{**body,'due_on':'0001-01-01'},status=422)
        did=req('POST',p,body,status=201)['id'];req('POST',p,body,status=409)
        assert req('GET',p)[0]['overdue'] is True
        with main.db() as c:c.execute('UPDATE candidates SET stage=? WHERE id=?',('Screening',a))
        assert req('GET',p)[0]['stage_changed'] is True
        req('PUT',p+'/'+str(did),{'case_status':'Resolved'});assert req('GET',p)[0]['overdue'] is False
        preview=client.get('/api/candidate-library/clear-all/preview',headers=h);assert preview.status_code==200,preview.text
        assert preview.json()['blocked'] and preview.json()['counts']['duplicate_reviews']==1
        clear=client.post('/api/candidate-library/clear-all',headers=h,json={'confirmation':'CLEAR ALL CANDIDATES','reason':'Synthetic deletion protection test','expected_candidates':3,'expected_import_batches':0});assert clear.status_code==409,clear.text
        for x in (a,b):
            r=client.delete(f'/api/candidate-library/{x}',headers=h);assert r.status_code==409,r.text
        with main.db() as c:
            assert c.execute('SELECT COUNT(*) AS n FROM candidates').fetchone()['n']==3
            assert c.execute('SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE ? ',('phase34.%',)).fetchone()['n']==6
        print('PASS: Phase 34 candidate tags, duplicate review, stage deadlines, authorization, rollback and deletion protection')
