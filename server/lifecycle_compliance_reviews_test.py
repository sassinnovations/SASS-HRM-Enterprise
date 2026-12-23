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
    import main, lifecycle_compliance_reviews as workflows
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
        with main.db() as c:
            c.execute("INSERT INTO leave_entitlements(leave_type,days,updated_at,active) VALUES('QA leave',24,'2026-01-01',1)")
        cases=[
            ('leave-encashment',{'leave_category':'QA leave','days_requested':'2.50','calculation_period':'2026-12'},{'request_status':'Approved'}),
            ('leave-adjustments',{'leave_category':'QA leave','effective_date':'2026-12-01','delta_days':'-1.25','reason':'Synthetic correction'},{'status':'approved'}),
        ]
        for kind,body,decision in cases:
            p=f'/{kind}/{eid}'
            req('GET',p,h={},expected=401);req('GET',p,h=e,expected=403);req('POST',p,body,h=e,expected=403)
            if kind=='personnel-actions':
                with ThreadPoolExecutor(max_workers=2) as ex: results=list(ex.map(lambda h:client.post(base+p,headers=h,json=body),(a,b)))
                assert sorted(r.status_code for r in results)==[201,409],[(r.status_code,r.text) for r in results]
                rid=req('GET',p)[0]['id']
            else:rid=req('POST',p,body,expected=201)['id']
            req('POST',p,body,expected=409)
            req('PUT',f'/{kind}/{other}/{rid}',decision,expected=404)
            req('PUT',p+'/'+str(rid),decision,h=e,expected=403)
            req('PUT',p+'/'+str(rid),decision);req('PUT',p+'/'+str(rid),decision,expected=409)
            assert all(req('GET',p)[0][k]==v for k,v in decision.items())
        for val in ['0','-2','367','1.111']:
            req('POST',f'/leave-encashment/{eid}',{**cases[0][1],'days_requested':val},expected=422)
        for val in ['0','-367','1.111']:
            req('POST',f'/leave-adjustments/{eid}',{**cases[1][1],'delta_days':val},expected=422)
        req('POST',f'/leave-encashment/{eid}',{**cases[0][1],'leave_category':'Does not exist'},expected=422)
        p=f'/leave-adjustments/{eid}';rid=req('POST',p,{**cases[1][1],'effective_date':'2026-12-02'},expected=201)['id']
        with main.db() as c:c.execute("UPDATE leave_entitlements SET active=0 WHERE leave_type='QA leave'")
        req('PUT',p+'/'+str(rid),{'status':'approved'},expected=422);req('PUT',p+'/'+str(rid),{'status':'rejected'})
        with main.db() as c:
            assert c.execute('SELECT designation FROM employees WHERE id=?',(eid,)).fetchone()['designation']=='QA'
            assert c.execute("SELECT days FROM leave_entitlements WHERE leave_type='QA leave'").fetchone()['days']==24
            assert not c.execute('SELECT id FROM leave_requests WHERE employee_id=?',(eid,)).fetchone()
            assert not c.execute('SELECT id FROM payslips WHERE employee_id=?',(eid,)).fetchone()
            assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'review.%'").fetchone()['n']==6
            c.execute('UPDATE employees SET account_deleted_at=? WHERE id=?',('2026-01-03',eid))
        for kind,_,_ in cases:req('GET',f'/{kind}/{eid}',expected=404)
        print('PASS: leave encashment and adjustment reviews, validation, final states, unchanged core entitlements')
