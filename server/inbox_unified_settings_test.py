"""Verify the consolidated inbox on a disposable local database."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

with TemporaryDirectory() as tmp:
    os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite',
                      DATABASE_PATH=str(Path(tmp)/'inbox-test.sqlite'),
                      JWT_SECRET='isolated-inbox-settings-testing-never-use-in-live-hrm')
    from main import app, db, hash_password

    password = 'Synthetic test password 194!'
    with TestClient(app, raise_server_exceptions=False) as client:
        with db() as c:
            for key in ('A', 'B'):
                c.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,work_mode,join_date,password_hash,account_active)
                             VALUES(?,?,?,?,?,?,?,?,?,?,1)''',
                          (key, key, f'{key.lower()}@test.invalid', 'employee', 'Engineer',
                           'IT', 'Hyderabad', 'Hybrid', '2026-09-01', hash_password(password)))
            owner = c.execute("SELECT id FROM employees WHERE code='A'").fetchone()['id']
            when = '2026-10-01T12:00:00+00:00'
            for number in range(51):
                c.execute('INSERT INTO notifications(employee_id,title,body,is_read,created_at) VALUES(?,?,?,?,?)',
                          (owner, f'Notice {number}', 'Synthetic notice', int(number != 0), when))

        def login(key):
            response = client.post('/api/auth/login', json={'email':f'{key}@test.invalid','password':password})
            assert response.status_code == 200, response.text
            return {'Authorization':'Bearer '+response.json()['token']}

        root = '/api/workspace/inbox'
        path = root+'/settings'
        first, second = login('a'), login('b')
        base = dict(unread_only=False, compact_view=False, notification_order='newest',
                    notification_page_size=25, reminder_view='open')
        custom = dict(unread_only=True, compact_view=True, notification_order='oldest',
                      notification_page_size=10, reminder_view='due')
        for method in ('GET', 'PUT', 'DELETE'):
            assert client.request(method,path,json=custom).status_code == 401
        assert client.get(path,headers=first).json() == base
        assert client.put(root+'/preferences',headers=first,json={'compact_view':True}).status_code == 200
        assert client.put(root+'/display-defaults',headers=first,json={'reminder_view':'done'}).status_code == 200
        old = {**base,'compact_view':True,'reminder_view':'done'}
        assert client.get(path,headers=first).json() == old
        assert client.put(path,headers=first,json={**custom,'notification_page_size':200}).status_code == 422
        assert client.get(path,headers=first).json() == old
        with patch('workspace_v30.write_inbox_display_defaults',side_effect=RuntimeError('test rollback')):
            assert client.put(path,headers=first,json=custom).status_code == 500
        assert client.get(path,headers=first).json() == old
        assert client.put(path,headers=first,json={**custom,'expected':base}).status_code == 409
        assert client.get(path,headers=first).json() == old
        assert client.put(path,headers=first,json={**custom,'expected':old}).json() == custom
        assert client.request('DELETE',path,headers=first,json={'expected':old}).status_code == 409
        assert client.get(path,headers=first).json() == custom
        assert client.get(root+'/preferences',headers=first).json() == {'unread_only':True,'compact_view':True}
        assert client.get(root+'/display-defaults',headers=first).json() == {
            'notification_order':'oldest','notification_page_size':10,'reminder_view':'due'}
        assert client.get(path,headers=second).json() == base
        assert client.put(path,headers=second,json={'notification_page_size':50}).status_code == 200
        late = {**custom,'reminder_view':'all'}
        assert client.put(root+'/display-defaults',headers=first,json=late).status_code == 200
        assert client.put(path,headers=first,json={**base,'expected':custom}).status_code == 409
        assert client.get(path,headers=first).json() == late
        assert client.request('DELETE',path,headers=first,json={'expected':late}).json() == base
        assert client.delete(path,headers=first).json() == base
        assert client.get(path,headers=first).json() == base
        assert client.get(path,headers=second).json()['notification_page_size'] == 50
        preview = client.get(root,params={'limit':50},headers=first).json()
        assert len(preview['items']) == 50 and all(row['is_read'] for row in preview['items'])
        assert preview['unread_count'] == 1
    print('PASS unified settings, legacy compatibility, atomic save, account isolation and accurate unread count')
