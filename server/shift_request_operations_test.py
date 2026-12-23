"""Isolated SQLite or disposable MySQL; never use existing HR data."""
import os,re,tempfile
from datetime import date, timedelta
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
    import main,shift_request_operations as w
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
        base='/api/shift-operations'
        day=(date.today()+timedelta(days=5)).isoformat()
        day2=(date.today()+timedelta(days=6)).isoformat()
        with main.db() as c:
            eid=c.execute("SELECT id FROM employees WHERE code='RP3'").fetchone()['id']
            aid=c.execute("SELECT id FROM employees WHERE code='RP1'").fetchone()['id']
            s1=c.execute("INSERT INTO shifts(name,start_time,end_time,location) VALUES(?,?,?,?)",('QA1','09:00','17:00','Office')).lastrowid
            s2=c.execute("INSERT INTO shifts(name,start_time,end_time,location) VALUES(?,?,?,?)",('QA2','10:00','18:00','Office')).lastrowid
            s3=c.execute("INSERT INTO shifts(name,start_time,end_time,location) VALUES(?,?,?,?)",('QA3','11:00','19:00','Office')).lastrowid
            for emp,d in [(eid,day),(eid,day2),(aid,day)]:c.execute('INSERT INTO shift_assignments(employee_id,shift_id,work_day) VALUES(?,?,?)',(emp,s1,d))
        req('GET','/changes',headers={},status=401);req('GET','/publications',headers=e,status=403)
        payload={'effective_on':day,'requested_shift_id':s2,'reason':'Change for QA'}
        req('POST','/changes',{**payload,'effective_on':date.today().isoformat()},headers=e,status=422)
        req('POST','/changes',{**payload,'requested_shift_id':s1},headers=e,status=422)
        req('POST','/changes',{**payload,'employee_id':aid},headers=e,status=422)
        rid=req('POST','/changes',payload,headers=e,status=201)['id']
        req('POST','/changes',payload,headers=e,status=409)
        adminrid=req('POST','/changes',payload,status=201)['id']
        assert [r['id'] for r in req('GET','/changes',headers=e)]==[rid]
        act={'status':'Approved','note':'Independent approval'}
        req('PATCH','/changes/'+str(adminrid),act,status=403)
        req('PATCH','/changes/'+str(rid),act,headers=e,status=403)
        req('PATCH','/changes/'+str(rid),{'status':'Cancelled','note':'Not mine'},status=403)
        original=w.audit
        try:
            def fail(*a,**kw):raise RuntimeError('Synthetic audit failure')
            w.audit=fail;req('PATCH','/changes/'+str(rid),act,status=500)
        finally:w.audit=original
        with main.db() as c:assert c.execute('SELECT shift_id FROM shift_assignments WHERE employee_id=? AND work_day=?',(eid,day)).fetchone()['shift_id']==s1
        assert req('GET','/changes',headers=e)[0]['status']=='Pending'
        req('PATCH','/changes/'+str(rid),act);req('PATCH','/changes/'+str(rid),act,status=409)
        with main.db() as c:assert c.execute('SELECT shift_id FROM shift_assignments WHERE employee_id=? AND work_day=?',(eid,day)).fetchone()['shift_id']==s2
        stale=req('POST','/changes',{**payload,'effective_on':day2},headers=e,status=201)['id']
        with main.db() as c:c.execute('UPDATE shift_assignments SET shift_id=? WHERE employee_id=? AND work_day=?',(s3,eid,day2))
        req('PATCH','/changes/'+str(stale),act,status=409)
        req('PATCH','/changes/'+str(stale),{'status':'Cancelled','note':'Roster changed'},headers=e)
        blocked=req('POST','/changes',{**payload,'effective_on':day2},headers=e,status=201)['id']
        with main.db() as c:c.execute('INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at) VALUES(?,?,?,?,?,?,?,?)',(eid,day2,day2,'Annual','Synthetic leave',1,'Approved','2026-01-01'))
        req('PATCH','/changes/'+str(blocked),act,status=409)
        req('PATCH','/changes/'+str(blocked),{'status':'Rejected','note':'Approved leave conflict'})
        with main.db() as c:assert c.execute('SELECT shift_id FROM shift_assignments WHERE employee_id=? AND work_day=?',(eid,day2)).fetchone()['shift_id']==s3
        pub={'shift_id':s2,'roster_day':day,'location_code':'Office'}
        req('POST','/publications',pub,headers=e,status=403)
        req('POST','/publications',{**pub,'shift_id':s3},status=409)
        pid=req('POST','/publications',pub,status=201)['id'];req('POST','/publications',pub,status=409)
        decision={'status':'Published','note':'Independent publication marker'}
        req('PATCH','/publications/'+str(pid),decision,status=403)
        req('PATCH','/publications/'+str(pid),decision,headers=other)
        req('PATCH','/publications/'+str(pid),decision,headers=other,status=409)
        assert req('GET','/publications')[0]['publication_status']=='Published'
        base='/api'
        req('PUT','/shifts/'+str(s3),{'name':'Changed','start_time':'11:00','end_time':'19:00','location':'Office'},status=409)
        req('DELETE','/shifts/'+str(s3),{'reason':'QA deletion test','confirm':'DELETE'},status=409)
        print('PASS: Phase 40 shift ownership, independent approval, actual roster update, stale request, rollback, publication markers')
