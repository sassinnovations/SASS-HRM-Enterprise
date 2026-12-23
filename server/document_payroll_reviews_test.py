"""Isolated Phase 29 review workflows; never run against an existing database."""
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
    import main,document_payroll_reviews as workflows
    from leave_rules import leave_today
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={}
        with main.db() as c:
            for code,role in [('LRVA','admin'),('LRVB','admin'),('LRVE','employee'),('LRVO','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('SyntheticPersonnel123!'))).lastrowid
            eid=ids['LRVE']; other=ids['LRVO']; today=leave_today(c)
            pid=c.execute('INSERT INTO payslips(employee_id,month,gross,deductions) VALUES(?,?,?,?)',(eid,'2026-11',50000,1000)).lastrowid
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e,o=map(login,ids);base='/api/personnel-reviews'
        def req(method,path,body=None,h=a,expected=200):
            r=client.request(method,base+path,headers=h,json=body);assert r.status_code==expected,(method,path,r.status_code,r.text);return r.json() if expected!=500 else None
        cases=[('consent-evidence',{'case_category':'HR service case','consent_status':'Granted','policy_version':'v1','evidence_reference':'TEST-CONSENT'})]
        for kind,body in cases:
            p=f'/{kind}/{eid}'
            req('GET',p,h={},expected=401);req('GET',p,h=e,expected=403);req('POST',p,body,h=e,expected=403)
            if kind!='consent-evidence':req('POST',f'/{kind}/{other}',body,expected=422)
            record=req('POST',p,body,expected=201)['id']; path=p+'/'+str(record)
            req('POST',p,body,expected=409)
            if kind=='payslip-disputes':
                req('PUT',path,{'dispute_status':'resolved'},expected=409)
                req('PUT',path,{'dispute_status':'under_review'})
                req('PUT',f'/{kind}/{other}/{record}',{'dispute_status':'resolved'},expected=404)
                original=workflows.audit
                try:
                    def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
                    workflows.audit=fail;req('PUT',path,{'dispute_status':'resolved'},expected=500)
                finally:workflows.audit=original
                assert req('GET',p)[0]['dispute_status']=='under_review'
                req('PUT',path,{'dispute_status':'resolved'},h=b);req('PUT',path,{'dispute_status':'withdrawn'},expected=409)
            elif kind=='authorization-evidence':
                with main.db() as c:c.execute('UPDATE employee_work_authorization_documents SET expires_on=? WHERE id=?',(str(today-timedelta(days=1)),record))
                req('PUT',path,{'verification_status':'Verified'},expected=409)
                with main.db() as c:c.execute('UPDATE employee_work_authorization_documents SET expires_on=? WHERE id=?',(str(today+timedelta(days=1)),record))
                req('PUT',path,{'verification_status':'Verified'},h=b);req('PUT',path,{'verification_status':'Rejected'},expected=409)
            else:
                req('PUT',path,body,expected=404)
                req('POST',p,{**body,'consent_status':'Withdrawn','evidence_reference':'TEST-WITHDRAWAL'},expected=201)
                assert len(req('GET',p))==2
        with main.db() as c:
            assert c.execute('SELECT gross FROM payslips WHERE id=?',(pid,)).fetchone()['gross']==50000
            assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'phase29.%'").fetchone()['n']==2
        print('PASS: append-only consent, role isolation, validation and unchanged payslip')
