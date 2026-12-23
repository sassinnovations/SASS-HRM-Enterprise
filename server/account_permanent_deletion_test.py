"""Isolated HTTP/database regressions for permanent sign-in account deletion."""
import os
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from unittest.mock import patch

from fastapi.testclient import TestClient

PASSWORD = 'OnlySyntheticTest123!'
NEW = 'OnlySyntheticReplacement456!'


def run(database):
    os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite', DATABASE_PATH=str(database),
                      JWT_SECRET='TEST-ONLY-identity-delete-local-secret-not-for-deployment')
    import main, platform_plus, accounts_v25
    with TestClient(main.app) as client:
        def seed(name, role='employee', manager=None, active=1, grant=False):
            code = 'TEST-' + name.upper()
            with main.db() as c:
                employee_id = c.execute('''INSERT INTO employees
                    (code,name,email,work_email,role,designation,department,location,join_date,
                     manager_id,password_hash,account_active) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''',
                    (code,name,name+'@example.test',name+'@work.example.test',role,'Tester','Testing',
                     'Hyderabad','2020-01-01',manager,main.hash_password(PASSWORD),active)).lastrowid
                c.execute('INSERT INTO account_access_tiers(employee_id,tier) VALUES(?,?)',
                          (employee_id, 'developer_admin' if grant else role))
                if grant:
                    c.execute("INSERT INTO developer_grants(employee_id,enabled,granted_at) VALUES(?,1,'2020-01-01')",
                              (employee_id,))
            return employee_id,code

        def login(name, domain='example.test'):
            return client.post('/api/auth/login',json={'email':name+'@'+domain,'password':PASSWORD})

        def headers(name):
            r=login(name)
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}

        def delete(who, target, code):
            return client.request('DELETE',f'/api/admin/accounts/{target}',headers=who,json={'confirm_code':code})

        owner,owner_code=seed('root','admin')
        staff,staff_code=seed('staff')
        manager,_=seed('teamlead','manager')
        admin,code=seed('otheradmin','admin',grant=True)
        worker,_=seed('reports',manager=admin)
        root,employee,limited,old=headers('root'),headers('staff'),headers('teamlead'),headers('otheradmin')
        assert delete({},admin,code).status_code==401
        assert delete(employee,admin,code).status_code==403
        assert delete(limited,admin,code).status_code==403
        assert delete(root,owner,owner_code).status_code==409
        assert delete(root,9999,code).status_code==404
        assert delete(root,admin,'WRONG-CODE').status_code==422
        assert client.get('/api/auth/me',headers=old).status_code==200
        assert client.request('DELETE',f'/api/admin/accounts/{admin}',headers=root).status_code==422
        with main.db() as c:
            c.execute("INSERT INTO attendance(employee_id,day,status) VALUES(?,'2025-01-01','Present')",(admin,))
            c.execute("INSERT INTO payslips(employee_id,month,gross,deductions) VALUES(?,'2025-01',100,5)",(admin,))
            c.execute("""INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at)
                       VALUES(?,'2025-02-01','2025-02-01','Annual','Synthetic entry',1,'Approved','2025-01-20')""",(admin,))
        delivered={}
        with (patch.object(platform_plus,'send_activation_email',side_effect=lambda address,token,expiry:delivered.update(invite=token)),
              patch.object(accounts_v25,'send_reset_email',side_effect=lambda address,token:delivered.update(reset=token))):
            assert client.post('/api/admin/invitations',headers=root,json={'employee_id':admin}).status_code==201
            assert client.post('/api/auth/password-reset/request',json={'email':'otheradmin@example.test'}).status_code==202
        assert set(delivered)=={'invite','reset'}
        # Any failure, including audit insertion, rolls back credential changes.
        with patch.object(accounts_v25,'audit',side_effect=RuntimeError('synthetic failure')):
            try:
                delete(root,admin,code)
            except RuntimeError as exc:
                assert 'synthetic failure' in str(exc)
            else:
                raise AssertionError('Expected injected failure')
        assert client.get('/api/auth/me',headers=old).status_code==200
        assert delete(root,admin,code).status_code==200
        assert delete(root,admin,code).status_code==409
        assert client.get('/api/auth/me',headers=old).status_code==401
        assert login('otheradmin').status_code==401
        assert login('otheradmin','work.example.test').status_code in (401,429)
        assert client.post('/api/auth/activate',json={'token':delivered['invite'],'new_password':NEW}).status_code==400
        assert client.post('/api/auth/password-reset/confirm',json={'token':delivered['reset'],'new_password':NEW}).status_code==400
        with patch.object(accounts_v25,'send_reset_email') as smtp:
            assert client.post('/api/auth/password-reset/request',json={'email':'otheradmin@work.example.test'}).status_code==202
            smtp.assert_not_called()
        route=f'/api/admin/accounts/{admin}'
        for method,path,body in (
            ('PATCH',route,{'active':True}), ('POST',route+'/set-password',{'new_password':NEW}),
            ('PATCH',route+'/role',{'role':'employee'}), ('PATCH',route+'/developer',{'enabled':True}),
            ('POST',route+'/revoke-sessions',{}), ('POST','/api/admin/invitations',{'employee_id':admin}),
        ):
            r=client.request(method,path,headers=root,json=body)
            assert r.status_code==409,(path,r.text)
        # Default current lists no longer expose the retired employee. Explicit HR history does.
        assert admin not in {r['id'] for r in client.get('/api/admin/accounts',headers=root).json()}
        assert admin not in {r['id'] for r in client.get('/api/employees',headers=root).json()}
        assert admin not in {r['id'] for r in client.get('/api/employees',headers=employee).json()}
        assert admin not in {r['id'] for r in client.get('/api/profile/admin/overview',headers=root).json()}
        assert admin not in {r['id'] for r in client.get('/api/organization/chart',headers=root).json()}
        assert admin not in {r['id'] for r in client.get('/api/security/admin/activity',headers=root).json()['items']}
        assert admin in {r['id'] for r in client.get('/api/security/admin/activity?status=deleted',headers=root).json()['items']}
        assert client.get('/api/admin/accounts?include_deleted=true',headers=employee).status_code==403
        assert client.get('/api/dashboard',headers=root).json()['employees']==4
        assert client.get('/api/reports/overview',headers=root).json()['stats']['employees']==4
        assert client.patch(f'/api/employees/{admin}',headers=root,json={'name':'Should not change'}).status_code==409
        assert client.post('/api/onboarding',headers=root,json={'employee_id':admin,'title':'New onboarding','due_date':'2027-01-01'}).status_code==422
        row=next(r for r in client.get('/api/admin/accounts?include_deleted=true',headers=root).json() if r['id']==admin)
        assert row['account_deleted_at'] and row['pending_invites']==0
        assert not row['developer_access'] and not row['account_active'] and 'password_hash' not in row
        with main.db() as c:
            row=c.execute('SELECT * FROM employees WHERE id=?',(admin,)).fetchone()
            assert row['password_hash']=='DELETED' and row['work_email']=='otheradmin@work.example.test'
            assert c.execute('SELECT manager_id FROM employees WHERE id=?',(worker,)).fetchone()[0]==admin
            for table in ('account_invites','password_reset_tokens','developer_grants','account_access_tiers'):
                assert c.execute(f'SELECT count(*) FROM {table} WHERE employee_id=?',(admin,)).fetchone()[0]==0
            for table in ('leave_requests','attendance','payslips','account_login_events'):
                assert c.execute(f'SELECT count(*) FROM {table} WHERE employee_id=?',(admin,)).fetchone()[0]>=1
            event=c.execute("SELECT actor_id FROM audit_events WHERE action='identity.account_deleted' AND target=?",
                            (f'employee:{admin}',)).fetchall()
            assert len(event)==1 and event[0][0]==owner
        pending,pcode=seed('pending',active=0)
        assert delete(root,pending,pcode).status_code==200
        second,second_code=seed('second','admin')
        admin2=headers('second')
        barrier=Barrier(2)
        def attempt(who,target,confirmation):
            barrier.wait(timeout=5)
            return delete(who,target,confirmation).status_code
        with ThreadPoolExecutor(max_workers=2) as executor:
            a=executor.submit(attempt,root,second,second_code)
            b=executor.submit(attempt,admin2,owner,owner_code)
            statuses=[a.result(timeout=10),b.result(timeout=10)]
        assert statuses.count(200)==1 and next(x for x in statuses if x!=200) in (401,403),statuses
        with main.db() as c:
            assert c.execute("SELECT count(*) FROM employees WHERE role='admin' AND account_active=1").fetchone()[0]==1
    print('Permanent sign-in deletion: authorization, confirmation, rollback, credential revocation, HR retention and admin concurrency passed.')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder) / 'accounts.sqlite3')
