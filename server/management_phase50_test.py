"""Isolated workforce and requisition management API regression; never production data."""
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase50-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,workforce_hiring_management as w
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
            did=c.execute('INSERT INTO departments(name,location) VALUES(?,?)',('Phase 50 Engineering','Office')).lastrowid
            jid=c.execute('INSERT INTO jobs(title,department,location,employment_type,openings,created_at) VALUES(?,?,?,?,?,?)',('Phase 50 Developer','Phase 50 Engineering','Office','Full-time',2,'2026-01-01')).lastrowid
            d2=c.execute('INSERT INTO departments(name,location) VALUES(?,?)',('Unused planning department','Office')).lastrowid
            employees=c.execute('SELECT COUNT(*) AS n FROM employees').fetchone()['n']
        base='/workforce-planning';p=base+'/headcount';r=base+'/requisitions'
        def record(path,rid):return next(v for v in req('GET',path) if v['id']==rid)
        def delete(path,rid,headers=h,status=200):return req('DELETE',f'{path}/{rid}?confirm=DELETE&expected='+record(path,rid)['expected'],headers=headers,status=status)
        def decision(path,rid,value,headers=h,status=200):return req('POST',f'{path}/{rid}/decision',{'expected':record(path,rid)['expected'],'status':value},headers=headers,status=status)
        for url in (p,r,base+'/departments',base+'/jobs'):
            req('GET',url,headers={},status=401);req('GET',url,headers=emp,status=403);req('GET',url,headers=mgr,status=403)
        assert [v['id'] for v in req('GET',base+'/departments?q=Phase%2050')]==[did]
        assert [v['id'] for v in req('GET',base+'/jobs?q=Phase%2050')]==[jid]
        pb={'department_id':did,'planning_period':'2099-01','approved_positions':3,'planned_positions':5,'justification':'Workforce expansion planning'}
        req('POST',p,{**pb,'department_id':9999999},status=422);req('POST',p,{**pb,'planning_period':'2099-13'},status=422);req('POST',p,{**pb,'planned_positions':-1},status=422)
        pid=req('POST',p,pb,status=201)['id'];req('POST',p,pb,status=409);assert record(p,pid)['department_name']=='Phase 50 Engineering'
        edit={**pb,'planned_positions':6,'expected':record(p,pid)['expected']};req('PATCH',f'{p}/{pid}',edit,headers=other,status=403);req('PATCH',f'{p}/{pid}',edit);req('PATCH',f'{p}/{pid}',edit,status=409)
        delete(p,pid,headers=other,status=403);decision(p,pid,'Approved',status=403);decision(p,pid,'Approved',headers=other);delete(p,pid,status=409);assert record(p,pid)['review_status']=='Approved'
        pd=req('POST',p,{**pb,'department_id':d2},status=201)['id'];req('DELETE',f'/organization/departments/{d2}',{'confirm':'DELETE','reason':'Test protected department'},status=409);delete(p,pd);req('DELETE',f'/organization/departments/{d2}',{'confirm':'DELETE','reason':'Test unused department'},status=200)
        pc=req('POST',p,{**pb,'planning_period':'2099-02'},status=201)['id'];decision(p,pc,'Cancelled');assert record(p,pc)['review_status']=='Cancelled'
        rb={'job_id':jid,'requested_title':'Phase 50 Developer','openings_requested':3,'business_justification':'Additional engineering capacity'}
        req('POST',r,{**rb,'openings_requested':0},status=422);req('POST',r,{**rb,'job_id':9999999},status=422)
        rid=req('POST',r,rb,status=201)['id'];assert record(r,rid)['vacancy_title']=='Phase 50 Developer'
        edit={**rb,'openings_requested':4,'expected':record(r,rid)['expected']};req('PATCH',f'{r}/{rid}',edit,headers=other,status=403);req('PATCH',f'{r}/{rid}',edit);req('PATCH',f'{r}/{rid}',edit,status=409)
        decision(r,rid,'Approved',status=403);decision(r,rid,'Approved',headers=other);delete(r,rid,status=409);assert record(r,rid)['approval_status']=='Approved'
        rid2=req('POST',r,{**rb,'job_id':None,'requested_title':'Unlinked draft'},status=201)['id'];delete(r,rid2,headers=other,status=403);delete(r,rid2)
        rid3=req('POST',r,{**rb,'requested_title':'Rejected draft'},status=201)['id'];decision(r,rid3,'Rejected',headers=other);assert record(r,rid3)['approval_status']=='Rejected'
        def fail(*a,**k):raise RuntimeError('synthetic audit failure')
        original=w.audit
        try:
            w.audit=fail;req('POST',r,{**rb,'requested_title':'Rollback requisition'},status=500);req('POST',p,{**pb,'planning_period':'2099-03'},status=500)
        finally:w.audit=original
        assert req('GET',r+'?q=Rollback')==[] and req('GET',p+'?q=2099-03')==[]
        with main.db() as c:
            assert c.execute('SELECT openings FROM jobs WHERE id=?',(jid,)).fetchone()['openings']==2
            assert c.execute('SELECT COUNT(*) AS n FROM employees').fetchone()['n']==employees
        print('PASS: headcount and hiring requisition CRUD, searchable selectors, ownership, independent decisions, protected history, linked department deletion, validation, audit rollback and unchanged staffing')
