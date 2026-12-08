"""v2.0 isolated permission and mutation tests. Synthetic account records; never connect to real MySQL."""
import os, sqlite3, tempfile
from pathlib import Path
os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite', JWT_SECRET='employee-services-test-secret-string-over-40-characters-abc123')
from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory() as path:
    os.environ['DATABASE_PATH'] = str(Path(path) / 'isolated-services.db')
    # Older deployed schema: startup must add the marker without dropping any register rows.
    with sqlite3.connect(os.environ['DATABASE_PATH']) as legacy:
        legacy.execute("CREATE TABLE documents (id INTEGER PRIMARY KEY,employee_id INTEGER NOT NULL,title TEXT NOT NULL,document_type TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Pending',created_at TEXT NOT NULL)")
        legacy.execute("INSERT INTO documents VALUES(1,2,'Legacy receipt','HR Form','Pending','2026-01-01')")
    import main
    with TestClient(main.app) as c:
        with main.db() as db:
            for code,name,mail,role in [
                ('H1','Test HR','hr@example.invalid','admin'),
                ('E1','Synthetic One','one@example.invalid','employee'),
                ('E2','Synthetic Two','two@example.invalid','employee'),
                ('M1','Synthetic Manager','manager@example.invalid','manager'),
            ]:
                db.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active)
                    VALUES(?,?,?,?,?,?,?,?,?,1)''', (code,name,mail,role,'Analyst','Engineering','Chennai','2026-01-01',main.hash_password('SyntheticTestPass123!')))
        users={}
        for key in ('hr','one','two','manager'):
            res=c.post('/api/auth/login',json={'email':f'{key}@example.invalid','password':'SyntheticTestPass123!'})
            assert res.status_code==200,(key,res.text)
            users[key]={'Authorization':'Bearer '+res.json()['token']}
        def get(w,path):return c.get('/api'+path,headers=users[w])
        def post(w,path,data):return c.post('/api'+path,headers=users[w],json=data)
        def put(w,path,data):return c.put('/api'+path,headers=users[w],json=data)
        asset=post('hr','/assets',{'employee_id':2,'asset_name':'Synthetic laptop','serial_number':'TEST-ASSET-100'})
        assert asset.status_code==201,asset.text
        aid=asset.json()['id']
        assert post('one',f'/assets/{aid}/lifecycle',{'action':'Return'}).status_code==403
        assert get('two',f'/assets/{aid}/lifecycle').status_code==403
        assert post('hr',f'/assets/{aid}/lifecycle',{'action':'Restore to service'}).status_code==409
        assert post('hr',f'/assets/{aid}/lifecycle',{'action':'Transfer','new_employee_id':2}).status_code==422
        assert post('hr',f'/assets/{aid}/lifecycle',{'action':'Send for repair','note':'Routine repair'}).json()['status']=='Maintenance'
        assert post('hr',f'/assets/{aid}/lifecycle',{'action':'Return'}).json()['status']=='Returned'
        assert post('hr',f'/assets/{aid}/lifecycle',{'action':'Transfer','new_employee_id':3}).status_code==409
        assert post('hr',f'/assets/{aid}/lifecycle',{'action':'Reassign','new_employee_id':3}).json()['employee_id']==3
        assert get('one','/assets').json()==[]
        assert len(get('two','/assets').json())==1
        assert get('one',f'/assets/{aid}/lifecycle').status_code==403
        assert len(get('two',f'/assets/{aid}/lifecycle').json())==3
        assert 'note' not in str(get('two',f'/assets/{aid}/lifecycle').json())
        assert len(get('hr',f'/assets/{aid}/lifecycle').json())==3
        assert get('one','/documents').json()[0]['title']=='Legacy receipt'
        with main.db() as db:
            assert db.execute('SELECT deleted_at FROM documents WHERE id=1').fetchone()['deleted_at'] is None
        assert post('hr','/documents',{'employee_id':2,'title':'   '}).status_code==422
        doc=post('hr','/documents',{'employee_id':2,'title':'Synthetic compliance receipt','document_type':'Compliance'})
        assert doc.status_code==201,doc.text
        did=doc.json()['id']
        assert post('one',f'/documents/{did}/review',{'decision':'Verified'}).status_code==403
        assert get('two',f'/documents/{did}/reviews').status_code==403
        assert post('hr',f'/documents/{did}/review',{'decision':'Rejected','note':'x'}).status_code==422
        assert post('hr',f'/documents/{did}/review',{'decision':'Verified','expires_on':'2020-01-01'}).status_code==422
        assert post('hr',f'/documents/{did}/review',{'decision':'Rejected','note':'Missing document reference'}).status_code==200
        assert post('hr',f'/documents/{did}/review',{'decision':'Verified','expires_on':'2028-08-01'}).status_code==200
        assert get('one','/documents').json()[0]['status']=='Verified'
        assert len(get('one',f'/documents/{did}/reviews').json())==2
        assert 'Missing document reference' not in str(get('one',f'/documents/{did}/reviews').json())
        assert get('hr',f'/documents/{did}/reviews').json()[1]['note']=='Missing document reference'
        path=f'/api/documents/{did}'
        def patch_doc(actor,payload):
            return c.patch(path,headers=users[actor],json=payload)
        def delete_doc(actor,payload):
            return c.request('DELETE',path,headers=users[actor],json=payload)
        edit={'title':'  Updated synthetic receipt  ','document_type':'Certificate'}
        assert c.patch(path,json=edit).status_code==401
        assert c.request('DELETE',path,json={'confirm':'DELETE'}).status_code==401
        for actor in ('one','two','manager'):
            assert patch_doc(actor,edit).status_code==403
            assert delete_doc(actor,{'confirm':'DELETE'}).status_code==403
        assert patch_doc('hr',{'title':'   ','document_type':'Certificate'}).status_code==422
        assert patch_doc('hr',{**edit,'document_type':'Invalid'}).status_code==422
        assert patch_doc('hr',{**edit,'employee_id':3}).status_code==422
        assert patch_doc('hr',{**edit,'status':'Verified'}).status_code==422
        assert patch_doc('hr',{'title':'Synthetic compliance receipt','document_type':'Compliance'}).json()['status']=='Verified'
        assert patch_doc('hr',edit).json()['status']=='Pending'
        revised=get('one','/documents').json()[0]
        assert revised['title']=='Updated synthetic receipt' and revised['document_type']=='Certificate'
        assert revised['employee_id']==2 and revised['status']=='Pending' and 'deleted_at' not in revised
        assert get('two','/documents').json()==[]
        assert len(get('hr',f'/documents/{did}/reviews').json())==2
        assert delete_doc('hr',{}).status_code==422
        assert delete_doc('hr',{'confirm':'CANCEL'}).status_code==422
        assert get('hr','/admin/employee-services/summary').json()['documents_pending']==2
        assert delete_doc('hr',{'confirm':'DELETE'}).json()['status']=='deleted'
        assert delete_doc('hr',{'confirm':'DELETE'}).status_code==404
        assert patch_doc('hr',edit).status_code==404
        assert post('hr',f'/documents/{did}/review',{'decision':'Verified'}).status_code==404
        assert get('one',f'/documents/{did}/reviews').status_code==404
        assert [row['id'] for row in get('hr','/documents').json()]==[1]
        assert [row['id'] for row in get('one','/documents').json()]==[1]
        assert get('hr','/admin/employee-services/summary').json()['documents_pending']==1
        with main.db() as db:
            saved=db.execute('SELECT title,employee_id,deleted_at FROM documents WHERE id=?',(did,)).fetchone()
            assert saved['title']=='Updated synthetic receipt' and saved['employee_id']==2 and saved['deleted_at']
            assert db.execute('SELECT COUNT(*) FROM document_review_events WHERE document_id=?',(did,)).fetchone()[0]==2
            events=db.execute("SELECT action,details FROM audit_events WHERE target=? AND action IN ('document.updated','document.deleted') ORDER BY id",(f'document:{did}',)).fetchall()
            assert [(e['action'],e['details']) for e in events]==[
                ('document.updated','title,document_type'),
                ('document.deleted','Removed from active register; review history retained'),
            ]

        assert get('one','/me/preferences').json()['density']=='Comfortable'
        assert put('one','/me/preferences',{'density':'Compact','date_format':'YYYY-MM-DD','reduce_motion':True}).status_code==200
        assert get('one','/me/preferences').json()['reduce_motion'] is True
        assert get('two','/me/preferences').json()['density']=='Comfortable'
        assert put('one','/me/preferences',{'density':'Unsafe'}).status_code==422
        assert get('manager','/admin/employee-services/summary').status_code==403
        assert get('hr','/admin/employee-services/summary').json()['documents_pending']==1
        assert get('one','/ai/capabilities').json()['write_actions'] is False
        with main.db() as db:
            assert db.execute("SELECT COUNT(*) FROM audit_events WHERE action='asset.lifecycle'").fetchone()[0]==3
            assert db.execute("SELECT COUNT(*) FROM audit_events WHERE action='document.reviewed'").fetchone()[0]==2
        print('PASS v2.0 Employee Services: asset transfers, maintenance, returns, document edit/delete, review history, privacy, preferences, audit')
