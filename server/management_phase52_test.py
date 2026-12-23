"""Isolated integration evidence management API regression; never production data."""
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase52-test-0123456789abcdef0123456789',AI_COPILOT_GENERATION='0')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,integration_operations as w
    with TestClient(main.app,raise_server_exceptions=False) as client:
        with main.db() as c:
            ids={}
            for code,role,active in [('P50A','admin',1),('P50E','employee',1),('P50M','manager',1),('P50B','admin',1),('P50I','employee',0)]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,?)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','Office','2026-01-01',main.hash_password('Synthetic50Test123!'),active)).lastrowid
            runs=c.execute('SELECT COUNT(*) AS n FROM pay_runs_v2').fetchone()['n']
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'Synthetic50Test123!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        h=login('P50A');emp=login('P50E');mgr=login('P50M')
        other=login('P50B')
        def req(method,path,body=None,headers=h,status=200):
            r=client.request(method,'/api'+path,headers=headers,json=body);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json() if status!=500 else None
        base='/integration-operations'; health=base+'/health'; runs=base+'/runs'
        def row(path,rid):return next(v for v in req('GET',path) if v['id']==rid)
        def delete(path,rid,headers=h,status=200):return req('DELETE',f'{path}/{rid}?confirm=DELETE&expected='+row(path,rid)['expected'],headers=headers,status=status)
        for path in (health,runs):
            req('GET',path,headers={},status=401);req('GET',path,headers=emp,status=403);req('GET',path,headers=mgr,status=403)
        b={'connector_code':'QA-HRM','result_status':'Healthy','response_time_ms':15}
        req('POST',health,{**b,'failure_code':'TIMEOUT'},status=422)
        rid=req('POST',health,b,status=201)['id'];assert row(health,rid)['response_time_ms']==15
        assert [v['id'] for v in req('GET',health+'?q=QA-HRM')]==[rid]
        edit={**b,'result_status':'Failed','failure_code':'TIMEOUT','expected':row(health,rid)['expected']}
        req('PATCH',f'{health}/{rid}',edit,headers=other,status=403);req('PATCH',f'{health}/{rid}',edit);req('PATCH',f'{health}/{rid}',edit,status=409)
        token=row(health,rid)['expected'];req('POST',f'{health}/{rid}/review',{'expected':token},status=403)
        req('POST',f'{health}/{rid}/review',{'expected':token},headers=other);delete(health,rid,status=409)
        temp=req('POST',health,b,status=201)['id'];delete(health,temp,headers=other,status=403);delete(health,temp)
        batch={'integration_key':'QA-SYNC','direction':'Import','entity_type':'Employees','processed_count':2}
        bid=req('POST',runs,batch,status=201)['id']; ep=f'{runs}/{bid}/errors'
        req('GET',ep,headers=emp,status=403)
        item={'source_reference_hash':'a'*64,'error_code':'VALIDATION','error_summary':'Validation failed','retryable':False}
        req('POST',ep,item,headers=other,status=403)
        eid=req('POST',ep,item,status=201)['id'];req('POST',ep,item,status=409)
        assert row(runs,bid)['error_count']==1
        req('PATCH',f'{runs}/{bid}',{**batch,'processed_count':0,'expected':row(runs,bid)['expected']},status=422)
        req('PATCH',f'{runs}/{bid}',{**batch,'integration_key':'OTHER','expected':row(runs,bid)['expected']},status=409)
        delete(runs,bid,status=409)
        update={**item,'retryable':True,'expected':row(ep,eid)['expected']};req('PATCH',f'{ep}/{eid}',update);req('PATCH',f'{ep}/{eid}',update,status=409)
        second=req('POST',ep,{**item,'source_reference_hash':'b'*64},status=201)['id']
        req('POST',ep,{**item,'source_reference_hash':'c'*64},status=422)
        delete(ep,second);assert row(runs,bid)['error_count']==1
        original=w.audit
        def fail(*a,**kw):raise RuntimeError('synthetic audit failure')
        try:
            w.audit=fail;req('POST',ep,{**item,'source_reference_hash':'d'*64},status=500)
        finally:w.audit=original
        assert row(runs,bid)['error_count']==1 and len(req('GET',ep))==1
        req('PATCH',f'{runs}/{bid}',{**batch,'processed_count':3,'expected':row(runs,bid)['expected']})
        final={'status':'Completed','expected':row(runs,bid)['expected']}
        req('POST',f'{runs}/{bid}/finish',final,headers=other,status=403);req('POST',f'{runs}/{bid}/finish',final)
        assert row(runs,bid)['status']=='Completed';req('POST',ep,{**item,'source_reference_hash':'e'*64},status=409);delete(ep,eid,status=409);delete(runs,bid,status=409)
        draft=req('POST',runs,batch,status=201)['id'];delete(runs,draft)
        print('PASS: connector observation CRUD and independent review, batch and error CRUD, search, ownership, counts, finalization, rollback')
