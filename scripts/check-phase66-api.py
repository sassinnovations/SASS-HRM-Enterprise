"""Synthetic authenticated API test of the cleaned app; never opens an existing database."""
import os, sys, tempfile, json
from pathlib import Path
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
assert not (ROOT/'server/.env').exists() and not (ROOT/'.env').exists(), 'Use a clean test copy.'
sys.path.insert(0,str(ROOT/'server'))
with tempfile.TemporaryDirectory(prefix='phase66-api-') as tmp:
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
            assert not existing & set(json.loads((ROOT/'database/PHASE62_RETIRED_TABLES.json').read_text()) + json.loads((ROOT/'database/PHASE65_RETIRED_TABLES.json').read_text()) + json.loads((ROOT/'database/PHASE66_RETIRED_TABLES.json').read_text()))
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
        for path in ('/admin/excel/export/employees.xlsx','/import-privacy-controls/mappings','/personnel-reviews/contacts/1','/personnel-reviews/transfers/1','/personnel-reviews/contracts/1','/personnel-reviews/probation/1','/personnel-reviews/authorization-evidence/1','/personnel-reviews/skill-gaps/1','/personnel-reviews/policy-exceptions/1','/personnel-reviews/exit-interviews/1','/policies/1/revisions','/report-quality/definitions','/report-schedule/1','/request-desk/requests/1/satisfaction'):
            req('GET',path,status=404)
        for kind in ('cost-centers','work-locations','business-days','task-dependencies','sla-pauses','certificates','education-records','license-renewals','position-history','skill-assessments','onboarding-equipment','orientation','knowledge-transfer','access-revocation'):
            req('GET',f'/feature-records/{kind}/parents',status=422)
        policy=req('POST','/policies',{'title':'QA policy','category':'QA','content':'Original policy content for QA'},status=201)['id']
        req('PATCH',f'/policies/{policy}',{'title':'QA policy','category':'QA','content':'Updated policy content for QA','expected_revision':1})
        assert req('GET','/policies')
        for path in ('/admin/excel/catalog','/personnel-reviews/parents/employees','/report-quality/checks','/feature-records/warranties/parents'):
            req('GET',path)
        workbook=client.get('/api/admin/excel/database.xlsx?limit=10',headers=admin)
        assert workbook.status_code==200 and workbook.content.startswith(b'PK'),workbook.status_code
        from datetime import date,timedelta
        future=(date.today()+timedelta(days=30)).isoformat()
        task=req('POST','/tasks',{'title':'QA HR task','assignee_id':employee,'due_date':future},status=201)['id']
        assert req('PATCH',f'/tasks/{task}',{'status':'Completed'})['status']=='Completed'
        onboard=req('POST','/onboarding',{'employee_id':employee,'title':'QA onboarding','due_date':future},status=201)['id']
        assert req('PATCH',f'/onboarding/{onboard}',{'status':'Completed'},headers=staff)['status']=='Completed'
        asset=req('POST','/assets',{'employee_id':employee,'asset_name':'QA laptop','serial_number':'QA-SERIAL'},status=201)['id']
        req('POST',f'/assets/{asset}/lifecycle',{'action':'Return','note':'QA return'})
        category=req('POST','/request-desk/categories',{'name':'QA service type'},status=201)['id']
        service=req('POST','/request-desk/requests',{'category_id':category,'subject':'QA service','details':'Synthetic service test.'},headers=staff,status=201)['id']
        req('POST',f'/request-desk/requests/{service}/decision',{'status':'In Progress'})
        req('POST',f'/request-desk/requests/{service}/decision',{'status':'Fulfilled','hr_response':'Resolved in test'})
        exit_id=req('POST','/offboarding',{'last_working_day':future,'reason':'Synthetic offboarding'},headers=staff,status=201)['id']
        req('PATCH',f'/offboarding/{exit_id}',{'status':'Under Review'})
        req('PATCH',f'/offboarding/{exit_id}',{'status':'Approved'})
        req('PATCH',f'/offboarding/{exit_id}',{'status':'Closed'},status=409)
        # New retirement: all specific former endpoints, including lookup endpoints.
        for path in ('/personnel-reviews/missing-punch/1','/personnel-reviews/manual-punch-approvals/1','/personnel-reviews/roster-change-reviews/1','/personnel-reviews/roster-parents/1','/personnel-reviews/payslip-disputes/1','/personnel-reviews/payslip-dispute-parents/1','/personnel-reviews/mobility-applications/1','/personnel-reviews/mobility-review-parents/1','/benefits/enrollments/1/history'):
            req('GET',path,status=404)
        for kind in ('benefit-rules','shift-availability'):
            req('GET',f'/feature-records/{kind}/parents',status=422)
        day=(date.today()-timedelta(days=1)).isoformat()
        # Verify employee correction still writes the attendance record.
        corr=req('POST','/attendance/corrections',{'work_day':day,'proposed_in':'09:00','proposed_out':'17:00','reason':'Synthetic correction test'},headers=staff,status=201)['id']
        assert req('POST',f'/attendance/corrections/{corr}/decision',{'decision':'Approved','note':'Test approved'})['attendance_updated']
        with main.db() as c:
            att=c.execute('SELECT check_in,check_out,status FROM attendance WHERE employee_id=? AND day=?',(employee,day)).fetchone()
            assert att['check_in']=='09:00' and att['check_out']=='17:00' and att['status']=='Present'
            c.execute('INSERT INTO payslips(employee_id,month,gross,deductions) VALUES(?,?,?,?)',(employee,'2026-01',10000,100))
        assert any(p['gross']==10000 for p in req('GET','/payroll',headers=staff))
        over=req('POST',f'/personnel-reviews/overtime/{employee}',{'work_day':day,'minutes_requested':60,'reason':'QA overtime'},status=201)['id']
        req('PUT',f'/personnel-reviews/overtime/{employee}/{over}',{'status':'Approved','review_note':'QA reviewed'})
        shift=req('POST','/shifts',{'name':'QA shift','start_time':'09:00','end_time':'17:00','location':'QA'},status=201)['id']
        assign=req('POST','/schedule',{'employee_id':employee,'shift_id':shift,'work_day':future},status=201)['id']
        assert any(p['id']==assign for p in req('GET','/schedule',headers=staff))
        # Keep actual benefit enrollment AND separately stored HR verification.
        plan=req('POST','/benefits/plans',{'name':'QA benefit','category':'QA','description':'Synthetic benefit plan for testing'},status=201)['id']
        bid=req('POST','/benefits/enrollments',{'plan_id':plan},headers=staff,status=201)['id']
        req('POST',f'/compensation/benefits/{bid}/verify',{'decision':'Verified','notes':'Verified in QA'})
        assert any(p['enrollment_id']==bid and p['last_review']=='Verified' for p in req('GET','/compensation/benefits/verification'))
        assert req('POST',f'/benefits/enrollments/{bid}/cancel',headers=staff)['status']=='Cancelled'
        assert any(p['id']==bid and p['status']=='Cancelled' for p in req('GET','/benefits/enrollments',headers=staff))
        assert req('POST','/benefits/enrollments',{'plan_id':plan},headers=staff,status=201)['id']==bid
        # Preserve actual recruitment and career plan and timesheet history.
        jid=req('POST','/recruitment/jobs',{'title':'QA opening','department':'QA','location':'QA'},status=201)['id']
        assert any(p['id']==jid for p in req('GET','/recruitment/jobs'))
        req('GET','/career/plans',headers=staff)
        tid=req('POST','/timesheets',{'work_day':day,'project':'QA project','hours':2},headers=staff,status=201)['id']
        assert req('GET',f'/timesheets/{tid}/history',headers=staff)
        print('PASS: 8 newly retired tables absent; retired APIs rejected; attendance correction, overtime, shifts, historical payroll, benefit enrollment/review/cancellation/re-enrollment, recruitment, career and timesheet history preserved')
        print('PASS: retained tasks, onboarding, asset return, service resolution and core exit clearance safeguard')
        print('PASS: Phase 65 retired routes and schema absent; policy create/edit, Excel workbook, HRIS and quality checks remain available')
        print('PASS: removed APIs/schema absent; retained planner settings, training enrollment completion, goal progress, product and project catalogs remain operational')
