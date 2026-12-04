"""Upload edge cases and configuration; only synthetic records and temporary SQLite."""
import base64
import io
import os
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from openpyxl import Workbook



def workbook(rows, alternate=False):
    w=Workbook()
    w.active.title='Default'
    for row in rows:
        w.active.append(row)
    if alternate:
        w.create_sheet('Employee input').append(['employee_code','work_email'])
        w['Employee input'].append(['SYN','example@example.invalid'])
    out=io.BytesIO()
    w.save(out)
    return out.getvalue()


with tempfile.TemporaryDirectory() as temp:
    os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite',
        JWT_SECRET='isolated-upload-audit-secret-012345678901234567890',
        DATABASE_PATH=str(Path(temp)/'uploads.sqlite'))
    import main
    import operations_v09
    with TestClient(main.app,raise_server_exceptions=False) as c:
        password='UploadSyntheticPassword123!'
        with main.db() as db:
            for i,role in enumerate(('admin','employee'),1):
                db.execute("""INSERT INTO employees
                    (id,code,name,email,role,designation,department,location,join_date,password_hash,account_active)
                    VALUES(?,?,?,?,?,'QA','QA','Test','2026-01-01',?,1)""",
                    (i,f'QA-{i}',f'Test {i}',f'test{i}@example.invalid',role,main.hash_password(password)))
            db.execute("INSERT INTO departments(name,location) VALUES('QA','Test')")
        def call(method,path,auth=None,expected=200,**kwargs):
            r=c.request(method,'/api'+path,headers=auth,**kwargs)
            assert r.status_code==expected,(method,path,r.status_code,r.text[:350])
            return r
        hr,staff=[{'Authorization':'Bearer '+call('POST','/auth/login',
           json={'email':f'test{i}@example.invalid','password':password}).json()['token']} for i in (1,2)]
        hris='/admin/data-quality/import'
        old=call('GET',hris+'/settings',hr).json()
        employees=workbook([['code','email'],['EX-83','example@example.invalid']],alternate=True)
        header={**hr,'X-Filename':'sample.xlsx'}
        preview=call('POST',hris+'/columns',header,content=employees,
                     params={'sheet_name':'Employee input','max_rows':1}).json()
        assert preview=={'columns':['employee_code','work_email'],'file_rows':1,'worksheet':'Employee input'}
        assert call('GET',hris+'/settings',hr).json()==old
        call('POST',hris+'/columns',header,422,content=employees,params={'sheet_name':'Missing'})
        call('POST',hris+'/columns',{**hr,'X-Filename':'sample.csv'},422,
             content=b'code,email\n"unclosed value,test@example.invalid')
        raw=b'code,name,email,designation,department,location,join_date\nEX-82,Test Staff,new@example.invalid,Engineer,QA,Test,2026-01-01\n'
        staff_file={**hr,'X-Filename':'staff.csv'}
        token=call('POST',hris+'/preview',staff_file,content=raw).json()['preview_token']
        assert token
        headers={**staff_file,'x-import-confirm':'IMPORT','x-import-preview-token':token}
        call('POST',hris+'/commit',{**headers,'X-Filename':'renamed.csv'},409,content=raw)
        assert call('POST',hris+'/commit',headers,201,content=raw).json()['created']==1

        job='/job-descriptions/import'
        good=workbook([['Job Posting Title','Description'],['QA Engineer','Maintains and tests software releases.']])
        output=io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(good)) as before,zipfile.ZipFile(output,'w') as after:
            for n in before.namelist():
                data=before.read(n)
                if n=='xl/worksheets/sheet1.xml':
                    data=data.replace(b'</worksheet>',b'')   # truncated saved worksheet
                after.writestr(n,data)
        call('POST',job+'/preview',{**hr,'X-Filename':'broken.xlsx'},422,content=output.getvalue())
        assert call('POST',job+'/preview',{**hr,'X-Filename':'valid.xlsx'},content=good).json()['valid_rows']==1

        master='/admin/excel/import/service_categories'
        blank=base64.b64encode(b'name,description\n').decode()
        valid=base64.b64encode(b'name,description\nSynthetic category,Test import\n').decode()
        call('POST',master+'/preview',hr,422,json={'filename':'master.csv','file_base64':blank})
        data={'filename':'master.csv','file_base64':valid}
        reviewed=call('POST',master+'/preview',hr,json=data).json()
        assert reviewed['valid_rows']==1,reviewed
        call('POST',master+'/commit',hr,409,json={**data,'filename':'renamed.csv','preview_token':reviewed['preview_token']})
        call('POST',master+'/commit',hr,201,json={**data,'preview_token':reviewed['preview_token']})

        endpoint='/admin/uploads/readiness'
        call('GET',endpoint,expected=401)
        call('GET',endpoint,staff,403)
        with patch.dict(os.environ,{'ATTENDANCE_PHOTO_ENABLED':'1','ATTENDANCE_PHOTO_FERNET_KEY':'bad-test-key',
            'ATTENDANCE_DEVICE_ENABLED':'1','ATTENDANCE_DEVICE_SECRETS_JSON':'not-json','VAULT_FERNET_KEY':''}):
            methods=call('GET','/attendance/methods',staff).json()
            assert methods['manual_enabled'] and not methods['photo_enabled'] and not methods['iris_enabled']
            assert 'invalid' in methods['photo_detail'] and 'invalid' in methods['device_detail']
            call('POST','/attendance/photo?consent=true',staff,503)
            r=call('GET',endpoint,hr)
            assert 'no-store' in r.headers['cache-control'] and 'bad-test-key' not in r.text
            workflows={row['key']:row for row in r.json()['workflows']}
            assert len(workflows)==9 and workflows['jd']['max_rows']==1_000_000
            assert workflows['hris']['max_rows']==old['max_rows']
            assert workflows['document-register']['status']==workflows['vault']['status']==workflows['attendance']['status']=='Not enabled'
        class MockFragments:
            def __init__(self,*fragments): self.fragments=iter(fragments)
            def recv(self,_limit): return next(self.fragments,b'')
        assert operations_v09._clamd_reply(MockFragments(b'PO',b'NG\0'))==b'PONG'
        try:
            operations_v09._clamd_reply(MockFragments(b'partial'))
            raise AssertionError('Incomplete scanner status must fail closed')
        except OSError:
            pass
print('PASS: draft worksheet inspection, strict CSV, corrupt XLSX, review binding, empty master upload, file readiness, attendance setting failure isolation and fragmented scanner reply')
