"""Isolated API regression; optional disposable MySQL only, never production."""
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase48-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,interview_management as w
    with TestClient(main.app,raise_server_exceptions=False) as client:
        with main.db() as c:
            ids={}
            for code,role in [('M48A','admin'),('M48B','admin'),('M48E','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('Synthetic48Test123!'))).lastrowid
            jid=c.execute('INSERT INTO jobs(title,department,location,employment_type,openings,status,created_at) VALUES(?,?,?,?,?,?,?)',('QA','QA','Office','Full-time',1,'Open','2026-01-01')).lastrowid
            otherjob=c.execute('INSERT INTO jobs(title,department,location,employment_type,openings,status,created_at) VALUES(?,?,?,?,?,?,?)',('Other','QA','Office','Full-time',1,'Open','2026-01-01')).lastrowid
            cid=c.execute('INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES(?,?,?,?,?)',('Phase48 Applicant','QA','Applied','Test','2026-01-01')).lastrowid
            iid=c.execute('INSERT INTO interviews(candidate_id,interviewer_id,scheduled_at,duration_minutes,mode,status,created_at) VALUES(?,?,?,?,?,?,?)',(cid,ids['M48A'],'2099-01-01T10:00:00+00:00',45,'Video','Scheduled','2026-01-01')).lastrowid
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'Synthetic48Test123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        h=login('M48A');other=login('M48B');emp=login('M48E')
        def req(method,path,body=None,headers=h,status=200):
            r=client.request(method,'/api'+path,headers=headers,json=body);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json() if status!=500 else None
        base='/interview-management';path=f'{base}/{iid}';panel=path+'/panel';score=path+'/scorecards'
        def record(url,rid):return next(r for r in req('GET',url) if r['id']==rid)
        def delete(url,rid,status=200,headers=h):return req('DELETE',f'{url}/{rid}?confirm=DELETE&expected='+record(url,rid)['expected'],headers=headers,status=status)
        req('GET',base+'/lookups/interviews',headers={},status=401);req('GET',panel,headers=emp,status=403)
        assert [r['id'] for r in req('GET',base+'/lookups/interviews?q=Phase48')]==[iid]
        assert ids['M48E'] not in [r['id'] for r in req('GET',base+'/lookups/reviewers?q=M48')]
        payload={'reviewer_id':ids['M48B'],'panel_role':'Technical'}
        req('POST',panel,{**payload,'reviewer_id':ids['M48E']},status=422)
        pid=req('POST',panel,payload,status=201)['id'];req('POST',panel,payload,status=409)
        patch={**payload,'panel_role':'Lead','expected':record(panel,pid)['expected']};req('PATCH',f'{panel}/{pid}',patch);req('PATCH',f'{panel}/{pid}',patch,status=409)
        req('POST',f'{panel}/{pid}/response',{'status':'Accepted','expected':record(panel,pid)['expected']});delete(panel,pid,status=409)
        pid2=req('POST',panel,{'reviewer_id':ids['M48A'],'panel_role':'HR'},status=201)['id'];delete(panel,pid2)
        def fail(*a,**kw):raise RuntimeError('synthetic rollback')
        original=w.audit
        try:
            w.audit=fail;req('POST',panel,{'reviewer_id':ids['M48A'],'panel_role':'Observer'},status=500)
        finally:w.audit=original
        assert len(req('GET',panel))==1
        body={'job_id':jid,'competency_code':'Python','score':80.25,'evidence_reference':'Rubric QA'}
        req('POST',score,body,status=409)
        with main.db() as c:c.execute("UPDATE interviews SET status='Completed' WHERE id=?",(iid,))
        assert [r['id'] for r in req('GET',path+'/jobs')]==[jid]
        req('POST',score,{**body,'job_id':otherjob},status=422);req('POST',score,{**body,'score':101},status=422)
        sid=req('POST',score,body,status=201)['id'];req('POST',score,{**body,'competency_code':'python'},status=409)
        edit={**body,'score':85.5,'expected':record(score,sid)['expected']};req('PATCH',f'{score}/{sid}',edit,headers=other,status=403);req('PATCH',f'{score}/{sid}',edit);req('PATCH',f'{score}/{sid}',edit,status=409)
        req('POST',f'{score}/{sid}/finalize',{'recommendation':'Proceed','expected':record(score,sid)['expected']});delete(score,sid,status=409)
        draft=req('POST',score,{**body,'competency_code':'SQL'},status=201)['id'];delete(score,draft,headers=other,status=403);delete(score,draft)
        with main.db() as c:assert c.execute('SELECT stage FROM candidates WHERE id=?',(cid,)).fetchone()['stage']=='Applied'
        assert req('GET','/candidate-library/clear-all/preview')['counts']['interview_scorecards']==1
        req('GET','/me/page-display-settings',headers=emp,status=404)
        print('PASS: panel and scorecard CRUD, finalization, validation, ownership, stale edits and rollback; retired display settings route absent')
