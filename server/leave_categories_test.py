"""Verify that HR, employees, and assisted requests share saved leave categories."""
import os
import tempfile
from datetime import date, timedelta
from pathlib import Path

os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite',
                  JWT_SECRET='leave-categories-test-only-forty-plus-characters',
                  AI_COPILOT_GENERATION='0')
from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH'] = str(Path(tmp) / 'leave.sqlite')
    import main
    with TestClient(main.app) as client:
        secret = 'SyntheticLeavePassword123!'
        with main.db() as db:
            for i, role in enumerate(('admin','manager','employee'), start=1):
                db.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,
                           work_mode,join_date,password_hash,account_active,manager_id)
                           VALUES(?,?,?,?,?,?,?,?,?,?,1,?)''',
                           (f'LVT{i}',role,f'{role}@leave.test',role,'QA','QA','Hyderabad',
                            'Hybrid','2026-01-01',main.hash_password(secret), 2 if role=='employee' else None))
            db.execute("""INSERT INTO leave_entitlements(leave_type,days,updated_at)
                        VALUES('Annual Leave',24,'2026-01-01')""")
            today=date.today()
            db.execute("""INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at)
                        VALUES(3,?,?, 'Annual Leave','Historic QA request',1,'Approved',?)""",
                       (f'{today.year}-01-01',f'{today.year}-01-01',today.isoformat()))

        def login(role):
            result=client.post('/api/auth/login',json={'email':f'{role}@leave.test','password':secret})
            assert result.status_code==200,result.text
            return {'Authorization':'Bearer '+result.json()['token']}

        hr, manager, staff = [login(role) for role in ('admin','manager','employee')]
        ent='/api/leave/entitlements'
        balances='/api/leave/balances/me'
        options='/api/ai/copilot/actions/my-options'
        prepare='/api/ai/copilot/actions/prepare'
        assert client.get(ent).status_code==401
        assert {r['leave_type'] for r in client.get(ent,headers=staff).json()}=={'Annual Leave'}
        annual={'type':'Annual Leave','entitled':24,'used':1,'remaining':23}
        assert annual in client.get(balances,headers=staff).json()
        category={'leave_type':'  Bereavement Leave  ','days':3}
        for non_hr in (manager,staff):
            assert client.post(ent,headers=non_hr,json=category).status_code==403
        for name in ('  ', 'Bad/Path', ' Bad\\Path ', 'Bad\nControl'):
            assert client.post(ent,headers=hr,json={**category,'leave_type':name}).status_code==422
        for days in (-1,3.5,366):
            assert client.post(ent,headers=hr,json={**category,'days':days}).status_code==422
        added=client.post(ent,headers=hr,json=category)
        assert added.status_code==201,added.text
        assert added.json()=={'leave_type':'Bereavement Leave','days':3}
        assert client.post(ent,headers=hr,json={'leave_type':'bereavement leave','days':14}).status_code==409
        assert client.post(ent,headers=hr,json={'leave_type':'Volunteer Leave','days':2}).status_code==201
        assert client.get(options,headers=staff).json()['leave_categories']==['Annual Leave','Bereavement Leave','Volunteer Leave']
        dst=today+timedelta(days=2)
        def args(name,day):
            return {'leave_type':name,'reason':'Synthetic leave test',
                    'start_date':day.isoformat(),'end_date':day.isoformat()}
        assert client.post('/api/leave',headers=staff,json=args('Not configured',dst)).status_code==422
        assert client.post(prepare,headers=staff,json={'operation':'submit_leave','parameters':args('Sick Leave',dst)}).status_code==422
        request=client.post('/api/leave',headers=staff,json=args('Bereavement Leave',dst))
        assert request.status_code==201,request.text
        approved=client.post(f"/api/leave/{request.json()['id']}/decision",headers=manager,json={'decision':'Approved'})
        assert approved.status_code==200,approved.text
        preview=client.post(prepare,headers=staff,json={'operation':'submit_leave','parameters':args('Volunteer Leave',dst+timedelta(days=1))})
        assert preview.status_code==201,preview.text
        assert not any(row['leave_type']=='Volunteer Leave' for row in client.get('/api/leave',headers=staff).json())
        confirmed=client.post(f"/api/ai/copilot/actions/{preview.json()['proposal_id']}/confirm",headers=staff,json={'confirm':'CONFIRM'})
        assert confirmed.status_code==200,confirmed.text
        assert any(row['leave_type']=='Volunteer Leave' and row['status']=='Pending' for row in client.get('/api/leave',headers=staff).json())
        assert annual in client.get(balances,headers=staff).json()
        year=date.today().year
        if dst.year==year:
            assert {'type':'Bereavement Leave','entitled':3,'used':1,'remaining':2} in client.get(balances,headers=staff).json()
        assert client.patch(ent+'/Volunteer%20Leave',headers=hr,json={'days':4}).status_code==200
        with main.db() as db:
            assert db.execute("SELECT COUNT(*) FROM audit_events WHERE action='leave.entitlement_created'").fetchone()[0]==2
print('PASS category validation, role controls, direct approvals, assisted confirmation, and preserved existing leave balance')
