"""Exercise in-app delivery and inbox actions using an isolated SQLite DB."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient

assert not Path(__file__).with_name('.env').exists()
with TemporaryDirectory(prefix='phase60-notification-') as tmp:
    os.environ.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',AI_COPILOT_GENERATION='0',
                      DATABASE_PATH=str(Path(tmp)/'test.sqlite'),
                      JWT_SECRET='phase60-test-only-not-a-production-secret-123456789')
    import main
    import enterprise
    password='Synthetic-Inbox-QA!982'
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={}
        with main.db() as c:
            hashed=main.hash_password(password)
            for name,role,active,deleted in [('hr','admin',1,None),('alice','employee',1,None),('bob','employee',1,None),
                                             ('inactive','employee',0,None),('deleted','employee',1,'2026-01-01')]:
                ids[name]=c.execute("""INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,
                    account_active,account_deleted_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                    (name.upper(),name,name+'@test.invalid',role,'QA','QA','QA','2026-01-01',hashed,active,deleted)).lastrowid
        def login(name):
            r=client.post('/api/auth/login',json={'email':name+'@test.invalid','password':password})
            assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        hr,alice,bob=map(login,('hr','alice','bob'))
        def req(method,path,body=None,h=hr,status=200):
            r=client.request(method,'/api'+path,json=body,headers=h)
            assert r.status_code==status,(method,path,r.status_code,r.text)
            return None if status==500 else r.json()

        create='/organization/announcements'; inbox='/workspace/inbox'
        assert req('GET',inbox,h=alice)=={'items':[],'unread_count':0,'has_more':False}
        req('POST',create,{'title':'Unauthorized notice','body':'Synthetic unauthorized update','notify_in_app':True},h=alice,status=403)
        ordinary=req('POST',create,{'title':'Board-only notice','body':'Synthetic no inbox message'},status=201)
        assert ordinary['notified_count']==0 and req('GET',inbox,h=bob)['unread_count']==0
        req('POST',create,{'title':'Invalid opt-in','body':'Synthetic invalid boolean','notify_in_app':'true'},status=422)
        payload={'title':'HR synthetic notice','body':'Synthetic in-app update for active accounts','notify_in_app':True}
        original_audit=enterprise.audit
        try:
            def fail(*args):
                if args[2]=='announcement.in_app_notified':raise RuntimeError('Synthetic audit failure')
                return original_audit(*args)
            enterprise.audit=fail
            req('POST',create,payload,status=500)
        finally:enterprise.audit=original_audit
        assert len(req('GET',create,h=alice))==1
        assert req('GET',inbox,h=alice)['unread_count']==0
        delivered=req('POST',create,payload,status=201)
        assert delivered['notified_count']==3
        inbox_a=req('GET',inbox+'?filter=unread&limit=1',h=alice)
        assert inbox_a['unread_count']==1 and inbox_a['items'][0]['title']==payload['title']
        aid=inbox_a['items'][0]['id']; bid=req('GET',inbox,h=bob)['items'][0]['id']
        assert aid!=bid and req('GET',inbox,h=hr)['unread_count']==1
        with main.db() as c:
            assert {x['employee_id'] for x in c.execute('SELECT employee_id FROM notifications').fetchall()}=={ids['alice'],ids['bob'],ids['hr']}
        req('PUT',create+'/'+str(delivered['id']),{'title':'Edited board title','body':'Existing notification should not be resent'})
        assert req('GET',inbox,h=alice)['items'][0]['title']==payload['title']
        read=f'/notifications/{aid}/read'
        req('PATCH',read,h=bob,status=403)
        req('POST',f'{inbox}/{aid}/archive',h=alice)
        req('POST',f'{inbox}/{aid}/archive',h=alice)
        req('PATCH',read,h=alice,status=409)
        req('POST',f'{inbox}/{aid}/unread',h=alice,status=409)
        assert req('GET',inbox+'?filter=archived',h=alice)['items'][0]['is_read']==0
        req('POST',f'{inbox}/{aid}/restore',h=alice)
        req('PATCH',read,h=alice)
        assert req('GET',inbox,h=alice)['unread_count']==0
        req('POST',f'{inbox}/{aid}/unread',h=alice)
        assert req('POST',inbox+'/read-all',h=alice)['updated']==1
        assert req('GET',inbox,h=bob)['unread_count']==1
        assert req('GET',inbox+'?q=HR%20synthetic',h=alice)['items'][0]['id']==aid
    print('PASS: opt-in HR announcement delivery, inactive/deleted exclusion, rollback, owner-only inbox, read/archive/restore and unread counts. No email dispatch.')
