"""Isolated payroll correction preservation and explicit discard regression."""
import os,tempfile,json
from pathlib import Path
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',JWT_SECRET='isolated-recalc-payroll-test-secret-0123456789-abcdefgh',PAYROLL_PUBLICATION_ENABLED='1',PAYROLL_DUAL_APPROVAL_ENABLED='0')
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory(prefix='sass-recalc-') as d:
    os.environ['DATABASE_PATH']=str(Path(d)/'test.db')
    import main
    with TestClient(main.app) as client:
        password='RecalcTesting!123'
        def add(code,role='employee'):
            with main.db() as c:
                return c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@sass.invalid',role,'Analyst','Test','Test','2026-01-01',main.hash_password(password))).lastrowid
        admin=add('ADMIN','admin');a,b,cid=map(add,['A','B','C'])
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@sass.invalid','password':password});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        hr,employee=login('ADMIN'),login('A')
        p='/api/payroll-v2'
        def package(eid,basic=30000):
            r=client.put(f'{p}/salary-packages/{eid}',headers=hr,json={'employee_id':eid,'basic':basic,'hra':10000,'allowance':0,'pf_enabled':False,'tds_mode':'manual','monthly_tds':0});assert r.status_code==200,r.text
        for eid in (a,b,cid):package(eid)
        r=client.post(p+'/runs',headers=hr,json={'month':'2026-11'});assert r.status_code==201,r.text
        rid=r.json()['id'];path=f'{p}/runs/{rid}'
        def detail():
            r=client.get(path,headers=hr);assert r.status_code==200,r.text;return r.json()
        def correct(eid):
            endpoint=f'{path}/employees/{eid}/correction';r=client.get(endpoint,headers=hr);assert r.status_code==200,r.text
            r=client.put(endpoint,headers=hr,json={**r.json(),'extra_earnings':[{'label':'Verified bonus','amount':555}],'paid_days':19,'lop_days':0,'pay_date':None,'reason':'Verified actual employee salary'});assert r.status_code==200,r.text
        for eid in (a,b):correct(eid)
        def stored():
            with main.db() as conn:
                return {x['employee_id']:(x['id'],json.loads(x['data_json'])) for x in main.rows(conn.execute('SELECT id,employee_id,data_json FROM pay_items_v2 WHERE run_id=?',(rid,)))}
        def recalc(plan=None,discard=False,header=None):
            payload={'confirm':'RECALCULATE','reason':'Refresh monthly payroll inputs','discard_conflicting_corrections':discard}
            if plan:payload.update(expected_review_token=plan['review_token'],expected_recalculation_token=plan['recalculation_plan']['token'])
            return client.post(path+'/recalculate',headers=header or hr,json=payload)
        before=stored();package(cid,32000)
        preview=detail();assert preview['draft_out_of_date'] and preview['recalculation_plan']['preserved_count']==2 and not preview['recalculation_plan']['conflicts']
        r=recalc(preview);assert r.status_code==200,r.text;assert r.json()['preserved_manual_corrections']==2
        after=stored();assert after[a]==before[a] and after[b]==before[b] and after[cid][0]==before[cid][0] and after[cid][1]['net']!=before[cid][1]['net'];assert not detail()['draft_out_of_date']
        # A changed source is rejected without explicit, current confirmation, including legacy clients.
        package(a,31000);preview=detail();assert [x['employee_id'] for x in preview['recalculation_plan']['conflicts']]==[a]
        before=stored();assert recalc().status_code==409;assert recalc(preview).status_code==409;assert recalc(discard=True).status_code==409;assert recalc(preview,True,employee).status_code==403;assert stored()==before
        package(b,33000);assert recalc(preview,True).status_code==409;assert stored()==before
        # Restore B's original base; only A needs reconfirmation.
        package(b);preview=detail();assert [x['employee_id'] for x in preview['recalculation_plan']['conflicts']]==[a]
        r=recalc(preview,True);assert r.status_code==200,r.text;assert r.json()['discarded_manual_corrections']==1 and r.json()['preserved_manual_corrections']==1
        after=stored();assert after[b]==before[b] and after[a][0]==before[a][0] and 'manual_base' not in after[a][1];assert not detail()['draft_out_of_date']
        events=client.get(path+'/history',headers=hr).json();checks=json.loads(events[0]['checklist_json']);assert checks['discarded_manual_employee_ids']==[a] and checks['preserved_manual_corrections']==1
        # Removed corrected employee requires confirmation too.
        with main.db() as conn:conn.execute('UPDATE employees SET account_active=0 WHERE id=?',(b,))
        preview=detail();assert preview['recalculation_plan']['conflicts'][0]['reason']=='Employee no longer included';assert recalc(preview).status_code==409;assert b in stored()
        r=recalc(preview,True);assert r.status_code==200,r.text;assert b not in stored()
        # Manual-only verification survives no-op recalculation.
        r=client.post(p+'/runs',headers=hr,json={'month':'2028-02','manual_only':True});assert r.status_code==201,r.text
        rid=r.json()['id'];path=f'{p}/runs/{rid}';correct(a);before=stored();preview=detail();assert preview['manual_pending_count']==1
        r=recalc(preview);assert r.status_code==200,r.text;assert stored()==before and detail()['manual_pending_count']==1
print('PASS: unchanged corrections and item IDs preserved, conflicting/removed corrections require fresh explicit confirmation, audit and manual-mode verification preserved')
