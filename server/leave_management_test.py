"""Leave settings and request changes on an isolated database with legacy data."""
import os
import sqlite3
import tempfile
from datetime import date, timedelta
from pathlib import Path

os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',
                  JWT_SECRET='leave-management-isolated-only-forty-plus-chars',
                  AI_COPILOT_GENERATION='0')
from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory() as folder:
    dbpath=Path(folder)/'leave.sqlite'
    os.environ['DATABASE_PATH']=str(dbpath)
    with sqlite3.connect(dbpath) as legacy:
        legacy.execute('CREATE TABLE leave_entitlements(leave_type TEXT PRIMARY KEY,days INTEGER NOT NULL,updated_at TEXT NOT NULL)')
        legacy.execute("INSERT INTO leave_entitlements VALUES('Annual Leave',24,'2026-01-01')")
    import main
    today=date.today()
    with TestClient(main.app) as c:
        password='SyntheticLeaveManagement123!'
        with main.db() as db:
            for number,role in enumerate(('admin','manager','employee','employee'),1):
                db.execute('''INSERT INTO employees(id,code,name,email,role,designation,department,location,
                    work_mode,join_date,password_hash,account_active,manager_id)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,1,?)''',(number,f'LM-{number}',f'Test {number}',f'qa-{number}@example.test',
                    role,'QA','QA','Local','Hybrid','2026-01-01',main.hash_password(password),2 if number==3 else None))
            db.execute('''CREATE TABLE test_review(id INTEGER PRIMARY KEY, leave_id INTEGER NOT NULL REFERENCES leave_requests(id))''')
            db.execute('''INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at)
                VALUES(3,?,?, 'Annual Leave','Prior approved QA',2,'Approved',?)''',
                (f'{today.year}-01-01',f'{today.year}-01-02',today.isoformat()))
        def auth(i):
            result=c.post('/api/auth/login',json={'email':f'qa-{i}@example.test','password':password})
            assert result.status_code==200,result.text
            return {'Authorization':'Bearer '+result.json()['token']}
        hr,manager,staff,other=[auth(i) for i in range(1,5)]
        ent='/api/leave/entitlements'
        base='/api/leave'
        prep='/api/ai/copilot/actions/prepare'
        def expect(r,status):
            assert r.status_code==status,(r.request.method,str(r.request.url),r.status_code,r.text)
            return r.json()
        def patch(url,body,headers=hr):
            return c.patch(url,headers=headers,json=body)
        def delete(url,headers=hr,reason='Cleanup isolated QA fixture'):
            return c.request('DELETE',url,headers=headers,json={'confirm':'DELETE','reason':reason})
        def data(name,shift,length=1):
            first=today+timedelta(days=shift)
            return {'leave_type':name,'start_date':first.isoformat(),
                    'end_date':(first+timedelta(days=length-1)).isoformat(),'reason':'Synthetic QA request'}
        def add_request(name,shift,length=1):
            return expect(c.post(base,headers=staff,json=data(name,shift,length)),201)['id']
        annual=expect(c.get(ent,headers=hr),200)[0]
        assert (annual['days'],annual['active'],annual['max_days'],annual['notice_days'],annual['has_requests'])==(24,1,30,0,True)
        expect(patch(ent+'/Annual%20Leave',{'days':1}),409)
        expect(patch(ent+'/Annual%20Leave',{'days':24,'leave_type':'Yearly Leave'}),409)
        name='Volunteer Leave'
        def ent_path(value):
            return ent+'/'+value.replace(' ','%20')
        expect(c.post(ent,headers=hr,json={'leave_type':name,'days':6,'max_days':2,'notice_days':3,'description':'Approved QA policy'}),201)
        path=ent_path(name)
        expect(patch(path,{'days':6},manager),403)
        expect(delete(path,staff),403)
        expect(delete(path),409)
        assert next(r for r in expect(c.get(ent,headers=staff),200) if r['leave_type']==name)['description']=='Approved QA policy'
        expect(c.post(base,headers=staff,json=data(name,1)),422)
        expect(c.post(base,headers=staff,json=data(name,4,3)),422)
        expect(c.post(prep,headers=staff,json={'operation':'submit_leave','parameters':data(name,1)}),422)

        first=add_request(name,4)
        uri=f'{base}/{first}'
        expect(patch(uri,data(name,5),other),403)
        expect(patch(uri,data(name,5),manager),403)
        expect(patch(uri,data(name,5)),422)
        expect(patch(uri,{**data(name,5),'change_reason':'Correct requested day'}),200)
        expect(patch(uri,data(name,6),staff),200)
        second=add_request(name,8)
        expect(patch(uri,data(name,8),staff),409)
        expect(patch(path+'/state',{'active':False}),200)
        assert name not in [r['leave_type'] for r in expect(c.get(ent,headers=staff),200)]
        assert name not in expect(c.get('/api/ai/copilot/actions/my-options',headers=staff),200)['leave_categories']
        expect(c.post(base,headers=staff,json=data(name,9)),422)
        expect(patch(uri,data(name,7),staff),422)
        expect(patch(uri,{**data(name,6),'reason':'Clarified unchanged request'},staff),200)
        expect(delete(path),409)
        expect(c.post(uri+'/decision',headers=manager,json={'decision':'Approved'}),200)
        expect(delete(uri,staff),409)
        expect(delete(uri),409)
        expect(patch(uri,data('Annual Leave',9),staff),409)
        second_uri=f'{base}/{second}'
        expect(delete(second_uri,manager),403)
        with main.db() as db:
            db.execute('INSERT INTO test_review(leave_id) VALUES(?)',(second,))
        expect(delete(second_uri,staff),409)
        expect(c.post(second_uri+'/cancel',headers=staff),200)
        expect(delete(second_uri),409)
        with main.db() as db:
            db.execute('DELETE FROM test_review WHERE leave_id=?',(second,))
        expect(delete(second_uri,staff,reason='    '),422)
        expect(delete(second_uri,staff),200)
        expect(delete(second_uri,staff),404)
        expect(patch(path+'/state',{'active':True}),200)
        assert name in expect(c.get('/api/ai/copilot/actions/my-options',headers=staff),200)['leave_categories']
        expect(c.post(ent,headers=hr,json={'leave_type':'Unused Leave','days':80,'max_days':60}),201)
        unused=ent_path('Unused Leave')
        expect(patch(unused,{'leave_type':'Renamed Leave','days':80}),200)
        renamed=ent_path('Renamed Leave')
        assert next(r for r in expect(c.get(ent,headers=hr),200) if r['leave_type']=='Renamed Leave')['max_days']==60
        expect(patch(renamed+'/state',{'active':False}),200)
        expect(delete(renamed),200)
        assert not any(r['leave_type']=='Renamed Leave' for r in expect(c.get(ent,headers=hr),200))
        with main.db() as db:
            actions=[r['action'] for r in db.execute('SELECT action FROM audit_events').fetchall()]
        assert {'leave.edited','leave.deleted','leave.category_archived','leave.category_restored','leave.category_deleted'}<=set(actions)
    with TestClient(main.app):
        with main.db() as db:
            assert db.execute("SELECT days FROM leave_entitlements WHERE leave_type='Annual Leave'").fetchone()[0]==24
print('PASS legacy upgrade, policy checks, roles, edit/overlap, approved-history protection, archive/restore, FK-safe delete and audit')
