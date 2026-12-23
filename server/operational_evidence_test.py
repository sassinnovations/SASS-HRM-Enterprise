"""Phase 26 isolated operational evidence regression."""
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
    import main,operational_evidence as workflows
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
        with main.db() as c:
            asset=c.execute('INSERT INTO assets(employee_id,asset_name,serial_number,status,assigned_at) VALUES(?,?,?,?,?)',(eid,'QA Laptop','QA-SERIAL26','Assigned',str(today))).lastrowid
            expense=c.execute('INSERT INTO expenses(employee_id,title,amount,currency,category,status,created_at) VALUES(?,?,?,?,?,?,?)',(eid,'QA Expense',100,'INR','Travel','Pending',workflows.now())).lastrowid
            exitid=c.execute('INSERT INTO offboarding(employee_id,last_working_day,reason,status,created_at) VALUES(?,?,?,?,?)',(eid,str(today),'Synthetic','Approved',workflows.now())).lastrowid
        for kind,record in [('asset',asset),('expense',expense)]:
            assert [r['id'] for r in req('GET',f'/{kind}-review-parents/{eid}')]==[record]
            assert req('GET',f'/{kind}-review-parents/{other}')==[]
            req('GET',f'/{kind}-review-parents/{eid}',h=e,expected=403)
        cases=[
          ('asset-custody',{'asset_id':asset},{'acknowledgement_status':'Acknowledged','acknowledgement_reference':'QA-CUSTODY'},'acknowledgement_status'),
          ('asset-return-confirmations',{'asset_id':asset},{'return_status':'Confirmed','returned_on':str(today),'confirmation_note':'QA physical return'},'return_status'),
          ('expense-receipts',{'expense_id':expense,'receipt_reference':'QA-RECEIPT'},{'verification_status':'Verified'},'verification_status'),
          ('exit-clearance',{'clearance_type':'IT equipment'},{'clearance_status':'Completed','evidence_reference':'QA-CLEARANCE'},'clearance_status'),
        ]
        for i,(kind,body,decision,state) in enumerate(cases):
            p=f'/{kind}/{eid}'
            req('GET',p,h={},expected=401);req('GET',p,h=e,expected=403);req('POST',p,body,h=e,expected=403)
            req('POST',f'/{kind}/{other}',body,expected=422)
            if i==0:
                with ThreadPoolExecutor(max_workers=2) as ex:results=list(ex.map(lambda h:client.post(base+p,headers=h,json=body),(a,b)))
                assert sorted(r.status_code for r in results)==[201,409],[(r.status_code,r.text) for r in results]
                rid=req('GET',p)[0]['id']
                req('PUT',p+'/'+str(rid),{'acknowledgement_status':'Acknowledged'},expected=422)
            else:rid=req('POST',p,body,expected=201)['id']
            req('POST',p,body,expected=409);req('PUT',f'/{kind}/{other}/{rid}',decision,expected=404)
            req('PUT',p+'/'+str(rid),decision,h=e,expected=403)
            if i==1:
                req('PUT',p+'/'+str(rid),decision,expected=409)
                r=client.post(f'/api/assets/{asset}/lifecycle',headers=a,json={'action':'Return','note':'QA return'});assert r.status_code==200,r.text
                req('PUT',p+'/'+str(rid),{**decision,'returned_on':str(today+timedelta(days=1))},expected=422)
            if i==2:
                req('PUT',p+'/'+str(rid),{'verification_status':'Rejected'},expected=422)
            if i==3:
                req('PUT',p+'/'+str(rid),{'clearance_status':'Completed'},expected=422)
            if i==0:
                original=workflows.audit
                try:
                    def fail(*a,**kw):raise RuntimeError('Synthetic audit failure')
                    workflows.audit=fail;req('PUT',p+'/'+str(rid),decision,expected=500)
                finally:workflows.audit=original
                assert req('GET',p)[0][state]=='Pending'
            req('PUT',p+'/'+str(rid),decision);req('PUT',p+'/'+str(rid),decision,expected=409)
            assert req('GET',p)[0][state]==decision[state]
        with main.db() as c:
            assert c.execute('SELECT status FROM assets WHERE id=?',(asset,)).fetchone()['status']=='Returned'
            assert c.execute('SELECT status FROM expenses WHERE id=?',(expense,)).fetchone()['status']=='Pending'
            assert c.execute('SELECT status FROM offboarding WHERE id=?',(exitid,)).fetchone()['status']=='Approved'
            assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'phase26.%'").fetchone()['n']==8
            c.execute('UPDATE employees SET account_deleted_at=? WHERE id=?',('2026-01-03',eid))
        for kind,_,_,_ in cases:req('GET',f'/{kind}/{eid}',expected=404)
        print('PASS: asset custody, return, expense receipt and exit clearance reviews, ownership, audit rollback')
