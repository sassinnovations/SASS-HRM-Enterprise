"""Real application/API storage regression using synthetic files and a simulated clamd."""
from __future__ import annotations

import base64
from io import BytesIO
import os
from pathlib import Path
import tempfile
import threading
from zipfile import ZipFile
from unittest.mock import patch

from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from openpyxl import Workbook
from file_upload_settings_test import ClamDHandler, Scanner


def run():
    with tempfile.TemporaryDirectory() as folder, Scanner(('127.0.0.1',0),ClamDHandler) as scanner:
        os.environ.update(DATABASE_PATH=str(Path(folder)/'docs.sqlite'),
                          VAULT_FERNET_KEY=Fernet.generate_key().decode(),
                          VAULT_AV_HOST='127.0.0.1', VAULT_AV_PORT=str(scanner.server_address[1]))
        worker=threading.Thread(target=scanner.serve_forever,daemon=True)
        worker.start()
        try:
            import main
            from document_attachments import MAX_BYTES
            with TestClient(main.app) as client:
                with main.db() as conn:
                    password='SyntheticDocsOnly123!'
                    for idx,role in ((1,'admin'),(3,'manager'),(2,'employee')):
                        conn.execute('''INSERT INTO employees(id,code,name,email,role,designation,department,location,work_mode,
                                        join_date,manager_id,password_hash,account_active) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,1)''',
                                     (idx,f'QA{idx}',f'QA {idx}',f'docs{idx}@example.test',role,'QA','QA','QA','On-site',
                                      '2026-01-01',3 if idx==2 else None,main.hash_password(password)))
                def session(idx):
                    r=client.post('/api/auth/login',json={'email':f'docs{idx}@example.test','password':password})
                    assert r.status_code==200, r.text
                    return {'Authorization': 'Bearer '+r.json()['token']}
                hr,owner,manager=map(session,(1,2,3))
                listing='/api/documents'
                pdf=b'%PDF-1.7\n% Synthetic test bytes\n%%EOF'
                def payload(filename='Agreement.pdf',data=pdf):
                    return {'employee_id':2,'title':'Example document','document_type':'Contract',
                            'attachment':{'filename':filename,'data_base64':base64.b64encode(data).decode()}}
                def post(body,headers=hr):
                    return client.post(listing,json=body,headers=headers)
                def file_path(doc_id):
                    return f'{listing}/{doc_id}/attachment/download'
                def rows(headers=owner):
                    return client.get(listing,headers=headers).json()

                assert post(payload(),{}).status_code==401
                assert post(payload(),owner).status_code==403
                assert post(payload(),manager).status_code==403
                assert post({**payload(),'employee_id':999}).status_code==422
                assert post(payload('bad.exe')).status_code==422
                assert post(payload('../bad.pdf')).status_code==422
                assert post(payload('not-a-pdf.pdf',b'Not PDF')).status_code==422
                assert post(payload('empty.txt',b'')).status_code==422
                assert post(payload('oversize.txt',b'a'*(MAX_BYTES+1))).status_code==413
                assert post(payload('virus.pdf',pdf+b'SIMULATED_VIRUS')).status_code==422
                bad=post({**payload(),'attachment':{'filename':'private.pdf','data_base64': ['private-file-bytes']}})
                assert bad.status_code==422 and 'private-file-bytes' not in bad.text
                with patch.dict(os.environ,{'VAULT_FERNET_KEY':''}):
                    assert post(payload()).status_code==503
                    legacy=post({'employee_id':2,'title':'Legacy metadata'}).json()['id']
                with patch.dict(os.environ,{'VAULT_AV_HOST':''}):
                    assert post(payload()).status_code==503
                assert [r['id'] for r in rows()]==[legacy]
                assert client.get(file_path(legacy),headers=owner).status_code==404

                name='Offer – 2026.pdf'
                reply=post(payload(name))
                assert reply.status_code==201,reply.text
                doc_id=reply.json()['id']
                with main.db() as conn:
                    stored=conn.execute('SELECT filename,byte_count,contents FROM document_attachments WHERE document_id=?',
                                        (doc_id,)).fetchone()
                    assert stored['filename']==name and stored['byte_count']==len(pdf)
                    assert pdf not in stored['contents'] and stored['contents'].startswith(b'SASSENC1:')
                    assert conn.execute('SELECT COUNT(*) FROM document_vault').fetchone()[0]==0
                assert rows()[0]['attachment_name']==name and rows()[0]['attachment_bytes']==len(pdf)
                assert 'contents' not in rows()[0] and rows(manager)==[]
                assert client.get(file_path(doc_id)).status_code==401
                assert client.get(file_path(doc_id),headers=manager).status_code==403
                for role in (hr,owner):
                    download=client.get(file_path(doc_id),headers=role)
                    assert download.content==pdf and download.status_code==200
                    assert download.headers['content-type']=='application/octet-stream'
                    assert download.headers['cache-control']=='private, no-store'
                    assert download.headers['x-content-type-options']=='nosniff'
                    assert download.headers['content-disposition']=="attachment; filename*=UTF-8''Offer%20%E2%80%93%202026.pdf"
                with patch.dict(os.environ,{'VAULT_FERNET_KEY':Fernet.generate_key().decode()}):
                    assert client.get(file_path(doc_id),headers=owner).status_code==409

                xlsx=BytesIO()
                workbook=Workbook()
                workbook.active['A1']='Synthetic employee workbook'
                workbook.save(xlsx)
                assert post(payload('Employees.XLSX',xlsx.getvalue())).status_code==201
                assert post(payload('Renamed.docx',xlsx.getvalue())).status_code==422
                malicious_ooxml=BytesIO()
                with ZipFile(malicious_ooxml,'w') as package:
                    for item in ZipFile(xlsx).infolist():
                        with ZipFile(xlsx) as original:
                            package.writestr(item,original.read(item))
                    package.writestr('xl/vbaProject.bin',b'synthetic disallowed part')
                assert post(payload('Macro renamed.xlsx',malicious_ooxml.getvalue())).status_code==422

                edit=client.patch(f'{listing}/{doc_id}',headers=hr,json={'title':'Updated agreement','document_type':'Contract'})
                assert edit.status_code==200 and client.get(file_path(doc_id),headers=owner).content==pdf
                review=client.post(f'{listing}/{doc_id}/review',headers=hr,json={'decision':'Verified'})
                assert review.status_code==200
                assert client.request('DELETE',f'{listing}/{doc_id}',headers=owner,json={'confirm':'DELETE'}).status_code==403
                with patch.dict(os.environ,{'VAULT_FERNET_KEY':'','VAULT_AV_HOST':''}):
                    assert client.request('DELETE',f'{listing}/{doc_id}',headers=hr,json={'confirm':'DELETE'}).status_code==200
                assert client.get(file_path(doc_id),headers=owner).status_code==404
                with main.db() as conn:
                    assert not conn.execute('SELECT 1 FROM document_attachments WHERE document_id=?',(doc_id,)).fetchone()
                    assert conn.execute('SELECT deleted_at FROM documents WHERE id=?',(doc_id,)).fetchone()[0]
                    assert conn.execute('SELECT COUNT(*) FROM document_review_events WHERE document_id=?',(doc_id,)).fetchone()[0]==1
                    events={r[0] for r in conn.execute("SELECT action FROM audit_events WHERE target=?",(f'document:{doc_id}',))}
                    assert {'document.attachment_uploaded','document.attachment_downloaded','document.attachment_deleted'}<=events
        finally:
            scanner.shutdown()
            worker.join()
    print('PASS: document registration and attachment scanning, encryption, allowed file types, role restrictions, downloads, edits and deletion')


if __name__=='__main__':
    run()
