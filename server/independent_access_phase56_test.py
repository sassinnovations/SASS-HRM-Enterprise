"""Test Phase 56 on an isolated SQLite database with synthetic records."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

assert not (Path(__file__).resolve().parent/'.env').exists(), 'Use a clean source copy'
with TemporaryDirectory(prefix='access-review-phase56-') as tmp:
    os.environ.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',AI_COPILOT_GENERATION='0',
                      DATABASE_PATH=str(Path(tmp)/'test.sqlite'),
                      JWT_SECRET='phase56-isolated-test-key-aaaaaaaaaaaaaaaa-not-a-production-secret')
    import main
    import governance_controls as w

    with TestClient(main.app,raise_server_exceptions=False) as client:
        password='TestOnly-Phase56-987!Review'
        ids={}
        with main.db() as c:
            hashed=main.hash_password(password)
            for name,role in [('owner','admin'),('reviewer','admin'),('employee','employee'),('manager','manager')]:
                ids[name]=c.execute("""INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash)
                    VALUES(?,?,?,?,?,?,?,?,?)""",(name.upper(),name,name+'@test.invalid',role,'QA','QA','QA','2020-01-01',hashed)).lastrowid
            c.execute('INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES(?,?,?,?,?)',
                      ('Synthetic Candidate','QA','Applied','Test','2026-01-01'))
        def login(name):
            r=client.post('/api/auth/login',json={'email':name+'@test.invalid','password':password})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        owner,other,employee,manager=map(login,('owner','reviewer','employee','manager'))
        base='/api/governance-controls'
        def req(method,path,body=None,h=owner,status=200,params=None):
            r=client.request(method,base+path,json=body,headers=h,params=params)
            assert r.status_code==status,(method,path,r.status_code,r.text)
            return None if status==500 else r.json()
        access='/access';prefs='/access-view'
        for lower in (employee,manager):
            for path in (access,prefs,'/access-overview'):
                req('GET',path,h=lower,status=403)
        orig={'resource_type':'payroll_records','purpose':'Reconcile QA totals 100% sample'}
        aid=req('POST',access,orig,status=201)['id']
        bid=req('POST',access,{'resource_type':'candidate_records','purpose':'Synthetic separate request'},status=201)['id']
        path=access+'/'+str(aid)
        expect={'status':'Approved','note':'Synthetic independent review only','expected':orig}
        req('GET',path+'/history',h=employee,status=403)
        req('GET',path,h=employee,status=403)
        req('GET',access+'/999999/history',status=404)
        req('PATCH',path,expect,status=403)
        req('PATCH',path,{**expect,'status':'Cancelled'},h=other,status=403)
        req('PATCH',path,{'status':'Approved','note':'No current request context'},h=other,status=422)
        req('PUT',path,{**orig,'expected':orig},h=other,status=403)
        req('PUT',path,{**orig,'resource_type':'candidate_records','expected':orig},status=409)
        revised={**orig,'purpose':'Reconcile QA totals 100% sample after correction'}
        req('PUT',path,{**revised,'expected':orig})
        req('PUT',path,{**revised,'expected':orig},status=409)
        req('PATCH',path,expect,h=other,status=409)
        assert [r['id'] for r in req('GET',access,params={'search':'%'})]==[aid]
        assert req('GET',access,params={'search':'#'+str(bid)})[0]['id']==bid
        assert len(req('GET',access,params={'queue':'mine','search':'OWNER'}))==2
        assert not req('GET',access,params={'queue':'review'})
        assert [r['id'] for r in req('GET',access,h=other,params={'queue':'review','sort':'oldest','limit':1})]==[aid,bid]
        assert req('GET',access,h=other,params={'resource':'candidate_records'})[0]['id']==bid
        assert req('GET','/access-overview')['my_pending']==2
        assert req('GET','/access-overview',h=other)['ready_for_review']==2
        defaults=req('GET',prefs)
        view={**defaults,'queue':'review','status':'Pending','sort':'oldest','page_size':10,'resource':'payroll_records'}
        assert req('PUT',prefs,{'expected':defaults,'settings':view},h=other)==view
        assert req('GET',prefs,h=login('reviewer'))==view
        assert req('GET',prefs)==defaults
        req('PUT',prefs,{'expected':defaults,'settings':view},h=other,status=409)
        req('PUT',prefs,{'expected':view,'settings':{**view,'page_size':30}},h=other,status=422)
        req('PUT',prefs,{'expected':view,'settings':defaults},h=other)
        with main.db() as c:
            counts_before={t:c.execute(f'SELECT COUNT(*) AS n FROM {t}').fetchone()['n'] for t in
                           ('employees','developer_grants','account_access_tiers','candidates','employee_data_export_requests')}
            roles_before=[tuple(r) for r in c.execute('SELECT id,role,session_version FROM employees ORDER BY id').fetchall()]
            assert not c.execute("SELECT 1 FROM employee_service_view_settings WHERE employee_id=? AND module='independent_access_review'",(ids['reviewer'],)).fetchone()
        original=w.audit
        try:
            def fail(*args,**kwargs):raise RuntimeError('QA audit write failed')
            w.audit=fail
            req('PATCH',path,{**expect,'expected':revised},h=other,status=500)
        finally:
            w.audit=original
        assert req('GET',access,params={'search':'#'+str(aid)})[0]['status']=='Pending'
        req('PATCH',path,{**expect,'expected':revised},h=other)
        req('PATCH',path,{**expect,'expected':revised},h=other,status=409)
        req('PUT',path,{**orig,'expected':revised},status=409)
        assert req('GET',access,params={'status':'Approved'})[0]['reviewer_name']=='reviewer'
        assert req('GET',path)['decision_note']==expect['note']
        history=req('GET',path+'/history')
        assert [event['action'] for event in history]==['phase37.access.approved','phase56.access.edited','phase37.access.created']
        assert history[1]['changed_fields']=='Purpose' and history[0]['changed_fields']==''
        cancelled=req('GET',access,params={'search':'#'+str(bid)})[0]
        req('PATCH',access+'/'+str(bid),{'status':'Cancelled','note':'No longer required',
              'expected':{k:cancelled[k] for k in ('resource_type','purpose')}})
        assert req('GET',access,params={'status':'Cancelled'})[0]['id']==bid
        req('DELETE',path,status=405)
        with main.db() as c:
            for t,n in counts_before.items():
                assert c.execute(f'SELECT COUNT(*) AS n FROM {t}').fetchone()['n']==n,t
            assert [tuple(r) for r in c.execute('SELECT id,role,session_version FROM employees ORDER BY id').fetchall()]==roles_before
        print('PASS: independent decisions, pending requester editing, stale-review protection, role checks, queues, saved views, audit rollback and history; roles, grants, candidate and export records unchanged.')
