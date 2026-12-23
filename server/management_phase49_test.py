"""Isolated payroll planning management API regression; never production data."""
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase49-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,payroll_component_management as w
    with TestClient(main.app,raise_server_exceptions=False) as client:
        with main.db() as c:
            ids={}
            for code,role,active in [('P49A','admin',1),('P49E','employee',1),('P49M','manager',1),('P49I','employee',0)]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,?)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('Synthetic49Test123!'),active)).lastrowid
            runs=c.execute('SELECT COUNT(*) AS n FROM pay_runs_v2').fetchone()['n']
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'Synthetic49Test123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        h=login('P49A');emp=login('P49E');mgr=login('P49M')
        base='/compensation/components';url=f'{base}/employees/{ids["P49E"]}/assignments'
        def req(method,path,body=None,headers=h,status=200):
            r=client.request(method,'/api'+path,headers=headers,json=body);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json() if status!=500 else None
        def record(path,rid):return next(r for r in req('GET',path) if r['id']==rid)
        def delete(path,rid,status=200):return req('DELETE',f'{path}/{rid}?confirm=DELETE&expected='+record(path,rid)['expected'],status=status)
        req('GET',base,headers={},status=401);req('GET',base,headers=emp,status=403);req('GET',url,headers=mgr,status=403)
        assert {x['id'] for x in req('GET',base+'/employees?q=P49')}==set(ids.values())
        body={'component_code':'transport','display_name':'Transport allowance','component_kind':'Earning','taxable':True,'active':True}
        cid=req('POST',base,body,status=201)['id'];req('POST',base,{**body,'component_code':'TRANSPORT'},status=409)
        assert [r['id'] for r in req('GET',base+'?q=transport')]==[cid]
        assert record(base,cid)['component_code']=='TRANSPORT'
        edit={**body,'display_name':'Travel allowance','expected':record(base,cid)['expected']};req('PATCH',f'{base}/{cid}',edit);req('PATCH',f'{base}/{cid}',edit,status=409)
        delete(base,cid,status=409)
        a={'component_id':cid,'amount':'1234.56','currency':'INR','effective_from':'2098-01-01','effective_to':'2098-12-31'}
        req('POST',url,{**a,'effective_from':'2000-01-01'},status=422);req('POST',url,{**a,'amount':'1.234'},status=422);req('POST',url,{**a,'amount':'-1'},status=422)
        req('POST',f'{base}/employees/{ids["P49I"]}/assignments',a,status=422)
        aid=req('POST',url,a,status=201)['id'];req('POST',url,{**a,'effective_from':'2098-06-01'},status=409)
        v=record(url,aid);assert v['editable'] and float(v['amount'])==1234.56
        edit_a={**a,'amount':'1500.25','expected':v['expected']};req('PATCH',f'{url}/{aid}',edit_a);req('PATCH',f'{url}/{aid}',edit_a,status=409)
        req('PATCH',f'{base}/employees/{ids["P49M"]}/assignments/{aid}',edit_a,status=404)
        req('PATCH',f'{base}/{cid}',{**body,'display_name':'Cannot rename linked','expected':record(base,cid)['expected']},status=409)
        retired={**body,'display_name':'Travel allowance','active':False,'expected':record(base,cid)['expected']};req('PATCH',f'{base}/{cid}',retired);delete(base,cid,status=409)
        req('POST',url,{**a,'effective_from':'2099-01-01','effective_to':None},status=422)
        delete(url,aid);delete(base,cid)
        c2=req('POST',base,{**body,'component_code':'HIST'},status=201)['id']
        with main.db() as c:
            hist=c.execute('INSERT INTO payroll_employee_components(employee_id,component_id,amount,currency,effective_from,recorded_by) VALUES(?,?,?,?,?,?)',(ids['P49E'],c2,'10.00','INR','2000-01-01',ids['P49A'])).lastrowid
            c3=c.execute('INSERT INTO payroll_component_catalog(component_code,display_name,component_kind,active) VALUES(?,?,?,0)',('TOTAL','Prior totals','Earning')).lastrowid
            c.execute('INSERT INTO payroll_run_component_totals(component_id,currency_code,total_amount,employee_count) VALUES(?,?,?,?)',(c3,'INR','100.00',1))
        assert not record(url,hist)['editable'];delete(url,hist,status=409);delete(base,c3,status=409)
        def fail(*args,**kwargs):raise RuntimeError('synthetic audit failure')
        original=w.audit
        try:
            w.audit=fail;req('POST',base,{**body,'component_code':'ROLLBACK'},status=500)
        finally:w.audit=original
        assert req('GET',base+'?q=ROLLBACK')==[]
        with main.db() as c:assert c.execute('SELECT COUNT(*) AS n FROM pay_runs_v2').fetchone()['n']==runs
        print('PASS: payroll planning catalog and assignment CRUD, search, permissions, future dates, overlap, stale edits, historical protection, linked totals, audit rollback and unchanged pay runs')
