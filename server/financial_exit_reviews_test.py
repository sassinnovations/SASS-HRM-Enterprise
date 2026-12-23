"""Phase 25 isolated financial and exit workflow regression."""
import os,re,tempfile
from pathlib import Path
from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-operational-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,financial_exit_reviews as workflows
    from leave_rules import leave_today
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={}
        with main.db() as c:
            for code,role in [('OPRA','admin'),('OPRB','admin'),('OPRE','employee'),('OPRO','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA Old','Office','2026-01-01',main.hash_password('SyntheticPersonnel123!'))).lastrowid
            old=c.execute('INSERT INTO departments(name,location) VALUES(?,?)',('QA Old','Office')).lastrowid
            new=c.execute('INSERT INTO departments(name,location) VALUES(?,?)',('QA New','Office')).lastrowid
            today=leave_today(c)
            eid=ids['OPRE'];other=ids['OPRO']
            lid=c.execute('INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at) VALUES(?,?,?,?,?,?,?,?)',(eid,str(today),str(today),'QA Leave','Synthetic',1,'Pending',workflows.now())).lastrowid
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e,o=map(login,ids);base='/api/personnel-reviews'
        def req(method,path,body=None,h=a,expected=200):
            r=client.request(method,base+path,headers=h,json=body);assert r.status_code==expected,(method,path,r.status_code,r.text);return r.json() if expected!=500 else None
        import json
        with main.db() as c:
            run=c.execute("INSERT INTO pay_runs_v2(month,status,created_by,created_at) VALUES(?,?,?,?)",('2026-01','Published',ids['OPRA'],workflows.now())).lastrowid
            draft=c.execute("INSERT INTO pay_runs_v2(month,status,created_by,created_at) VALUES(?,?,?,?)",('2026-02','Draft',ids['OPRA'],workflows.now())).lastrowid
            snap=json.dumps({'currency':'INR','net':1000})
            for r in (run,draft):c.execute('INSERT INTO pay_items_v2(run_id,employee_id,data_json) VALUES(?,?,?)',(r,eid,snap))
            exitid=c.execute('INSERT INTO offboarding(employee_id,last_working_day,reason,status,created_at) VALUES(?,?,?,?,?)',(eid,str(today),'Synthetic','Approved',workflows.now())).lastrowid
            c.execute("INSERT INTO leave_entitlements(leave_type,days,updated_at,active) VALUES('QA Review Leave',24,'2026-01-01',1)")
        cases=[
          ('leave-reconciliations',{'leave_category':'QA Review Leave','reconciliation_on':str(today),'previously_reported_days':'12.50','corrected_days':'11.25','explanation':'Synthetic'},{'status':'Approved'}),
        ]
        for i,(kind,body,decision) in enumerate(cases):
            p=f'/{kind}/{eid}'
            req('GET',p,h={},expected=401);req('GET',p,h=e,expected=403);req('POST',p,body,h=e,expected=403)
            rid=req('POST',p,body,expected=201)['id']
            req('POST',p,body,expected=409);req('PUT',f'/{kind}/{other}/{rid}',decision,expected=404)
            req('PUT',p+'/'+str(rid),decision,h=e,expected=403)
            req('PUT',p+'/'+str(rid),decision);req('PUT',p+'/'+str(rid),decision,expected=409)
            assert all(req('GET',p)[0][k]==v for k,v in decision.items())
        p=f'/leave-reconciliations/{eid}';body=cases[0][1]
        req('POST',p,{**body,'corrected_days':'400'},expected=422);req('POST',p,{**body,'corrected_days':'12.50'},expected=422)
        with main.db() as c:
            assert c.execute('SELECT data_json FROM pay_items_v2 WHERE run_id=?',(run,)).fetchone()['data_json']==snap
            assert c.execute("SELECT days FROM leave_entitlements WHERE leave_type='QA Review Leave'").fetchone()['days']==24
            assert c.execute('SELECT status FROM offboarding WHERE id=?',(exitid,)).fetchone()['status']=='Approved'
            assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'phase25.%'").fetchone()['n']==2
            c.execute('UPDATE employees SET account_deleted_at=? WHERE id=?',('2026-01-03',eid))
        for kind,_,_ in cases:req('GET',f'/{kind}/{eid}',expected=404)
        print('PASS: leave reconciliation, HR scope, validation, audit and unchanged core payroll and leave records')
