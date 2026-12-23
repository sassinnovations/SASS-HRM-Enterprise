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
    import main, payroll_attendance_reviews as workflows
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={}
        with main.db() as c:
            for code,role in [('PRA','admin'),('PRB','admin'),('PRE','employee'),('PRO','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('SyntheticPersonnel123!'))).lastrowid
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e,o=map(login,ids); eid=ids['PRE']; other=ids['PRO']; base='/api/personnel-reviews'
        def req(method,path,body=None,h=a,expected=200):
            r=client.request(method,base+path,headers=h,json=body);assert r.status_code==expected,(method,path,r.status_code,r.text);return r.json() if expected!=500 else None
        ov=f'/overtime/{eid}'; mp=f'/missing-punch/{eid}'; tx=f'/tax-documents/{eid}'; pf=f'/pf-reviews/{eid}'; esi=f'/esi-reviews/{eid}'
        for p in [ov]:
            req('GET',p,h={},expected=401);req('GET',p,h=e,expected=403);req('POST',p,{},h=e,expected=403)
        ot={'work_day':'2025-01-02','minutes_requested':120,'reason':'Synthetic review'}
        req('POST',ov,{**ot,'minutes_requested':1441},expected=422)
        req('POST',ov,{**ot,'work_day':'9999-01-01'},expected=422)
        req('POST',ov,{**ot,'work_day':'0001-01-01'},expected=422)
        with ThreadPoolExecutor(max_workers=2) as ex: results=list(ex.map(lambda h:client.post(base+ov,headers=h,json=ot),(a,b)))
        assert sorted(r.status_code for r in results)==[201,409],[(r.status_code,r.text) for r in results]
        oid=req('GET',ov)[0]['id']; decision={'status':'Approved','review_note':'Evidence reviewed'}
        req('PUT',f'/overtime/{other}/{oid}',decision,expected=404)
        req('PUT',ov+'/'+str(oid),decision);req('PUT',ov+'/'+str(oid),decision,expected=409)
        assert req('GET',ov)[0]['reviewed_by']==ids['PRA']
        with main.db() as c:
            assert not c.execute('SELECT id FROM attendance WHERE employee_id=?',(eid,)).fetchone()
        original=workflows.audit
        try:
            def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
            workflows.audit=fail
            req('POST',ov,{**ot,'work_day':'2025-01-03'},expected=500)
        finally:workflows.audit=original
        assert len(req('GET',ov))==1
        with main.db() as c:
            assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'review.%'").fetchone()['n']==2
            assert not c.execute('SELECT id FROM payslips WHERE employee_id=?',(eid,)).fetchone()
            c.execute('UPDATE employees SET account_deleted_at=? WHERE id=?',('2026-01-03',eid))
        for p in [ov]:req('GET',p,expected=404)
        print('PASS: overtime review, HR access, duplicate concurrency, date validation, finalized history and rollback')
