"""Isolated Phase 31 review workflows; never run against an existing database."""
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
    import main,roster_break_reviews as workflows
    from leave_rules import leave_today
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={}
        with main.db() as c:
            for code,role in [('LRVA','admin'),('LRVB','admin'),('LRVE','employee'),('LRVO','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('SyntheticPersonnel123!'))).lastrowid
            eid=ids['LRVE']; other=ids['LRVO']; today=leave_today(c)
            aid=c.execute('INSERT INTO attendance(employee_id,day,status,check_in) VALUES(?,?,?,?)',(eid,'2025-01-02','Present','09:00')).lastrowid
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e,o=map(login,ids);base='/api/personnel-reviews'
        def req(method,path,body=None,h=a,expected=200):
            r=client.request(method,base+path,headers=h,json=body);assert r.status_code==expected,(method,path,r.status_code,r.text);return r.json() if expected!=500 else None
        with main.db() as c:
            s1=c.execute("INSERT INTO shifts(name,start_time,end_time,location) VALUES(?,?,?,?)",('Morning','09:00','17:00','Office')).lastrowid
            s2=c.execute("INSERT INTO shifts(name,start_time,end_time,location) VALUES(?,?,?,?)",('Evening','13:00','21:00','Office')).lastrowid
            assignment=c.execute('INSERT INTO shift_assignments(employee_id,shift_id,work_day) VALUES(?,?,?)',(eid,s1,'2027-01-02')).lastrowid
        cases=[('break-reviews',{'attendance_id':aid,'start_time':'12:00','end_time':'12:30','break_category':'Meal'})]
        for kind,body in cases:
            p=f'/{kind}/{eid}'; decision={'review_status':'Approved'}
            req('GET',p,h={},expected=401);req('GET',p,h=e,expected=403);req('POST',p,body,h=e,expected=403)
            req('POST',f'/{kind}/{other}',body,expected=422)
            if kind=='break-reviews':req('POST',p,{**body,'end_time':'11:00'},expected=422)
            else:
                req('POST',p,{**body,'proposed_shift_id':s1},expected=422)
                req('POST',p,{**body,'proposed_shift_id':99999999},expected=422)
            rid=req('POST',p,body,expected=201)['id'];path=p+'/'+str(rid)
            req('POST',p,body,expected=409)
            if kind=='break-reviews':req('POST',p,{**body,'start_time':'12:15','end_time':'12:45'},expected=409)
            req('PUT',f'/{kind}/{other}/{rid}',decision,expected=404)
            req('PUT',path,decision,expected=403)
            original=workflows.audit
            try:
                def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
                workflows.audit=fail;req('PUT',path,decision,h=b,expected=500)
            finally:workflows.audit=original
            assert req('GET',p)[0]['review_status']=='Pending'
            req('PUT',path,decision,h=b);req('PUT',path,decision,h=b,expected=409)
            assert req('GET',p)[0]['review_status']=='Approved'
        with main.db() as c:
            assert c.execute('SELECT shift_id FROM shift_assignments WHERE id=?',(assignment,)).fetchone()['shift_id']==s1
            assert c.execute('SELECT check_in FROM attendance WHERE id=?',(aid,)).fetchone()['check_in']=='09:00'
            assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'phase31.%'").fetchone()['n']==2
        print('PASS: break evidence, ownership, overlap prevention, approval, rollback and unchanged attendance')
