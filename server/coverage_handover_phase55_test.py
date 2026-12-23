"""Isolated coverage handover API regression. Never uses a deployment database."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient

root=Path(__file__).resolve().parent
assert not (root/'.env').exists()
with TemporaryDirectory(prefix='coverage-phase55-') as directory:
    os.environ.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',AI_COPILOT_GENERATION='0',
                      DATABASE_PATH=str(Path(directory)/'coverage.sqlite'),
                      JWT_SECRET='test-only-coverage-handover-phase55-not-a-real-key')
    import main
    base='/api/coverage-service-controls'
    with TestClient(main.app,raise_server_exceptions=False) as client:
        password='OnlyFor-Phase55-Temporary!987'
        with main.db() as c:
            ids={}
            hashed=main.hash_password(password)
            for name,role in [('admin','admin'),('second','admin'),('primary','employee'),('backup','employee'),('other','employee'),('manager','manager')]:
                ids[name]=c.execute("""INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash)
                    VALUES(?,?,?,?,?,?,?,?,?)""",(name.upper(),name,name+'@test.invalid',role,'QA','QA','QA','2020-01-01',hashed)).lastrowid
            def plan(label,backup):
                return c.execute("""INSERT INTO leave_coverage_manual_plans(label,primary_employee_id,backup_employee_id,starts_on,ends_on,status)
                     VALUES(?,?,?,?,?,?)""",(label,ids['primary'],ids[backup],'2020-01-01','2020-01-10','Confirmed')).lastrowid
            first=plan('Archive QA 100% handover','backup')
            second=plan('Another QA','other')
        def login(name):
            r=client.post('/api/auth/login',json={'email':name+'@test.invalid','password':password})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        admin,staff,peer,manager=map(login,('admin','primary','second','manager'))
        def req(method,path,body=None,h=admin,status=200,params=None):
            r=client.request(method,base+path,json=body,params=params,headers=h)
            assert r.status_code==status,(method,path,r.status_code,r.text)
            return r.json()
        tasks=f'/coverage/{first}'
        settings='/handover-view'
        assert req('GET','/parents/coverage',params={'search':'BACKUP'})[0]['id']==first
        assert req('GET','/parents/coverage',params={'search':'%'})[0]['id']==first
        assert req('GET','/parents/coverage',params={'search':str(second)})[0]['id']==second
        assert [p['plan_role'] for p in req('GET',tasks+'/assignees')]==['Primary','Backup']
        for role in (staff,manager):
            req('GET',settings,h=role,status=403)
            req('GET',tasks+'/overview',h=role,status=403)
        defaults=req('GET',settings)
        saved={'status':'overdue','sort':'due','page_size':10}
        req('PUT',settings,{'expected':defaults,'settings':saved},h=staff,status=403)
        assert req('PUT',settings,{'expected':defaults,'settings':saved})==saved
        assert req('GET',settings,h=login('admin'))==saved
        assert req('GET',settings,h=peer)==defaults
        req('PUT',settings,{'expected':defaults,'settings':saved},status=409)
        req('PUT',settings,{'expected':saved,'settings':{**saved,'page_size':30}},status=422)
        assert req('PUT',settings,{'expected':saved,'settings':defaults})==defaults
        with main.db() as c:
            assert not c.execute("SELECT 1 FROM employee_service_view_settings WHERE employee_id=? AND module='coverage_handover'",(ids['admin'],)).fetchone()
        original={'assignee_id':ids['primary'],'task_title':'Invoice 100% ready','due_date':'2020-01-04'}
        rid=req('POST',tasks,original,status=201)['id']
        req('POST',tasks,{**original,'task_title':original['task_title'].lower()},status=409)
        req('POST',tasks,{**original,'task_title':'Second task','due_date':'2020-01-02'},status=201)
        assert [t['task_title'] for t in req('GET',tasks,params={'sort':'due','limit':1})]==['Second task','Invoice 100% ready']
        assert [t['id'] for t in req('GET',tasks,params={'search':'%','status':'overdue'})]==[rid]
        assert len(req('GET',tasks,params={'assignee_id':ids['primary']}))==2
        path=tasks+'/'+str(rid)
        edited={'assignee_id':ids['backup'],'task_title':'Edited task','due_date':'2020-01-10'}
        req('PATCH',path,{**edited,'expected':original},h=staff,status=403)
        req('PATCH',path,{**edited,'expected':original,'assignee_id':ids['other']},status=422)
        req('PATCH',path,{**edited,'expected':original,'due_date':'2020-01-11'},status=422)
        req('PATCH',f'/coverage/{second}/{rid}',{**edited,'expected':original},status=404)
        req('GET',f'/coverage/{second}/{rid}/history',status=404)
        req('PATCH',path,{**edited,'expected':original},h=peer)
        req('PATCH',path,{**edited,'expected':original},status=409)
        req('PUT',path,{'task_status':'done','expected':original},status=409)
        assert req('GET',tasks,params={'assignee_id':ids['backup']})[0]['task_title']=='Edited task'
        assert req('GET',tasks+'/overview')['counts']=={'total':2,'open_count':2,'overdue_count':2,'done_count':0,'cancelled_count':0}
        req('PUT',path,{'task_status':'cancelled','expected':edited})
        req('PATCH',path,{**original,'expected':edited},status=409)
        req('PUT',path,{'task_status':'done','expected':edited},status=409)
        assert req('GET',tasks,params={'status':'cancelled'})[0]['id']==rid
        req('GET',path+'/history',h=staff,status=403)
        events=req('GET',path+'/history')
        assert [x['action'] for x in events]==['phase32.handover.finalized','phase55.handover.edited','phase32.handover.created']
        assert events[0]['details']=='cancelled' and events[1]['actor']=='second' and events[1]['details']=='Assignee, Title, Due date'
        assert req('GET',tasks+'/overview')['counts']['cancelled_count']==1
        req('DELETE',path,status=405)
    print('PASS: literal plan/task search, role permissions, personal settings persistence and stale-save protection, edit/reassignment, validation, pagination, overdue counts, cancellation and audit history.')
