"""Isolated Phase 59 checks against synthetic SQLite records only."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient

assert not Path(__file__).with_name('.env').exists(), 'Use a clean staging copy'
with TemporaryDirectory(prefix='phase59-data-quality-') as tmp:
    os.environ.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',AI_COPILOT_GENERATION='0',
                      DATABASE_PATH=str(Path(tmp)/'test.sqlite'),
                      JWT_SECRET='only-phase59-isolated-test-secret-do-not-deploy-123456')
    import main
    import report_quality_workflows as q

    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={};password='Temporary-Phase59-QA-2026!'
        with main.db() as c:
            hashed=main.hash_password(password)
            for name,role,active,deleted in [('owner','admin',1,None),('reviewer','admin',1,None),
                                              ('staff','employee',1,None),('other','employee',1,None),
                                              ('disabled','employee',0,None),('deleted','employee',1,'2026-01-01')]:
                faulty=name in ('staff','disabled','deleted')
                ids[name]=c.execute("""INSERT INTO employees(code,name,email,role,designation,department,location,join_date,
                    password_hash,account_active,account_deleted_at,work_email) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (name.upper(),name,name+'@test.invalid',role,'QA','' if faulty else 'QA','QA','' if faulty else '2026-01-01',
                     hashed,active,deleted,None if faulty else name+'@test.invalid')).lastrowid
        def login(name):
            r=client.post('/api/auth/login',json={'email':name+'@test.invalid','password':password})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        # Authenticate with the complete ordinary account so the deficient seed remains unchanged.
        admin,peer,employee=map(login,('owner','reviewer','other'))
        def req(method,path,body=None,h=admin,status=200,params=None):
            r=client.request(method,'/api'+path,headers=h,json=body,params=params)
            assert r.status_code==status,(method,path,r.status_code,r.text)
            return None if status==500 else r.json()
        with main.db() as c:
            before=[tuple(r) for r in c.execute('SELECT * FROM employees ORDER BY id').fetchall()]
        checks='/report-quality/checks';prefs='/report-quality/check-view'
        req('GET',checks,h=employee,status=403);req('POST',checks+'-batch',h=employee,status=403)
        result=req('POST',checks+'-batch',status=201)
        assert len(result)==3
        assert {r['rule_code'] for r in result}=={'missing_work_email','missing_work_details','missing_join_date'}
        for r in result:
            assert set(r)=={'id','rule_code','checked_count','failed_count'}
            assert (r['checked_count'],r['failed_count'])==(4,1),r
        assert len(req('GET',checks,params={'rule':'missing_join_date','result':'findings','limit':1}))==1
        assert not req('GET',checks,params={'result':'clear'})
        req('POST',checks,{'rule_code':'custom'},status=422)
        with main.db() as c:
            n=c.execute('SELECT COUNT(*) AS n FROM hr_data_quality_rule_executions').fetchone()['n']
        audit=q.audit;attempts=[]
        try:
            def fail_second(*args):
                attempts.append(True)
                if len(attempts)==2:raise RuntimeError('Test: second audit write fails')
                return audit(*args)
            q.audit=fail_second
            req('POST',checks+'-batch',status=500)
        finally:q.audit=audit
        with main.db() as c:
            assert c.execute('SELECT COUNT(*) AS n FROM hr_data_quality_rule_executions').fetchone()['n']==n
        def preferences(path,changes):
            baseline=req('GET',path)
            nxt={**baseline,**changes}
            assert req('PUT',path,{'expected':baseline,'settings':nxt})==nxt
            assert req('GET',path,h=peer)==baseline
            req('PUT',path,{'expected':baseline,'settings':nxt},status=409)
            assert req('PUT',path,{'expected':nxt,'settings':baseline})==baseline
        preferences(prefs,{'run_rule':'missing_join_date','history_rule':'missing_join_date','result':'findings','page_size':10})

        base='/personnel-reviews'
        eid=ids['staff'];ce=base+f'/consent-evidence/{eid}'
        consent={'case_category':'HR service case','consent_status':'Granted','policy_version':'v1','evidence_reference':'EVID-QA'}
        req('POST',ce,{**consent,'evidence_reference':'https://example.invalid/path?token=not-real'},status=422)
        g=req('POST',ce,consent,status=201)['id']
        x=req('POST',ce,{**consent,'consent_status':'Withdrawn','evidence_reference':'EVID-QA-WITHDRAWN'},status=201)['id']
        data=req('GET',ce,params={'sort':'oldest','policy_version':'v1','limit':1})
        assert [r['id'] for r in data]==[g,x] and data[0]['recorded_by_name']=='owner'
        assert req('GET',ce,params={'consent_status':'Withdrawn'})[0]['id']==x
        assert not req('GET',base+f'/consent-evidence/{ids["other"]}')
        req('GET',ce,h=employee,status=403);req('DELETE',ce,status=405);req('PUT',ce,consent,status=405)
        preferences(base+'/consent-view',{'category':'HR service case','status':'Withdrawn','sort':'oldest'})

        cp=base+f'/privacy-corrections/{eid}'
        original={'data_category':'Contact details','request_reason':'Synthetic summary for separate correction'}
        rid=req('POST',cp,original,status=201)['id'];path=cp+'/'+str(rid)
        req('GET',cp,h=employee,status=403)
        changed={**original,'request_reason':'Updated non-sensitive test summary'}
        req('PATCH',path,{'request_reason':changed['request_reason'],'expected':original},h=peer,status=403)
        req('PATCH',path,{'request_reason':changed['request_reason'],'expected':original})
        req('PATCH',path,{'request_reason':changed['request_reason'],'expected':original},status=409)
        resolved={'request_status':'Resolved','correction_reference':'HR-REF-QA','source_corrected':True,'expected':changed}
        req('PUT',path,{**resolved,'expected':original},h=peer,status=409)
        req('PUT',path,{**resolved,'source_corrected':False},h=peer,status=422)
        req('PUT',path,{**resolved,'correction_reference':'https://example.invalid/private'},h=peer,status=422)
        req('PUT',path,resolved,status=403)
        req('PUT',path,{'request_status':'Rejected','expected':changed},status=403)
        req('PUT',path,{'request_status':'Cancelled','expected':changed},h=peer,status=403)
        assert not req('GET',cp,params={'queue':'review'})
        assert [r['id'] for r in req('GET',cp,h=peer,params={'queue':'review','category':'Contact details'})]==[rid]
        req('PUT',path,resolved,h=peer)
        req('PATCH',path,{'request_reason':'Do not revise final decisions','expected':changed},status=409)
        assert req('GET',cp,params={'status':'Resolved'})[0]['correction_reference']=='HR-REF-QA'
        req('DELETE',path,status=405)
        assert [r['action'] for r in req('GET',path+'/history')]==['phase28.privacy.finalized','phase59.privacy.edited','phase28.privacy.created']
        preferences(base+'/correction-view',{'queue':'review','status':'Submitted','sort':'oldest'})
        with main.db() as c:
            assert [tuple(r) for r in c.execute('SELECT * FROM employees ORDER BY id').fetchall()]==before
    print('PASS: aggregate-only batch checks and rollback, append-only consent evidence and opaque references, stale-safe independent correction reviews, personal settings, unchanged employee rows.')
