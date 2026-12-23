"""Isolated Phase 28 review workflows; never run against an existing database."""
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
    import main,career_privacy_reviews as workflows
    from leave_rules import leave_today
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={}
        with main.db() as c:
            for code,role in [('LRVA','admin'),('LRVB','admin'),('LRVE','employee'),('LRVO','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('SyntheticPersonnel123!'))).lastrowid
            eid=ids['LRVE']; other=ids['LRVO']; today=leave_today(c)
            cid=c.execute('INSERT INTO courses(title,category,duration_hours) VALUES(?,?,?)',('QA28 Course','Technical',2)).lastrowid
            c.execute('INSERT INTO enrollments(employee_id,course_id,status,enrolled_at) VALUES(?,?,?,?)',(eid,cid,'Completed',workflows.now()))
            jid=c.execute('INSERT INTO jobs(title,department,location,employment_type,created_at) VALUES(?,?,?,?,?)',('QA28 Job','QA','Office','Full time',workflows.now())).lastrowid
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e,o=map(login,ids);base='/api/personnel-reviews'
        def req(method,path,body=None,h=a,expected=200):
            r=client.request(method,base+path,headers=h,json=body);assert r.status_code==expected,(method,path,r.status_code,r.text);return r.json() if expected!=500 else None
        cases=[('privacy-corrections',{'data_category':'Contact details','request_reason':'Synthetic request'},{'request_status':'Resolved','correction_reference':'QA-REF'},'request_status','Submitted')]
        for kind,body,decision,state,initial in cases:
            if kind=='privacy-corrections':decision={**decision,'expected':body,'source_corrected':True}
            p=f'/{kind}/{eid}'
            req('GET',p,h={},expected=401);req('POST',p,body,h=e,expected=403);req('GET',p,h=e,expected=403)
            if kind=='certificate-renewals':req('POST',f'/{kind}/{other}',body,expected=422)
            if kind=='mobility-applications':req('POST',p,{**body,'job_id':99999999},expected=422)
            rid=req('POST',p,body,expected=201)['id']; path=p+'/'+str(rid)
            req('POST',p,body,expected=409);req('PUT',f'/{kind}/{other}/{rid}',decision,expected=404);req('PUT',path,decision,h=e,expected=403)
            if kind=='certificate-renewals':
                with main.db() as c:c.execute("UPDATE enrollments SET status='Enrolled' WHERE employee_id=? AND course_id=?",(eid,cid))
                req('PUT',path,decision,expected=409)
                with main.db() as c:c.execute("UPDATE enrollments SET status='Completed' WHERE employee_id=? AND course_id=?",(eid,cid))
            if kind=='mobility-applications':
                with main.db() as c:c.execute("UPDATE jobs SET status='Closed' WHERE id=?",(jid,))
                req('PUT',path,decision,expected=422)
                with main.db() as c:c.execute("UPDATE jobs SET status='Open' WHERE id=?",(jid,))
            if kind=='privacy-corrections':
                req('PUT',path,{'request_status':'Resolved'},h=b,expected=422)
                req('PUT',path,decision,expected=403)
                original=workflows.audit
                try:
                    def fail(*args,**kw):raise RuntimeError('Synthetic audit failure')
                    workflows.audit=fail;req('PUT',path,decision,h=b,expected=500)
                finally:workflows.audit=original
                assert req('GET',p)[0][state]==initial
            req('PUT',path,decision,h=b);req('PUT',path,decision,h=b,expected=409)
            assert req('GET',p)[0][state]==decision[state]
        with main.db() as c:
            assert c.execute('SELECT status FROM jobs WHERE id=?',(jid,)).fetchone()['status']=='Open'
            assert c.execute('SELECT email FROM employees WHERE id=?',(eid,)).fetchone()['email']=='lrve@test.invalid'
            assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'phase28.%'").fetchone()['n']==2
        print('PASS: privacy correction reviews, ownership, independent approval, audit rollback')
