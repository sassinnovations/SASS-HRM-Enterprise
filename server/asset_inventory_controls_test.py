"""Isolated Phase 33 review workflows; never run against an existing database."""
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
    import main,asset_inventory_controls as workflows
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={}
        with main.db() as c:
            for code,role in [('AICA','admin'),('AICB','admin'),('AICE','employee'),('AICF','employee'),('AICO','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('SyntheticPersonnel123!'))).lastrowid
            eid=ids['AICE']
            aid=c.execute('INSERT INTO assets(employee_id,asset_name,serial_number,status,assigned_at) VALUES(?,?,?,?,?)',(eid,'Test laptop','PH33-001','Assigned','2026-01-01')).lastrowid
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPersonnel123!'})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e,_,_=map(login,ids);base='/api/asset-inventory'
        def req(method,path,body=None,h=a,expected=200):
            r=client.request(method,base+path,headers=h,json=body);assert r.status_code==expected,(method,path,r.status_code,r.text);return r.json() if expected!=500 else None
        assert req('GET','/assets?search=PH33')[0]['id']==aid
        req('GET','/assets',h={},expected=401);req('GET','/sessions',h=e,expected=403)
        body={'session_label':'Office count','location_code':'HQ'}
        req('POST','/sessions',body,h=e,expected=403)
        sid=req('POST','/sessions',body,expected=201)['id'];p=f'/sessions/{sid}'
        req('PUT',p,{'session_status':'Confirmed'},h=b,expected=409)
        obs={'asset_id':aid,'observed_condition':'Unverified','observed_location':'HQ','variance_reason':'Pending verification'}
        req('POST',p+'/items',{**obs,'asset_id':999999},expected=422)
        req('POST',p+'/items',{**obs,'variance_reason':''},expected=422)
        rid=req('POST',p+'/items',obs,expected=201)['id'];req('POST',p+'/items',obs,expected=409)
        req('PUT',p,{'session_status':'Confirmed'},h=b,expected=409)
        req('PUT',p+'/items/'+str(rid),{**obs,'asset_id':aid+1},expected=422)
        req('PUT',p+'/items/'+str(rid),{**obs,'observed_condition':'Good','variance_reason':''})
        req('PUT',p,{'session_status':'Confirmed'},expected=403)
        original=workflows.audit
        try:
            def fail(*args,**kwargs):raise RuntimeError('Synthetic audit failure')
            workflows.audit=fail;req('PUT',p,{'session_status':'Confirmed'},h=b,expected=500)
        finally:workflows.audit=original
        assert req('GET','/sessions')[0]['session_status']=='Draft'
        req('PUT',p,{'session_status':'Confirmed'},h=b)
        req('PUT',p+'/items/'+str(rid),obs,expected=409)
        assert req('GET',p+'/items')[0]['observed_condition']=='Good'
        body={'asset_id':aid,'disposal_reason_code':'Obsolete'}
        req('POST','/disposals',body,h=e,expected=403)
        rid=req('POST','/disposals',body,expected=201)['id'];req('POST','/disposals',body,expected=409)
        p='/disposals/'+str(rid);req('PUT',p,{'request_status':'Approved'},expected=403)
        req('PUT',p,{'request_status':'Approved'},h=b);req('PUT',p,{'request_status':'Cancelled'},h=b,expected=409)
        assert req('GET','/disposals')[0]['request_status']=='Approved'
        with main.db() as c:
            assert c.execute('SELECT status FROM assets WHERE id=?',(aid,)).fetchone()['status']=='Assigned'
            assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'phase33.%'").fetchone()['n']==6
        print('PASS: Phase 33 asset stocktake, observations, disposal, permissions, validation, rollback and unchanged asset status')
