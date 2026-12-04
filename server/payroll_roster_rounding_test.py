"""Isolated full-roster lifecycle and paise-level payroll reconciliation."""
import os,tempfile
from pathlib import Path
from decimal import Decimal as D
from itertools import product
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',JWT_SECRET='isolated-payroll-roster-rounding-test-secret-0123456789',PAYROLL_PUBLICATION_ENABLED='1',PAYROLL_DUAL_APPROVAL_ENABLED='0')
from payroll_engine import estimate_india_monthly_pay
from fastapi.testclient import TestClient

def amount(v):return D(str(v))
for fraction,base,bonus,reimb in product([D('1'),D('0.5'),D(19)/D(31)],[10000.01,12345.67,15000.03],[0,1.11],[0,20.33]):
    r=estimate_india_monthly_pay(base,base/2,base/3,bonus=bonus,reimbursements=reimb,pf_enabled=True,esi_enabled=True,professional_tax=200.01,other_deductions=3.33,tds=100.11,earned_fraction=fraction)
    assert amount(r['deductions'])==sum(amount(r[k]) for k in ('employee_pf','employee_esi','professional_tax','other_deductions','income_tax_tds')),r
    assert amount(r['net'])==amount(r['gross'])+amount(r['reimbursements'])-amount(r['deductions']),r
    assert amount(r['employer_total_estimate'])==sum(amount(r[k]) for k in ('gross','reimbursements','employer_pf','employer_esi')),r
with tempfile.TemporaryDirectory(prefix='sass-payroll-roster-') as d:
    os.environ['DATABASE_PATH']=str(Path(d)/'test.db')
    import main
    with TestClient(main.app) as client:
        pw='PayrollRosterTest!123'
        def add(code,role):
            with main.db() as c:
                return c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@sass.invalid',role,'Analyst','Test','Test','2026-01-01',main.hash_password(pw))).lastrowid
        admin=add('HR1','admin');staff=add('STAFF','employee')
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@sass.invalid','password':pw});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        hr=login('HR1');employee=login('STAFF')
        prefix='/api/payroll-v2'
        def package(eid):
            r=client.put(f'{prefix}/salary-packages/{eid}',headers=hr,json={'employee_id':eid,'basic':12345.67,'hra':5000.03,'allowance':1000.01,'pf_enabled':True,'tds_mode':'manual','monthly_tds':100.11});assert r.status_code==200,r.text
        for eid in (admin,staff):package(eid)
        r=client.post(prefix+'/runs',headers=hr,json={'month':'2026-11','require_all':True});assert r.status_code==201,r.text
        path=f'{prefix}/runs/{r.json()["id"]}'
        def detail():return client.get(path,headers=hr).json()
        assert detail()['require_all'] and detail()['coverage_blocker'] is None
        original=detail()['review_token']
        new=add('NEW','employee')
        review={'action':'review','reviewed':True,'note':'Finance verified all amounts','checklist':{'roster':True,'adjustments':True,'statutory':True}}
        recalc={'confirm':'RECALCULATE','reason':'Include newly configured employee'}
        assert detail()['coverage_blocker'] and detail()['review_token']==original
        assert client.post(path+'/recalculate',headers=hr,json=recalc).status_code==409
        assert client.post(path+'/transition',headers=hr,json=review).status_code==409
        assert client.post(path+'/recalculate',headers=employee,json=recalc).status_code==403
        assert detail()['review_token']==original
        package(new)
        r=client.post(path+'/recalculate',headers=hr,json=recalc);assert r.status_code==200,r.text
        assert len(detail()['items'])==3
        r=client.post(path+'/transition',headers=hr,json=review);assert r.status_code==200,r.text
        later=add('LATER','employee')
        assert any('Full-roster' in b for b in detail()['publication_blockers'])
        assert client.post(path+'/transition',headers=hr,json={'action':'publish'}).status_code==409
        assert detail()['run']['status']=='Reviewed'
        # Once explicitly excluded from active payroll, the newly added account no longer blocks publication.
        with main.db() as c:c.execute('UPDATE employees SET account_active=0 WHERE id=?',(later,))
        assert detail()['coverage_blocker'] is None
        r=client.post(path+'/transition',headers=hr,json={'action':'publish'});assert r.status_code==200,r.text
        assert detail()['run']['status']=='Published'
        assert client.get(f'{prefix}/payslip-archive?employee_id={staff}',headers=employee).json()[0]['month']=='2026-11'
        # Legacy/explicit partial-roster runs remain compatible.
        add('PARTIAL','employee')
        r=client.post(prefix+'/runs',headers=hr,json={'month':'2026-12','require_all':False});assert r.status_code==201,r.text
        partial=client.get(f'{prefix}/runs/{r.json()["id"]}',headers=hr).json()
        assert not partial['require_all'] and partial['coverage_blocker'] is None
print('PASS: paise-level totals, full-roster creation/recalculation/review/publication, preserved snapshots, partial roster compatibility and permissions')
