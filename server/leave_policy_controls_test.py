"""Exercise leave policy boundaries, employee isolation and both assistant entry points."""
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite',
                  JWT_SECRET='leave-policy-test-only-forty-plus-characters',
                  AI_COPILOT_GENERATION='0')
from fastapi.testclient import TestClient


class FixedClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2026, 12, 31, 20, tzinfo=timezone.utc).astimezone(tz)


with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH'] = str(Path(tmp) / 'policy.sqlite')
    import main
    with TestClient(main.app) as client, patch('leave_rules.datetime', FixedClock):
        secret = 'SyntheticPolicyPassword123!'
        with main.db() as db:
            for i, role in enumerate(('admin', 'manager', 'employee'), 1):
                db.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,
                    work_mode,join_date,password_hash,account_active,manager_id)
                    VALUES(?,?,?,?,?,?,?,?,?,?,1,?)''',
                    (f'RULE{i}', role, f'{role}@policy.test', role, 'QA', 'QA', 'Hyderabad',
                     'Hybrid', '2026-01-01', main.hash_password(secret), 2 if i==3 else None))

        def expect(response, code=200):
            assert response.status_code == code, response.text
            return response.json()

        def login(role):
            result=expect(client.post('/api/auth/login',json={'email':f'{role}@policy.test','password':secret}))
            return {'Authorization':'Bearer '+result['token']}

        hr, manager, staff = [login(role) for role in ('admin','manager','employee')]
        profile='/api/admin/organization-profile'
        balances='/api/leave/balances/me'
        identity='/api/organization/identity'
        ent='/api/leave/entitlements'
        cat='Study Leave'
        company={'name':'Test Organization','legal_name':'Test Organization','country':'India','contact_email':'hr@policy.test'}
        assert expect(client.get(identity,headers=staff))['leave_timezone']=='UTC'
        expect(client.put(profile,headers=staff,json={**company,'timezone':'Asia/Kolkata'}),403)
        expect(client.put(profile,headers=hr,json={**company,'timezone':'Asia/Kolkata'}))
        assert expect(client.get(identity,headers=staff))=={'name':'Test Organization','leave_timezone':'Asia/Kolkata'}
        expect(client.post(ent,headers=hr,json={'leave_type':cat,'days':30,'notice_days':1}),201)

        def leave(start, end=None):
            return {'leave_type':cat,'start_date':start,'end_date':end or start,'reason':'Test study leave'}

        prep='/api/ai/copilot/actions/prepare'
        def preview(day):
            return client.post(prep,headers=staff,json={'operation':'submit_leave','parameters':leave(day)})

        expect(client.post('/api/leave',headers=staff,json=leave('2026-12-31')),422)
        assert '1 days' in expect(client.post('/api/leave',headers=staff,json=leave('2027-01-01')),422)['detail']
        expect(preview('2027-01-01'),422)
        proposal=expect(preview('2027-01-02'),201)['proposal_id']
        expect(client.post(f'/api/ai/copilot/actions/{proposal}/confirm',headers=staff,json={'confirm':'CONFIRM'}))
        for start,end in [('2027-03-01','2027-03-05'),('2028-03-01','2028-03-04')]:
            row=expect(client.post('/api/leave',headers=staff,json=leave(start,end)),201)
            expect(client.post(f"/api/leave/{row['id']}/decision",headers=manager,json={'decision':'Approved'}))
        with main.db() as db:
            db.execute('''INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at)
                VALUES(3,'2026-01-01','2026-01-20',?,'Historical',20,'Approved','2026-01-01')''',(cat,))
        expect(client.get(balances),401)
        expect(client.get(balances+'?year=not-a-year',headers=staff),422)
        def balance(headers, year=None):
            path=balances if year is None else balances+f'?year={year}'
            return next(row for row in expect(client.get(path,headers=headers)) if row['type']==cat)
        assert balance(staff)['used']==5 and balance(staff,2028)['used']==4
        assert balance(manager)['used']==0 and balance(staff,2026)['used']==20
        path=ent+'/Study%20Leave'
        assert 'future year' in expect(client.patch(path,headers=hr,json={'days':3}),409)['detail']
        expect(client.patch(path,headers=hr,json={'days':5}))
        assert balance(staff)['remaining']==0 and balance(staff,2028)['remaining']==1
        row=expect(client.post('/api/leave',headers=staff,json=leave('2027-04-01')),201)
        expect(client.post(f"/api/leave/{row['id']}/decision",headers=manager,json={'decision':'Approved'}),409)
        for path_ in ('/api/ai/chat','/api/ai/copilot/ask'):
            reply=expect(client.post(path_,headers=staff,json={'message':'What is my leave balance?'}))['answer']
            assert 'Study Leave: 0 remaining of 5 days (5 approved)' in reply and 'Pending requests in 2027: 2' in reply, reply
        expect(client.put(profile,headers=hr,json={**company,'timezone':'America/Los_Angeles'}))
        assert balance(staff)['used']==20
        expect(preview('2027-01-01'),201)
        expect(client.patch(path,headers=hr,json={'days':4}),409)
print('PASS saved-zone midnight and year rollover, year-specific private balances, approval limits and both assistant paths')
