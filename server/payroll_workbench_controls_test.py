"""Isolated payroll-readiness and correction workflow regression: never uses live employee data."""
import os
import tempfile
from pathlib import Path
os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite',
                  JWT_SECRET='isolated-payroll-controls-secret-more-than-forty-characters',
                  PAYROLL_PUBLICATION_ENABLED='1',PAYROLL_DUAL_APPROVAL_ENABLED='1')
from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory(prefix='sass-payroll-controls-') as workspace:
    os.environ['DATABASE_PATH']=str(Path(workspace)/'test.db')
    import main
    with TestClient(main.app) as client:
        password='SafePayrollControlsTest!123'
        with main.db() as c:
            for code,name,role in [('HR1','HR Approval One','admin'),('HR2','HR Approval Two','admin'),('STAFF','Sample Staff Member','employee')]:
                c.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active)
                    VALUES(?,?,?,?,?,?,?,?,?,1)''',(code,name,f'{code.lower()}@sass.invalid',role,'Analyst','Test','Test','2026-01-01',main.hash_password(password)))
            emp=c.execute("SELECT id FROM employees WHERE code='STAFF'").fetchone()['id']
        def session(code):
            response=client.post('/api/auth/login',json={'email':f'{code.lower()}@sass.invalid','password':password})
            assert response.status_code==200,response.text
            return {'Authorization':'Bearer '+response.json()['token']}
        hr1,hr2,staff=session('HR1'),session('HR2'),session('STAFF')
        before=client.get('/api/payroll-v2/preflight?month=2026-10',headers=hr1)
        assert before.status_code==200,before.text
        assert before.json()['can_create_draft'] is False
        assert before.json()['issues'][0]['code']=='no_salary_packages'
        assert client.get('/api/payroll-v2/preflight?month=2026-10',headers=staff).status_code==403
        assert client.get('/api/payroll-v2/preflight?month=2028-10',headers=hr1).status_code==422
        package={'employee_id':emp,'basic':20000,'hra':5000,'allowance':4000,'esi_enabled':False,'tax_regime':'new',
                 'tds_mode':'manual','monthly_tds':1000,'pf_enabled':False}
        uri=f'/api/payroll-v2/salary-packages/{emp}'
        assert client.put(uri,headers=hr1,json=package).status_code==200
        settings=client.get('/api/compensation/settings',headers=hr1).json()['settings']
        assert client.put('/api/compensation/settings',headers=hr1,json={**settings,'payroll_cutoff_day':27}).status_code==200
        # Verify actual HR source tables are scoped to the selected month, including spanning leave.
        with main.db() as c:
            removed=c.execute("INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active,account_deleted_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",('REMOVED','Deleted test employee','removed@sass.invalid','employee','Analyst','Test','Test','2026-01-01',main.hash_password(password),1,'2026-10-01')).lastrowid
            c.execute("INSERT INTO salary_packages(employee_id,basic,hra,allowance,updated_by,updated_at) VALUES(?,?,?,?,?,?)",(removed,90000,0,0,emp,'2026-10-01'))
            c.execute("INSERT INTO attendance(employee_id,day,status) VALUES(?,?,'Present')",(removed,'2026-10-05'))
            c.execute("INSERT INTO attendance(employee_id,day,status) VALUES(?,?,'Present')",(emp,'2026-10-05'))
            c.execute("INSERT INTO attendance(employee_id,day,status) VALUES(?,?,'Present')",(emp,'2026-09-30'))
            c.execute("INSERT INTO attendance_corrections(employee_id,work_day,proposed_in,proposed_out,reason,status,created_at) VALUES(?,?,?,?,?,?,?)",(emp,'2026-10-05','09:00','18:00','Test correction','Pending','2026-10-06'))
            c.execute("INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at) VALUES(?,?,?,?,?,?,?,?)",(emp,'2026-09-30','2026-10-02','Annual','Test leave',3,'Approved','2026-09-15'))
            c.execute("INSERT INTO timesheet_entries(employee_id,work_day,project,hours,status,created_at) VALUES(?,?,?,?,?,?)",(emp,'2026-10-07','Test',8,'Submitted','2026-10-07'))
            expense=c.execute("INSERT INTO expenses(employee_id,title,amount,category,status,created_at) VALUES(?,?,?,?,?,?)",(emp,'Test expense',100,'Travel','Approved','2026-11-01')).lastrowid
            c.execute("INSERT INTO expense_claim_details(expense_id,expense_date,updated_at) VALUES(?,?,?)",(expense,'2026-10-07','2026-11-01'))
        ready=client.get('/api/payroll-v2/preflight?month=2026-10',headers=hr1).json()
        evidence=next(x for x in ready['preparation']['employees'] if x['employee_id']==emp)
        assert evidence['attendance_records']==evidence['present_records']==1
        assert evidence['pending_corrections']==evidence['approved_leave']==evidence['open_timesheets']==evidence['approved_expenses']==1
        assert evidence['saved_adjustment']==0 and evidence['configured']==1
        assert ready['preparation']['review_cutoff_day']==27
        assert all(x['employee_id']!=removed for x in ready['preparation']['employees'])
        assert ready['preparation']['totals']['attendance_records']==1
        assert client.put(f'/api/payroll-v2/adjustments/{removed}/2026-10',headers=hr1,json={'employee_id':removed,'month':'2026-10'}).status_code==409
        assert ready['totals']['net']==28000,ready['totals']  # no unapproved automatic salary changes
        nov=client.get('/api/payroll-v2/preflight?month=2026-11',headers=hr1).json()['preparation']['totals']
        assert all(v==0 for v in nov.values()),nov

        assert ready['configured_employee_count']==1 and ready['missing_salary_package_count']==2
        assert ready['can_create_draft'] is True and ready['calculated_employee_count']==1
        required=client.get('/api/payroll-v2/preflight?month=2026-10&require_all=true',headers=hr1).json()
        assert required['can_create_draft'] is False and any(x['code']=='missing_packages' and x['level']=='blocker' for x in required['issues'])
        manual=client.get('/api/payroll-v2/preflight?month=2028-02&manual_only=true',headers=hr1)
        assert manual.status_code==200,manual.text
        assert manual.json()['can_create_draft'] and manual.json()['manual_only'] is True
        assert client.get('/api/payroll-v2/preflight?month=2028-02&manual_only=true&require_all=true',headers=hr1).json()['can_create_draft'] is False
        # Preview tokens bind the exact computed roster and period options.
        token=ready['preview_token']
        assert len(token)==64
        assert client.post('/api/payroll-v2/runs',headers=hr1,json={'month':'2026-11','expected_preview_token':token}).status_code==409
        assert client.put(uri,headers=hr2,json={**package,'basic':21000}).status_code==200
        stale=client.post('/api/payroll-v2/runs',headers=hr1,json={'month':'2026-10','expected_preview_token':token})
        assert stale.status_code==409 and 'readiness preview' in stale.json()['detail'],stale.text
        assert not client.get('/api/payroll-v2/runs',headers=hr1).json()
        assert client.put(uri,headers=hr2,json=package).status_code==200
        refreshed=client.get('/api/payroll-v2/preflight?month=2026-10',headers=hr1).json()
        create=client.post('/api/payroll-v2/runs',headers=hr1,json={'month':'2026-10','expected_preview_token':refreshed['preview_token']})
        assert create.status_code==201,create.text
        run_id=create.json()['id'];path=f'/api/payroll-v2/runs/{run_id}'
        original=client.get(path,headers=hr1).json()
        assert original['draft_out_of_date'] is False
        # Changes on Draft are allowed but an explicit recalc is mandatory.
        adjustment={'employee_id':emp,'month':'2026-10','bonus':2500,'days_worked':31,'payable_days':31}
        adj_path=f'/api/payroll-v2/adjustments/{emp}/2026-10'
        first_save=client.put(adj_path,headers=hr1,json={**adjustment,'expected_updated_at':''})
        assert first_save.status_code==200,first_save.text
        stamp=first_save.json()['updated_at']
        assert client.put(adj_path,headers=hr2,json={**adjustment,'bonus':9999,'expected_updated_at':''}).status_code==409
        second_save=client.put(adj_path,headers=hr2,json={**adjustment,'expected_updated_at':stamp})
        assert second_save.status_code==200,second_save.text
        assert client.put(adj_path,headers=hr1,json={**adjustment,'bonus':9999,'expected_updated_at':stamp}).status_code==409
        assert client.put(adj_path,headers=staff,json=adjustment).status_code==403
        saved=client.get('/api/payroll-v2/adjustments',headers=hr1).json()
        assert saved[0]['bonus']==2500 and saved[0]['updated_at']==second_save.json()['updated_at']
        assert client.get('/api/payroll-v2/preflight?month=2026-10',headers=hr1).json()['preparation']['totals']['saved_adjustment']==1
        assert client.get(path,headers=hr1).json()['draft_out_of_date'] is True
        stale_review=client.post(path+'/transition',headers=hr1,json={'action':'review','reviewed':True,'note':'Reviewed calculation values', 'checklist': {'roster':True,'adjustments':True,'statutory':True}})
        assert stale_review.status_code==409 and 'Recalculate' in stale_review.json()['detail']
        assert client.post(path+'/recalculate',headers=staff,json={'confirm':'RECALCULATE','reason':'Correct the bonus'}).status_code==403
        assert client.post(path+'/recalculate',headers=hr1,json={'confirm':'RECALCULATE','reason':' short '}).status_code==422
        recalculated=client.post(path+'/recalculate',headers=hr1,json={'confirm':'RECALCULATE','reason':'Bonus corrected after draft review'})
        assert recalculated.status_code==200,recalculated.text
        assert recalculated.json()['employee_count']==1
        changed=client.get(path,headers=hr1).json()
        assert changed['draft_out_of_date'] is False
        assert changed['items'][0]['gross']>original['items'][0]['gross']
        assert changed['review_token']!=original['review_token']
        stale_token=client.post(path+'/transition',headers=hr1,json={'action':'review','reviewed':True,'note':'Reviewed previous snapshot','checklist':{'roster':True,'adjustments':True,'statutory':True},'expected_review_token':original['review_token']})
        assert stale_token.status_code==409 and 'snapshot changed' in stale_token.json()['detail']
        assert changed['manual_pending_count']==0
        # Stale destructive operations must not discard newer calculations.
        assert client.post(path+'/recalculate',headers=hr2,json={'confirm':'RECALCULATE','reason':'Stale recalculation test','expected_review_token':original['review_token']}).status_code==409
        assert client.request('DELETE',path,headers=hr2,json={'confirm':'DELETE','reason':'Stale deletion test','expected_review_token':original['review_token']}).status_code==409
        assert client.get(path,headers=hr1).json()['review_token']==changed['review_token']
        import csv,io
        exported=client.get(path+'/export.csv',headers=hr1)
        assert exported.headers['cache-control']=='no-store, private'
        row=next(csv.DictReader(io.StringIO(exported.text)))
        assert round(float(row['Total earnings'])-float(row['Total deductions']),2)==float(row['Net'])
        assert 'Reimbursements' in row
        assert client.get(path+'/export.csv',headers=staff).status_code==403

        assert client.post(path+'/transition',headers=hr1,json={'action':'review','reviewed':True,'note':'Reviewed sample salaries','checklist':{'roster':True,'adjustments':False,'statutory':True}}).status_code==422
        complete={'roster':True,'adjustments':True,'statutory':True}
        assert client.post(path+'/transition',headers=hr1,json={'action':'review','reviewed':True,'note':'Reviewed salary, attendance, deductions', 'checklist':complete,'expected_review_token':changed['review_token']}).status_code==200
        assert client.post(path+'/recalculate',headers=hr1,json={'confirm':'RECALCULATE','reason':'Correcting reviewed salary'}).status_code==409
        assert client.post(path+'/transition',headers=hr1,json={'action':'publish','reviewed':True}).status_code==409 # dual control
        assert any('different authorized' in b for b in client.get(path,headers=hr1).json()['publication_blockers'])
        assert client.get(path,headers=hr2).json()['publication_blockers']==[]
        os.environ['PAYROLL_PUBLICATION_ENABLED']='0'
        try:
            assert any('disabled' in b for b in client.get(path,headers=hr2).json()['publication_blockers'])
        finally:os.environ['PAYROLL_PUBLICATION_ENABLED']='1'
        reviewed=client.get(path,headers=hr2).json()
        assert client.post(path+'/transition',headers=hr2,json={'action':'publish','reviewed':True,'expected_review_token':changed['review_token']}).status_code==409
        assert client.post(path+'/transition',headers=hr2,json={'action':'publish','reviewed':True,'note':'Independent finance approval','expected_review_token':reviewed['review_token']}).status_code==200
        assert client.post(path+'/reopen',headers=hr2,json={'confirm':'REOPEN','reason':'Try to edit published payroll'}).status_code==409
        export=client.get('/api/payroll-v2/my-statements/2026-10/export.csv',headers=staff)
        assert export.status_code==200 and b'SIMULATED PAY STATEMENT' in export.content
        assert client.get('/api/payroll-v2/my-statements/2026-11/export.csv',headers=staff).status_code==404
        assert client.get(path+'/history',headers=staff).status_code==403
        history=client.get(path+'/history',headers=hr2).json()
        assert {'created','recalculated','review','publish'}<=set(e['action'] for e in history)
        assert any('Reviewed salary' in r['note'] for r in history)
        # The next period highlights significant movement compared to published October.
        nov_adj={'employee_id':emp,'month':'2026-11','bonus':40000,'days_worked':30,'payable_days':30}
        assert client.put(f'/api/payroll-v2/adjustments/{emp}/2026-11',headers=hr1,json=nov_adj).status_code==200
        next_run=client.post('/api/payroll-v2/runs',headers=hr1,json={'month':'2026-11'})
        assert next_run.status_code==201,next_run.text
        nov_path=f'/api/payroll-v2/runs/{next_run.json()["id"]}'
        comparison=client.get(nov_path,headers=hr1).json()
        assert comparison['comparison_period']=='2026-10'
        assert comparison['flagged_variance_count']==1
        assert comparison['variance'][0]['difference']>1000
        assert client.post(nov_path+'/transition',headers=hr1,json={'action':'review','reviewed':True,'note':'Reviewed variance and approvals','checklist':complete}).status_code==200
        # Even an independent publisher may not publish a reviewed snapshot after its salary inputs change.
        assert client.put(uri,headers=hr1,json={**package,'allowance':6000}).status_code==200
        stale_publish=client.post(nov_path+'/transition',headers=hr2,json={'action':'publish','reviewed':True})
        assert stale_publish.status_code==409 and 'changed after review' in stale_publish.json()['detail']
        assert client.post(nov_path+'/reopen',headers=hr1,json={'confirm':'REOPEN','reason':'Review found unusual payment','expected_review_token':comparison['review_token']}).status_code==409
        current=client.get(nov_path,headers=hr1).json()
        assert client.post(nov_path+'/reopen',headers=hr1,json={'confirm':'REOPEN','reason':'Review found unusual payment','expected_review_token':current['review_token']}).status_code==200
        assert client.get(nov_path,headers=hr1).json()['run']['status']=='Draft'
        # Existing run can be deleted, and all run events are removed without deleting employee records.
        result=client.request('DELETE',nov_path,headers=hr1,json={'confirm':'DELETE','reason':'Delete draft after adjustment review','expected_review_token':client.get(nov_path,headers=hr1).json()['review_token']})
        assert result.status_code==200,result.text
        with main.db() as c:
            assert c.execute('SELECT COUNT(*) FROM payroll_run_events_v2 WHERE run_id=?',(next_run.json()['id'],)).fetchone()[0]==0
            assert c.execute('SELECT COUNT(*) FROM employees').fetchone()[0]==4
    ui=(Path(__file__).resolve().parent.parent/'web/src/PayrollExtra.tsx').read_text()
    assert 'Payroll readiness' in ui and 'Recalculate draft' in ui and 'HR review checklist' in ui
print('PASS payroll controls: readiness, draft edits, stale prevention, recalculation, audit history, dual approval, variance, personal exports and role restrictions')
