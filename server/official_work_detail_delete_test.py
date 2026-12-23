"""Isolated regression for deleting official work-detail requests."""
import os,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',JWT_SECRET='ISOLATED-OFFICIAL-REQUEST-DELETE-TEST-SECRET-0123456789')
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.db')
    import main
    with TestClient(main.app) as c:
        password='StrongTestPassword123!'
        with main.db() as db:
            for i,role in enumerate(('admin','manager','employee'),1):
                email=f'test{i}@example.org'
                db.execute('''INSERT INTO employees(code,name,email,work_email,role,designation,department,location,work_mode,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,?,?,1)''',(f'TEST{i}',f'Test {i}',email,email,role,'Associate','Operations','Hyderabad','Hybrid','2026-01-01',main.hash_password(password)))
        def auth(i):
            r=c.post('/api/auth/login',json={'email':f'test{i}@example.org','password':password}); assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        admin,manager,staff=map(auth,(1,2,3))
        base='/api/profile/me/official-change-requests'; adm='/api/profile/admin/official-change-requests'
        def propose():
            profile=c.get('/api/profile/me',headers=staff).json()
            payload={k:profile[k] for k in ('code','name','work_email','designation','department','location','work_mode','join_date')}
            payload.update(designation='Engineer',change_reason='Correct job designation')
            r=c.post(base,headers=staff,json=payload); assert r.status_code==201,r.text; return r.json()['id']
        def delete(id,status='Pending',headers=admin,reason='Duplicate or obsolete request'):
            return c.request('DELETE',f'{adm}/{id}',headers=headers,json={'reason':reason,'expected_status':status})
        def review(id,decision):return c.post(f'{adm}/{id}/decision',headers=admin,json={'decision':decision,'review_note':'Checked with HR'})
        rid=propose()
        assert delete(rid,headers={}).status_code==401
        assert delete(rid,headers=staff).status_code==403
        assert delete(rid,headers=manager).status_code==403
        assert delete(rid,reason='     ').status_code==422
        assert delete(rid,'Rejected').status_code==409
        assert review(rid,'Rejected').status_code==200
        assert delete(rid).status_code==409
        r=delete(rid,'Rejected'); assert r.status_code==200,r.text
        assert all(x['id']!=rid for x in c.get(adm,headers=admin).json())
        assert next(x for x in c.get(base,headers=staff).json() if x['id']==rid)['status']=='Deleted'
        assert delete(rid,'Rejected').status_code==409
        assert review(rid,'Approved').status_code==409
        assert c.get('/api/profile/me',headers=staff).json()['designation']=='Associate'
        p=propose(); assert delete(p).status_code==200
        # Concurrent approve/delete: exactly one succeeds, and record state matches HRIS.
        p=propose()
        with ThreadPoolExecutor(max_workers=2) as pool:
            a=pool.submit(review,p,'Approved'); b=pool.submit(delete,p)
            result=[a.result().status_code,b.result().status_code]
        assert sorted(result)==[200,409],result
        if result[0]!=200:
            p=propose(); assert review(p,'Approved').status_code==200
        assert delete(p).status_code==409
        assert delete(p,'Rejected').status_code==409
        assert c.get('/api/profile/me',headers=staff).json()['designation']=='Engineer'
        with main.db() as db:
            row=db.execute('SELECT status,review_note,payload_json FROM official_work_detail_requests WHERE id=?',(rid,)).fetchone()
            assert row['status']=='Deleted' and row['review_note']=='Checked with HR' and 'Engineer' in row['payload_json']
            audits=db.execute("SELECT actor_id,details FROM audit_events WHERE action='profile.official_change.deleted' AND target=?",(f'official_work_detail_request:{rid}',)).fetchall()
            assert len(audits)==1 and audits[0]['actor_id']==1 and 'Rejected' in audits[0]['details']
        print('PASS: deletion permissions, reason validation, rejected/pending removal, history, stale state, concurrent review, approved protection, audit and employee data preservation')
