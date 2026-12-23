"""Isolated HRIS import safety, workbook template and history tests."""
import io, os, re, tempfile
from pathlib import Path
from datetime import datetime, timezone
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test' or Path(__file__).with_name('.env').exists()):
    raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE=engine, JWT_SECRET='isolated-hris-safety-test-secret-1234567890-ABCDE', AI_COPILOT_GENERATION='0', AI_API_KEY='')
from fastapi.testclient import TestClient
from openpyxl import load_workbook

with tempfile.TemporaryDirectory() as d:
    os.environ['DATABASE_PATH']=str(Path(d)/'hris.sqlite')
    import main
    with TestClient(main.app) as client:
        def insert(conn,code,email,role='employee'):
            conn.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active)
                VALUES(?,?,?,?,?,?,?,?,?,1)''',(code,'Synthetic employee',email,role,'Engineer','Engineering','Hyderabad','2026-01-01',main.hash_password('SyntheticPassword123!')))
        with main.db() as c:
            c.execute("INSERT INTO departments(name,location) VALUES('Engineering','Hyderabad')")
            insert(c,'ADMIN-01','admin@example.invalid','admin');insert(c,'EMP-01','staff@example.invalid')
        def login(email):
            r=client.post('/api/auth/login',json={'email':email,'password':'SyntheticPassword123!'})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        admin=login('admin@example.invalid');staff=login('staff@example.invalid')
        base='/api/admin/data-quality/import';h={**admin,'x-filename':'employees.csv'}
        cfg=client.get(base+'/settings',headers=admin).json()
        cfg.update(duplicate_mode='skip',max_rows=5000,sheet_name='Employee data')
        assert client.put(base+'/settings',json=cfg,headers=admin).status_code==200
        r=client.get(base+'/template.xlsx',headers=admin);assert r.status_code==200,r.text
        book=load_workbook(io.BytesIO(r.content));assert book.active.title=='Employee data';assert book.active.freeze_panes=='A2';assert book.active.max_row==1
        assert list(next(book.active.values))==list(cfg['mapping']);book.close()
        assert client.get(base+'/template.xlsx',headers=staff).status_code==403
        assert client.put(base+'/settings',headers=admin,json={**cfg,'sheet_name':'bad:name'}).status_code==422
        assert client.put(base+'/settings',headers=admin,json={**cfg,'mapping':{**cfg['mapping'],'code':'=1+2'}}).status_code==422
        header='code,name,email,designation,department,location,join_date,role,work_mode\n'
        raw=(header+'NEW-01,First,first@example.invalid,Engineer,Engineering,Hyderabad,2026-01-01,,\nNEW-02,Second,second@example.invalid,Engineer,Engineering,Hyderabad,2026-01-01,,\n').encode()
        def preview(content):
            r=client.post(base+'/preview',headers=h,content=content);assert r.status_code==200,r.text;return r.json()
        def commit(content,token):
            return client.post(base+'/commit',headers={**h,'x-import-confirm':'IMPORT','x-import-preview-token':token},content=content)
        old=preview(raw);assert old['valid']==2
        # Another administrator creates one of the previewed identities; skip mode must not silently import a subset.
        with main.db() as c:insert(c,'NEW-01','first@example.invalid')
        stale=commit(raw,old['preview_token']);assert stale.status_code==409,stale.text
        with main.db() as c:assert c.execute("SELECT COUNT(*) FROM employees WHERE code='NEW-02'").fetchone()[0]==0
        fresh=preview(raw);assert fresh['valid']==1 and fresh['skipped_rows']==[2],fresh
        assert commit(raw,fresh['preview_token']).status_code==201
        assert commit(raw,fresh['preview_token']).status_code==409
        # Optional blank mapping cannot resolve an unnamed column.
        blank={**cfg,'mapping':{**cfg['mapping'],'role':'','work_mode':''}}
        assert client.put(base+'/settings',headers=admin,json=blank).status_code==200
        blankraw=(header.rstrip('\n')+',\nNEW-03,Third,third@example.invalid,Engineer,Engineering,Hyderabad,2026-01-01,,,admin\n').encode()
        assert preview(blankraw)['valid']==1
        # Alias resolution must not use one source column twice.
        collide={**cfg,'mapping':{**cfg['mapping'],'name':'employee_code'}}
        assert client.put(base+'/settings',headers=admin,json=collide).status_code==200
        r=client.post(base+'/preview',headers=h,content=raw.replace(b'code,name,',b'employee_code,name,'));assert r.status_code==422,r.text
        assert client.put(base+'/settings',headers=admin,json=cfg).status_code==200
        # Return all validation issues (not only the first 100), without writing employees.
        invalid=(header+''.join(f'ERR-{i},Example,bad{i}@example.invalid,Engineer,Missing,Hyderabad,2026-01-01,,\n' for i in range(125))).encode()
        bad=preview(invalid);assert bad['error_count']==125 and len(bad['errors'])==125 and not bad['preview_token'],bad
        extra=preview((header+'EXTRA,Extra,extra@example.invalid,Engineer,Engineering,Hyderabad,2026-01-01,,,unexpected\n').encode());assert extra['error_count']==1
        with main.db() as c:
            actor=c.execute("SELECT id FROM employees WHERE code='ADMIN-01'").fetchone()[0]
            for i in range(60):
                c.execute('''INSERT INTO hr_data_quality_import_history(filename,content_sha256,source_rows,created_rows,duplicate_rows,actor_id,created_at)
                VALUES(?,?,?,?,?,?,?)''',(f'test-{i}.csv','0'*64,1,1,0,actor,datetime.now(timezone.utc).isoformat()))
        first=client.get(base+'/history',headers=admin).json();assert len(first)==50
        second=client.get(base+'/history',params={'before_id':first[-1]['id']},headers=admin).json();assert len(second)==11 and second[0]['id']<first[-1]['id']
        assert client.get(base+'/history',params={'before_id':first[-1]['id']},headers=staff).status_code==403
        assert client.get(base+'/history',params={'before_id':0},headers=admin).status_code==422
        with main.db() as c:
            c.execute("UPDATE employees SET account_deleted_at=?,account_active=0 WHERE code='EMP-01'",(datetime.now(timezone.utc).isoformat(),))
        counts=client.get('/api/admin/setup/overview',headers=admin).json()['counts']
        assert counts['employees']==3 and counts['active_accounts']==2,counts
        print('PASS: signed row selection, stale import rejection, XLSX template, mapping validation, complete issue reports, history pagination and permissions')
