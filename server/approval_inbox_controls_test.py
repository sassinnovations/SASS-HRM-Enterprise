"""Authenticated API workflow in disposable SQLite, not a live organization."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient

with TemporaryDirectory(prefix='sass-approval-controls-qa-') as tmp:
    os.environ.update(DB_ENGINE='sqlite', DATABASE_PATH=str(Path(tmp)/'approvals.db'), SASS_HRM_TESTING='1',
                      JWT_SECRET='isolated-approval-tests-synthetic-secret-only')
    import main
    with TestClient(main.app) as client:
        names = [('hr','admin',None),('manager','manager',None),('report','employee',2),('other','employee',None)]
        stamp='2026-12-01T09:00:00+00:00'
        pw='SyntheticInboxOnly-2026!'
        with main.db() as c:
            secret=main.hash_password(pw)
            for code,role,manager in names:
                c.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,manager_id,password_hash)
                    VALUES(?,?,?,?,?,?,?,?,?,?)''',(code,code,code+'@test.invalid',role,'QA','QA','QA','2026-01-01',manager,secret))
            for employee in range(1,5):
                c.execute("""INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at)
                             VALUES(?,'2026-12-10','2026-12-10','Annual','QA leave request',1,'Pending',?)""",(employee,stamp))
            for employee in (1,3):
                c.execute("""INSERT INTO expenses(employee_id,title,amount,currency,category,status,created_at)
                             VALUES(?,'QA expense',100,'INR','Travel','Pending',?)""",(employee,stamp))
            c.execute("""INSERT INTO offboarding(employee_id,last_working_day,reason,status,created_at)
                         VALUES(3,'2027-01-01','QA exit request','Requested',?)""",(stamp,))

        def login(code):
            r=client.post('/api/auth/login',json={'email':code+'@test.invalid','password':pw})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}

        hr,manager,staff=map(login,('hr','manager','report'))
        def call(method,path,headers,code=200,body=None):
            r=client.request(method,'/api'+path,headers=headers,json=body)
            assert r.status_code==code,(path,r.status_code,r.text)
            return r.json()

        def queue(headers,kind):
            return [r for r in call('GET','/approvals/inbox',headers) if r['kind']==kind]
        assert {row['employee_name'] for row in queue(hr,'Leave')}=={'manager','report','other'}
        assert [row['employee_name'] for row in queue(manager,'Leave')]==['report']
        assert not queue(manager,'Expense')
        assert not queue(manager,'Offboarding')
        call('GET','/approvals/inbox',staff,403)
        call('POST','/leave/1/decision',hr,403,{'decision':'Rejected'})
        call('POST','/leave/4/decision',manager,403,{'decision':'Rejected'})

        expense,=queue(hr,'Expense')
        assert expense['employee_name']=='report'
        call('PATCH',expense['path'],hr,422,{'status':'Rejected','reason':'      '})
        call('PATCH','/expenses/1',hr,403,{'status':'Rejected','reason':'Cannot self-review'})
        def mutually_exclusive_review(status):
            return client.patch('/api'+expense['path'],headers=hr,json={'status':status,'reason':'   QA review evidence   '})
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes=list(pool.map(mutually_exclusive_review,('Approved','Rejected')))
        assert sorted(r.status_code for r in outcomes)==[200,409],[r.text for r in outcomes]
        assert not queue(hr,'Expense')

        exit_case,=queue(hr,'Offboarding')
        assert exit_case['status']=='Requested'
        call('PATCH',exit_case['path'],hr,409,{'status':'Approved'})
        call('PATCH',exit_case['path'],hr,body={'status':'Under Review'})
        assert queue(hr,'Offboarding')[0]['status']=='Under Review'
        call('PATCH',exit_case['path'],hr,body={'status':'Approved'})
        assert not queue(hr,'Offboarding')
        with main.db() as c:
            assert [r[0] for r in c.execute('SELECT reason FROM expense_review_events').fetchall()]==['QA review evidence']
    print('PASS approval inbox role scope, own-request exclusion, valid exit transitions and one audited expense review with a required reason')
