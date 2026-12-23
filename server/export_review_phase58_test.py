"""Prove export review decisions remain governance records in synthetic SQLite."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

assert not Path(__file__).with_name('.env').exists()
with TemporaryDirectory(prefix='export-review-phase58-') as tmp:
    os.environ.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',AI_COPILOT_GENERATION='0',
                      DATABASE_PATH=str(Path(tmp)/'qa.sqlite'),JWT_SECRET='phase58-just-for-synthetic-test-data-01234567890')
    import main
    import import_privacy_controls as w

    with TestClient(main.app,raise_server_exceptions=False) as client:
        password='Temp-Export-QA-Phase58!987'
        ids={}
        with main.db() as c:
            hashed=main.hash_password(password)
            for name,role in [('owner','admin'),('reviewer','admin'),('employee','employee'),('manager','manager')]:
                ids[name]=c.execute("""INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash)
                    VALUES(?,?,?,?,?,?,?,?,?)""",(name.upper(),name,name+'@test.invalid',role,'QA','QA','QA','2026-01-01',hashed)).lastrowid
        def login(name):
            response=client.post('/api/auth/login',json={'email':name+'@test.invalid','password':password})
            assert response.status_code==200,response.text
            return {'Authorization':'Bearer '+response.json()['token']}
        owner,peer,employee,manager=map(login,('owner','reviewer','employee','manager'))
        def req(method,path,body=None,h=owner,status=200,params=None):
            r=client.request(method,'/api'+path,json=body,headers=h,params=params)
            assert r.status_code==status,(method,path,r.status_code,r.text)
            return None if status==500 else r.json()
        exports='/import-privacy-controls/exports'
        holds='/import-privacy-controls/holds'
        rules='/governance-controls/retention'
        for only_hr in (exports,exports+'-view',exports+'-overview',holds+'-view',rules+'-overview'):
            req('GET',only_hr,h=employee,status=403);req('GET',only_hr,h=manager,status=403)
        original={'employee_id':ids['employee'],'export_scope':'payroll','purpose':'Synthetic 100% review purpose'}
        rid=req('POST',exports,original,status=201)['id']
        path=exports+'/'+str(rid)
        req('POST',exports,original,status=409)
        req('POST',exports,{**original,'employee_id':999999},status=404)
        req('POST',exports,{**original,'export_scope':'all'},status=422)
        other=req('POST',exports,{**original,'export_scope':'profile','purpose':'Synthetic profile review'},status=201)['id']
        rule={'resource_type':'employee_records','retention_days':365,'enabled':False,'legal_hold':True,'description':'QA flag preserved, no enforcement'}
        req('POST',rules,rule,status=201)
        hold={'resource_type':'employee_records','resource_id':ids['employee'],'reason':'Synthetic independent hold'}
        hid=req('POST',holds,hold,status=201)['id']
        with main.db() as c:
            c.execute("UPDATE retention_hold_requests SET created_at='2026-01-15 10:30:00' WHERE id=?",(hid,))
            c.execute("UPDATE employee_data_export_requests SET created_at='2026-01-15 09:00:00' WHERE id=?",(rid,))
        selection={'date_from':'2026-01-15','date_to':'2026-01-15'}
        assert [x['id'] for x in req('GET',holds,params=selection)]==[hid]
        assert not req('GET',holds,params={'date_from':'2026-01-16'})
        req('GET',holds,params={'date_from':'2026-02-01','date_to':'2026-01-15'},status=422)
        assert [x['id'] for x in req('GET',exports,params=selection)]==[rid]
        req('GET',exports,params={'date_from':'1900-01-01'},status=422)
        for module in (holds,exports):
            baseline=req('GET',module+'-view')
            fresh={**baseline,**selection,'page_size':10}
            assert req('PUT',module+'-view',{'expected':baseline,'settings':fresh},h=peer)==fresh
            assert req('GET',module+'-view',h=login('reviewer'))==fresh
            assert req('GET',module+'-view')==baseline
            req('PUT',module+'-view',{'expected':baseline,'settings':fresh},h=peer,status=409)
            req('PUT',module+'-view',{'expected':fresh,'settings':{**fresh,'date_to':'2025-01-01'}},h=peer,status=422)
            assert req('PUT',module+'-view',{'expected':fresh,'settings':baseline},h=peer)==baseline
        expected_counts={'total':1,'enabled':0,'disabled':1,'protected_flags':1}
        assert req('GET',rules+'-overview')=={**expected_counts,'resource':None}
        assert req('GET',rules+'-overview',params={'resource':'employee_records'})=={**expected_counts,'resource':'employee_records'}
        assert req('GET',rules+'-overview',params={'resource':'candidate_records'})['total']==0
        assert req('GET',exports+'-overview',h=peer)['ready_for_review']==2
        assert req('GET',exports+'-overview')['my_pending']==2
        assert not req('GET',exports,params={'queue':'review'})
        assert [r['id'] for r in req('GET',exports,h=peer,params={'queue':'review','sort':'oldest','limit':1})]==[rid,other]
        assert req('GET',exports,params={'scope':'profile'})[0]['id']==other
        assert req('GET',exports,params={'search':'#'+str(rid)})[0]['id']==rid
        assert [r['id'] for r in req('GET',exports,params={'search':'%'})]==[rid]
        req('GET',path,h=employee,status=403)
        req('GET',path+'/history',h=manager,status=403)
        req('GET',exports+'/999999/history',status=404)
        first={'status':'Approved','note':'Independent advisory review only','expected':original}
        req('PATCH',path,first,status=403)
        req('PATCH',path,{**first,'status':'Cancelled'},h=peer,status=403)
        req('PATCH',path,{'status':'Approved','note':'No comparison snapshot'},h=peer,status=422)
        req('PUT',path,{'purpose':'Revised by different person','expected':original},h=peer,status=403)
        revised={**original,'purpose':'Synthetic 100% purpose after correction'}
        req('PUT',path,{'purpose':revised['purpose'],'expected':original})
        req('PUT',path,{'purpose':revised['purpose'],'expected':original},status=409)
        req('PATCH',path,first,h=peer,status=409)
        with main.db() as c:
            preserved={table:sorted((tuple(r) for r in c.execute(f'SELECT * FROM {table}').fetchall()),key=repr) for table in
                       ('employees','developer_grants','account_access_tiers','data_retention_rules','retention_hold_requests','candidates','documents')}
        second={**first,'expected':revised}; old=w.audit
        try:
            def fail(*_args,**_kwargs):raise RuntimeError('QA simulated audit failure')
            w.audit=fail;req('PATCH',path,second,h=peer,status=500)
        finally:w.audit=old
        assert req('GET',path)['status']=='Pending'
        req('PATCH',path,second,h=peer)
        req('PATCH',path,second,h=peer,status=409)
        req('PUT',path,{'purpose':'Finalized change is denied','expected':revised},status=409)
        result=req('GET',path)
        assert result['status']=='Approved' and result['reviewer_name']=='reviewer'
        assert 'secure_export_reference' not in result and 'expires_at' not in result
        events=req('GET',path+'/history')
        assert [e['action'] for e in events]==['phase38.export.approved','phase58.export.edited','phase38.export.requested']
        assert events[0]['decision_note']==second['note']
        pending=req('GET',exports+'/'+str(other))
        req('PATCH',exports+'/'+str(other),{'status':'Cancelled','note':'Request no longer needed',
              'expected':{k:pending[k] for k in ('employee_id','export_scope','purpose')}})
        req('DELETE',path,status=405)
        with main.db() as c:
            for table,rows in preserved.items():assert sorted((tuple(r) for r in c.execute(f'SELECT * FROM {table}').fetchall()),key=repr)==rows,table
            assert not c.execute('SELECT id FROM employee_data_export_requests WHERE secure_export_reference IS NOT NULL OR expires_at IS NOT NULL').fetchone()
    print('PASS: stale-safe independent export review, history, saved views, authorized date filters and advisory totals. No export file or metadata, account permission, employee, document, or hold changes.')
