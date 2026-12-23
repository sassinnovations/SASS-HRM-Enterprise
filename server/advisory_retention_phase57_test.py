"""Advisory record workflows on synthetic SQLite. Never touches a deployment DB."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

assert not Path(__file__).with_name('.env').exists()
with TemporaryDirectory(prefix='retention-phase57-') as directory:
    os.environ.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',AI_COPILOT_GENERATION='0',
                      DATABASE_PATH=str(Path(directory)/'retention.sqlite'),
                      JWT_SECRET='only-for-phase57-isolated-testing-0000-not-real')
    import main
    import import_privacy_controls as holds_api
    with TestClient(main.app,raise_server_exceptions=False) as client:
        password='Temporary-Advisory-QA!987'
        with main.db() as c:
            ids={}
            hashed=main.hash_password(password)
            for name,role in [('owner','admin'),('reviewer','admin'),('employee','employee'),('manager','manager')]:
                ids[name]=c.execute("""INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash)
                    VALUES(?,?,?,?,?,?,?,?,?)""",(name.upper(),name,name+'@test.invalid',role,'QA','QA','QA','2020-01-01',hashed)).lastrowid
            candidate=c.execute("INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES('Synthetic','QA','Applied','Test','2026-01-01')").lastrowid
        def login(name):
            r=client.post('/api/auth/login',json={'email':name+'@test.invalid','password':password})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        owner,peer,employee,manager=map(login,('owner','reviewer','employee','manager'))
        def req(method,path,body=None,h=owner,status=200,params=None):
            r=client.request(method,'/api'+path,json=body,headers=h,params=params)
            assert r.status_code==status,(method,path,r.status_code,r.text)
            return None if status==500 else r.json()
        rules='/governance-controls/retention'; holds='/import-privacy-controls/holds'
        for limited in (employee,manager):
            for resource in (rules,rules+'-view',holds,holds+'-view',holds+'-overview'):
                req('GET',resource,h=limited,status=403)
        rule={'resource_type':'candidate_records','retention_days':365,'enabled':True,'legal_hold':True,'description':'Synthetic 100% complete'}
        k=req('POST',rules,rule,status=201)['id']; rpath=rules+'/'+str(k)
        rid_no_flag=req('POST',rules,{**rule,'resource_type':'employee_records','legal_hold':False},status=201)['id']
        req('POST',rules,rule,status=409)
        assert req('GET',rules,params={'state':'hold','search':'%'})[0]['id']==k
        assert req('GET',rules,params={'state':'disabled'})==[]
        rev=req('GET',rules,params={'resource':'candidate_records'})[0]['updated_at']
        change={**rule,'enabled':False,'retention_days':730,'expected_updated_at':rev}
        req('PATCH',rpath,{**change,'legal_hold':False},status=409)
        req('PATCH',rpath,change,h=peer);req('PATCH',rpath,change,status=409)
        entry=req('GET',rules,params={'state':'disabled'})[0]
        assert entry['legal_hold'] and entry['reviewer_name']=='reviewer'
        assert req('GET',rpath+'/history')[0]['changed_fields']=='Retention days, Advisory status'
        req('DELETE',rpath,status=405)
        rprefs=rules+'-view'; init=req('GET',rprefs); saved={**init,'state':'hold','page_size':10}
        assert req('PUT',rprefs,{'settings':saved,'expected':init})==saved
        assert req('GET',rprefs,h=peer)==init
        req('PUT',rprefs,{'settings':saved,'expected':init},status=409)
        assert req('PUT',rprefs,{'settings':init,'expected':saved})==init

        original={'resource_type':'employee_records','resource_id':ids['employee'],'reason':'Synthetic review 100% ready'}
        rid=req('POST',holds,original,status=201)['id']; path=holds+'/'+str(rid)
        other=req('POST',holds,{'resource_type':'candidate_records','resource_id':candidate,'reason':'Synthetic candidate review'},status=201)['id']
        req('POST',holds,original,status=409)
        req('POST',holds,{**original,'resource_id':999999},status=404)
        req('GET',path,h=employee,status=403);req('GET',path+'/history',h=manager,status=403)
        initial={'status':'Approved','note':'Independent advisory decision only','expected':original}
        req('PATCH',path,initial,status=403)
        req('PATCH',path,{**initial,'status':'Cancelled'},h=peer,status=403)
        req('PATCH',path,{'status':'Approved','note':'No current request context'},h=peer,status=422)
        req('PUT',path,{'reason':'Edited by another person','expected':original},h=peer,status=403)
        edit='Synthetic review 100% ready after correction'
        req('PUT',path,{'reason':edit,'expected':original})
        req('PUT',path,{'reason':edit,'expected':original},status=409)
        req('PATCH',path,initial,h=peer,status=409)
        assert [r['id'] for r in req('GET',holds,params={'search':'%'})]==[rid]
        assert req('GET',holds,params={'search':'#'+str(other)})[0]['id']==other
        assert len(req('GET',holds,params={'queue':'mine'}))==2
        assert not req('GET',holds,params={'queue':'review'})
        assert req('GET',holds+'-overview',h=peer)['ready_for_review']==2
        assert [r['id'] for r in req('GET',holds,h=peer,params={'queue':'review','sort':'oldest','limit':1})]==[rid,other]
        hprefs=holds+'-view'; hinit=req('GET',hprefs)
        updated={**hinit,'queue':'review','status':'Pending','resource':'employee_records','page_size':10}
        assert req('PUT',hprefs,{'settings':updated,'expected':hinit},h=peer)==updated
        assert req('GET',hprefs,h=login('reviewer'))==updated and req('GET',hprefs)==hinit
        req('PUT',hprefs,{'settings':updated,'expected':hinit},h=peer,status=409)
        assert req('PUT',hprefs,{'settings':hinit,'expected':updated},h=peer)==hinit
        with main.db() as c:
            inventory={table:[tuple(r) for r in c.execute(f'SELECT * FROM {table} ORDER BY id').fetchall()] for table in
                       ('employees','candidates','data_retention_rules','employee_data_export_requests')}
        expected={**original,'reason':edit}; decision={**initial,'expected':expected}
        previous=holds_api.audit
        try:
            def fail(*_args,**_kwargs):raise RuntimeError('Synthetic audit failure')
            holds_api.audit=fail
            req('PATCH',path,decision,h=peer,status=500)
        finally:holds_api.audit=previous
        assert req('GET',path)['status']=='Pending'
        req('PATCH',path,decision,h=peer)
        req('PATCH',path,decision,h=peer,status=409)
        req('PUT',path,{'reason':edit,'expected':expected},status=409)
        assert req('GET',path)['status']=='Approved'
        events=req('GET',path+'/history')
        assert [e['action'] for e in events]==['phase38.hold.approved','phase57.hold.edited','phase38.hold.requested'] and events[0]['decision_note']==decision['note']
        second_path=holds+'/'+str(other)
        second=req('GET',second_path)
        req('PATCH',second_path,{'status':'Cancelled','note':'No longer needed',
              'expected':{k:second[k] for k in ('resource_type','resource_id','reason')}})
        assert req('GET',holds,params={'status':'Cancelled'})[0]['id']==other
        req('DELETE',path,status=405)
        with main.db() as c:
            for table,rows in inventory.items():
                assert [tuple(r) for r in c.execute(f'SELECT * FROM {table} ORDER BY id').fetchall()]==rows,table
            assert not c.execute('SELECT legal_hold FROM data_retention_rules WHERE id=?',(rid_no_flag,)).fetchone()['legal_hold']
    print('PASS: advisory rules, locked hold flags, independent stale-safe hold reviews, personal settings, audit history and rollback. Employee, candidate, retention-rule and export rows unchanged by hold decisions.')
