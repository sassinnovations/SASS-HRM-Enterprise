"""Isolated HRIS history, worksheet discovery and canonical validation regression."""
import csv, io, os, re, tempfile
from pathlib import Path
from datetime import datetime, timezone
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test' or Path(__file__).with_name('.env').exists()):
    raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE=engine,JWT_SECRET='isolated-hris-management-test-secret-0123456789-ABCD', AI_COPILOT_GENERATION='0',AI_API_KEY='')
from fastapi.testclient import TestClient
from openpyxl import Workbook
with tempfile.TemporaryDirectory() as directory:
    os.environ['DATABASE_PATH']=str(Path(directory)/'test.sqlite')
    import main
    with TestClient(main.app) as client:
        with main.db() as c:
            c.execute("INSERT INTO departments(name,location) VALUES('Engineering','Hyderabad')")
            for code, name, email, role in [('ADM','History Admin','admin@example.invalid','admin'),('EMP','Staff','staff@example.invalid','employee')]:
                c.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)''',(code,name,email,role,'Engineer','Engineering','Hyderabad','2026-01-01',main.hash_password('SyntheticPassword123!')))
        def auth(email):
            r=client.post('/api/auth/login',json={'email':email,'password':'SyntheticPassword123!'})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        admin=auth('admin@example.invalid'); staff=auth('staff@example.invalid'); base='/api/admin/data-quality/import'
        book=Workbook();book.active.title='Instructions';book.create_sheet('Employee records');out=io.BytesIO();book.save(out);book.close()
        h={**admin,'x-filename':'employee.xlsx'}
        r=client.post(base+'/worksheets',headers=h,content=out.getvalue());assert r.status_code==200 and r.json()['worksheets']==['Instructions','Employee records'],r.text
        assert client.post(base+'/worksheets',headers={**staff,'x-filename':'employee.xlsx'},content=out.getvalue()).status_code==403
        assert client.post(base+'/worksheets',headers=h,content=b'broken').status_code==422
        h={**admin,'x-filename':'staff.csv'}
        assert client.post(base+'/worksheets',headers=h,content=b'x').status_code==422
        header='code,name,email,designation,department,location,join_date,role,work_mode\n'
        def preview(row):
            raw=(header+row+'\n').encode();r=client.post(base+'/preview',headers=h,content=raw);assert r.status_code==200,r.text;return raw,r.json()
        _,p=preview('BAD,   ,bad@example.invalid,Engineer,Engineering,Hyderabad,2026-01-01,,');assert p['error_count']==1 and not p['preview_token']
        raw,p=preview('NEW,Test User,new@example.invalid,Engineer,engineering,Hyderabad,2026-01-01,,');assert p['valid']==1 and p['sample'][0]['department']=='Engineering',p
        r=client.post(base+'/commit',headers={**h,'x-import-confirm':'IMPORT','x-import-preview-token':p['preview_token']},content=raw);assert r.status_code==201,r.text
        with main.db() as c:
            assert c.execute("SELECT department FROM employees WHERE code='NEW'").fetchone()[0]=='Engineering'
            actor=c.execute("SELECT id FROM employees WHERE code='ADM'").fetchone()[0]
            for i in range(55):
                c.execute('''INSERT INTO hr_data_quality_import_history(filename,content_sha256,source_rows,created_rows,duplicate_rows,actor_id,created_at) VALUES(?,?,?,?,?,?,?)''',(f'=batch_{i}.csv','0'*64,2,1,1,actor,datetime.now(timezone.utc).isoformat()))
        q={'search':'batch_','outcome':'with_skips'}
        rows=client.get(base+'/history',headers=admin,params=q).json();assert len(rows)==50 and rows[0]['actor_name']=='History Admin',rows
        older=client.get(base+'/history',headers=admin,params={**q,'before_id':rows[-1]['id']}).json();assert len(older)==5
        totals=client.get(base+'/history/summary',headers=admin,params=q).json();assert totals=={'batches':55,'source_rows':110,'created_rows':55,'skipped_rows':55},totals
        assert client.get(base+'/history/summary',headers=admin,params={'search':'%'}).json()['batches']==0
        assert client.get(base+'/history/summary',headers=admin,params={'outcome':'without_skips'}).json()['batches']==1
        report=client.get(base+'/history/export.csv',headers=admin,params=q);assert report.status_code==200,report.text
        exported=list(csv.DictReader(io.StringIO(report.content.decode('utf-8-sig'))));assert len(exported)==55 and exported[0]['filename'].startswith("'=batch_")
        for path in ['/history/summary','/history/export.csv']:
            assert client.get(base+path,headers=staff).status_code==403
            assert client.get(base+path).status_code==401
        with main.db() as c:
            assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='quality.import.history_exported'").fetchone()[0]==1
            c.execute("UPDATE employees SET account_deleted_at=?,account_active=0 WHERE code='EMP'",(datetime.now(timezone.utc).isoformat(),))
        counts=client.get('/api/admin/setup/overview',headers=admin).json()['counts'];assert counts['employees']==2 and counts['active_accounts']==1 and counts['inactive_accounts']==1 and counts['deleted_accounts']==1,counts
        print('PASS: worksheets, canonical department, whitespace validation, filtered history, pagination, summary, safe audit-logged export, permissions, workforce counts')
