"""Isolated Phase 32 review workflows; never run against an existing database."""
import os,re,tempfile
from pathlib import Path
from datetime import timedelta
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-learning-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,coverage_service_controls as workflows
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={}
        with main.db() as c:
            for code,role in [('CSCA','admin'),('CSCB','admin'),('CSCE','employee'),('CSCF','employee'),('CSCO','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('SyntheticPersonnel123!'))).lastrowid
            eid=ids['CSCE']; backup=ids['CSCF']; other=ids['CSCO']
            pid=c.execute("INSERT INTO leave_coverage_manual_plans(label,primary_employee_id,backup_employee_id,starts_on,ends_on,status) VALUES(?,?,?,?,?,?)",('Synthetic Coverage',eid,backup,'2027-01-01','2027-01-07','Confirmed')).lastrowid
            pid2=c.execute("INSERT INTO leave_coverage_manual_plans(label,primary_employee_id,backup_employee_id,starts_on,ends_on,status) VALUES(?,?,?,?,?,?)",('Other Coverage',eid,other,'2027-01-01','2027-01-07','Confirmed')).lastrowid
            tid=c.execute('INSERT INTO tickets(employee_id,subject,category,description,status,priority,created_at) VALUES(?,?,?,?,?,?,?)',(eid,'Test escalation','HR','Synthetic','Open','Normal','2026-01-01')).lastrowid
            tid2=c.execute('INSERT INTO tickets(employee_id,subject,category,description,status,priority,created_at) VALUES(?,?,?,?,?,?,?)',(eid,'Closed ticket','HR','Synthetic','Closed','Normal','2026-01-01')).lastrowid
            did=c.execute('INSERT INTO departments(name,location) VALUES(?,?)',('Test department','Office')).lastrowid
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e,_,_=map(login,ids);base='/api/coverage-service-controls'
        def req(method,path,body=None,h=a,expected=200):
            r=client.request(method,base+path,headers=h,json=body);assert r.status_code==expected,(method,path,r.status_code,r.text);return r.json() if expected!=500 else None
        assert req('GET','/parents/coverage?search=Synthetic')[0]['id']==pid
        assert {x['id'] for x in req('GET',f'/coverage/{pid}/assignees')}=={eid,backup}
        p=f'/coverage/{pid}'; body={'assignee_id':backup,'task_title':'Handover files','due_date':'2027-01-03'}
        req('GET',p,h={},expected=401);req('GET',p,h=e,expected=403);req('POST',p,body,h=e,expected=403)
        req('POST',p,{**body,'assignee_id':other},expected=422);req('POST',p,{**body,'due_date':'2027-01-08'},expected=422)
        rid=req('POST',p,body,expected=201)['id']; req('POST',p,body,expected=409)
        req('PUT',f'/coverage/{pid2}/{rid}',{'task_status':'done'},expected=404)
        req('PUT',p+'/'+str(rid),{'task_status':'done'});req('PUT',p+'/'+str(rid),{'task_status':'cancelled'},expected=409)
        assert req('GET',p)[0]['task_status']=='done'
        p=f'/tickets/{tid}';body={'assigned_to':ids['CSCB'],'escalation_level':2,'reason':'Needs review'}
        req('POST',p,body,h=e,expected=403);req('POST',p,{**body,'assigned_to':eid},expected=422);req('POST',f'/tickets/{tid2}',body,expected=409)
        rid=req('POST',p,body,expected=201)['id']; req('POST',p,body,expected=409);path=p+'/'+str(rid)
        req('PUT',path,{'resolution_status':'Resolved'},expected=403)
        original=workflows.audit
        try:
            def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
            workflows.audit=fail;req('PUT',path,{'resolution_status':'Resolved'},h=b,expected=500)
        finally:workflows.audit=original
        assert req('GET',p)[0]['resolution_status']=='Open'
        req('PUT',path,{'resolution_status':'Resolved'},h=b);assert req('GET',p)[0]['resolution_status']=='Resolved'
        p='/blackouts';body={'department_id':did,'starts_on':'2027-02-01','ends_on':'2027-02-07','reason':'Planning only'}
        req('POST',p,body,h=e,expected=403);req('POST',p,{**body,'department_id':99999999},expected=422);req('POST',p,{**body,'ends_on':'2027-01-01'},expected=422)
        rid=req('POST',p,body,expected=201)['id'];path=p+'/'+str(rid)
        req('PUT',path,{'review_status':'Approved'},expected=403);req('PUT',path,{'review_status':'Approved'},h=b)
        assert req('GET',p)[0]['review_status']=='Approved'
        req('PUT',path,{'review_status':'Cancelled'},h=b);req('PUT',path,{'review_status':'Approved'},h=b,expected=409)
        with main.db() as c:
            assert c.execute('SELECT status FROM tickets WHERE id=?',(tid,)).fetchone()['status']=='Open'
            assert c.execute('SELECT status FROM leave_coverage_manual_plans WHERE id=?',(pid,)).fetchone()['status']=='Confirmed'
            assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'phase32.%'").fetchone()['n']==7
        print('PASS: Phase 32 coverage tasks, escalation and advisory blackout, roles, validation, state transitions, rollback and preserved parent records')
