"""Synthetic authenticated API test of the cleaned app; never opens an existing database."""
import os, sys, tempfile, json
from pathlib import Path
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
assert not (ROOT/'server/.env').exists() and not (ROOT/'.env').exists(), 'Use a clean test copy.'
sys.path.insert(0,str(ROOT/'server'))
with tempfile.TemporaryDirectory(prefix='phase62-api-') as tmp:
    os.environ.update(DB_ENGINE='sqlite',DATABASE_PATH=str(Path(tmp)/'test.sqlite'),
                      SASS_HRM_TESTING='1',JWT_SECRET='test-only-phase62-abcdefghijklmnop123456789',AI_COPILOT_GENERATION='0')
    import main
    with TestClient(main.app) as client:
        with main.db() as c:
            password='Phase62-test-password!982'
            for code,role in [('QAADMIN','admin'),('QAEMP','employee')]:
                c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',
                    (code,code,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',main.hash_password(password)))
            employee=c.execute("SELECT id FROM employees WHERE code='QAEMP'").fetchone()['id']
            existing={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            assert not existing & set(json.loads((ROOT/'database/PHASE62_RETIRED_TABLES.json').read_text()))
        def auth(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':password})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        admin,staff=auth('QAADMIN'),auth('QAEMP')
        def req(method,path,body=None,headers=admin,status=200):
            r=client.request(method,'/api'+path,headers=headers,json=body)
            assert r.status_code==status,(method,path,r.status_code,r.text)
            return r.json()
        for path in ('/me/page-display-settings','/performance-v2/checkins','/training/enrollments/1/units'):
            req('GET',path,status=404)
        for kind in ('versions','milestones','allocations','learning-units','release-checklist','goal-dependencies'):
            req('GET',f'/feature-records/{kind}/parents',status=422)
        prefs=req('GET','/workforce/leave-coverage/preferences')
        assert 'default_department' not in prefs
        saved=req('PUT','/workforce/leave-coverage/preferences',{'show_holidays':False,'plan_status':'Planned','my_assignments_only':True})
        assert saved=={'show_holidays':False,'plan_status':'Planned','my_assignments_only':True}
        req('GET','/workforce/leave-coverage?month=2026-12')
        course=req('POST','/training/courses',{'title':'QA Course','category':'QA','duration_hours':1},status=201)['id']
        enrollment=req('POST','/training/enrollments',{'course_id':course},headers=staff,status=201)['id']
        req('PATCH',f'/training/enrollments/{enrollment}',{'status':'Completed'},headers=staff)
        assert any(r['id']==enrollment and r['status']=='Completed' for r in req('GET','/training/enrollments',headers=staff))
        goal=req('POST','/performance/goals',{'employee_id':employee,'title':'QA Goal','due_date':'2027-01-01'},status=201)['id']
        assert req('PATCH',f'/performance/goals/{goal}',{'progress':100},headers=staff)['status']=='Completed'
        for module in ('products','projects'):
            req('POST',f'/catalog/{module}',{'code':'QA-'+module,'name':'QA '+module},status=201)
            assert req('GET',f'/catalog/{module}')
        print('PASS: removed APIs/schema absent; retained planner settings, training enrollment completion, goal progress, product and project catalogs remain operational')
