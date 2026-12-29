"""Isolated leave inbox lifecycle, upgrade, ownership and transaction checks."""
import os
import sqlite3
import tempfile
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient


with tempfile.TemporaryDirectory() as tmp:
    dbpath = Path(tmp) / 'leave.sqlite'
    os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite', DATABASE_PATH=str(dbpath),
                      JWT_SECRET='isolated-leave-notification-test-only-long-secret',
                      AI_COPILOT_GENERATION='0')
    with sqlite3.connect(dbpath) as old:
        old.execute('''CREATE TABLE notifications (id INTEGER PRIMARY KEY,employee_id INTEGER NOT NULL,
            title TEXT NOT NULL,body TEXT NOT NULL,is_read INTEGER NOT NULL DEFAULT 0,created_at TEXT NOT NULL)''')
        old.execute("INSERT INTO notifications VALUES(1,2,'Other alert','Keep this',0,'2025-01-01')")
    import main
    year = date.today().year + 1
    password = 'Synthetic-Leave-Test!0123'
    with TestClient(main.app) as client:
        with main.db() as db:
            hashed = main.hash_password(password)
            for i, role in enumerate(('admin','manager','employee','manager','employee'),1):
                db.execute('''INSERT INTO employees(id,code,name,email,role,designation,department,location,
                    work_mode,join_date,password_hash,account_active,manager_id)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,1,?)''',
                    (i,f'L-{i}',f'Person {i}',f'qa{i}@example.test',role,'QA','QA','Local','Hybrid',
                     '2026-01-01',hashed,2 if i==3 else None))
            db.execute("INSERT INTO leave_entitlements(leave_type,days,updated_at) VALUES('QA Leave',1,'2026-01-01')")
        tokens = {}
        for i in range(1,6):
            response = client.post('/api/auth/login',json={'email':f'qa{i}@example.test','password':password})
            assert response.status_code == 200, response.text
            tokens[i] = {'Authorization':'Bearer '+response.json()['token']}

        def call(i, method, path, body=None, code=200):
            res = client.request(method, '/api'+path, headers=tokens[i], json=body)
            assert res.status_code == code, (method, path, res.status_code, res.text)
            return res.json()

        def inbox(i, view='all'):
            return call(i,'GET','/workspace/inbox?filter='+view)

        def alerts(i,view='all'):
            return {n['leave_request_id']:n for n in inbox(i,view)['items'] if n.get('leave_request_id')}

        def form(day):
            when = f'{year}-03-{day:02}'
            return dict(leave_type='QA Leave',start_date=when,end_date=when,reason='Confidential purpose')

        def request(day,employee=3):
            return call(employee,'POST','/leave',form(day),201)['id']

        def decide(manager,leave,decision,notice=None,code=200):
            params = {'decision':decision}
            if notice is not None:
                params['notification_id'] = notice
            return call(manager,'POST',f'/leave/{leave}/decision',params,code)

        a,b = request(1),request(2)
        assert set(alerts(2)) == {a,b} and inbox(2)['unread_count']==3
        assert not any(alerts(i) for i in [1,3,4,5])
        first = alerts(2)[a]
        assert first['leave_status']=='Pending' and 'Person 3' in first['body']
        assert 'Confidential' not in first['body']
        decide(4,a,'Approved',code=403)
        decide(3,a,'Rejected',code=403)
        decide(2,a,'Approved',alerts(2)[b]['id'],409)
        call(2,'PATCH',f"/notifications/{first['id']}/read")
        main.restore_pending_leave_notifications()
        assert alerts(2)[a]['id']==first['id'] and alerts(2)[a]['is_read']==1
        call(3,'PATCH',f'/leave/{a}',form(3))
        assert alerts(2)[a]['id']!=first['id'] and f'{year}-03-03' in alerts(2)[a]['body']
        decide(2,a,'Approved',first['id'],409)
        decide(2,a,'Approved',alerts(2)[a]['id'])
        assert set(alerts(2))=={b} and inbox(2)['unread_count']==2
        assert alerts(3)[a]['leave_status']=='Approved' and 'approved by Person 2 (reporting manager)' in alerts(3)[a]['body']
        decide(2,a,'Rejected',code=409)
        decide(2,b,'Approved',code=409)
        assert b in alerts(2) and b not in alerts(3)
        call(2,'POST',f"/workspace/inbox/{alerts(2)[b]['id']}/archive")
        assert b in alerts(2,'archived')
        decide(2,b,'Rejected')
        assert not alerts(2,'archived') and not alerts(2)
        assert inbox(2)['items'][0]['title']=='Other alert' and inbox(2)['unread_count']==1
        assert 'rejected by Person 2' in alerts(3)[b]['body'] and inbox(3)['unread_count']==2
        rows = call(3,'GET','/leave')
        assert {(r['status'],r['decided_by_name']) for r in rows}=={('Approved','Person 2'),('Rejected','Person 2')}
        balances = call(3,'GET',f'/leave/balances/me?year={year}')
        assert next(r for r in balances if r['type']=='QA Leave')['remaining']==0
        assert not call(5,'GET','/leave') and not alerts(5)
        new = request(4)
        call(1,'PATCH','/employees/3',{'manager_id':4})
        assert new not in alerts(2) and new in alerts(4)
        decide(2,new,'Approved',code=403)
        call(3,'POST',f'/leave/{new}/cancel')
        assert not alerts(4) and new not in alerts(3)
        delete = request(5)
        call(3,'DELETE',f'/leave/{delete}',{'confirm':'DELETE','reason':'Temporary entry'})
        assert not alerts(4)
        legacy = request(6)
        with main.db() as db:
            db.execute('DELETE FROM notifications WHERE leave_request_id=?',(legacy,))
        main.restore_pending_leave_notifications()
        main.restore_pending_leave_notifications()
        assert len(inbox(4)['items'])==1 and legacy in alerts(4)
        decide(1,legacy,'Rejected')
        assert not alerts(4) and 'Person 1 (HR administrator)' in alerts(3)[legacy]['body']
        no_manager = request(7,5)
        assert not alerts(2) and not alerts(4)
        assert any(r['path']==f'/leave/{no_manager}/decision' for r in call(1,'GET','/approvals/inbox'))
        # A failed employee delivery must roll the status and manager inbox back together.
        pending = request(8)
        with main.db() as db:
            db.execute("""CREATE TRIGGER fail_notice BEFORE INSERT ON notifications WHEN NEW.employee_id=3
                          BEGIN SELECT RAISE(ABORT, 'synthetic failure'); END""")
        try:
            decide(4,pending,'Rejected')
            raise AssertionError('Expected a write failure')
        except sqlite3.IntegrityError:
            pass
        assert alerts(4)[pending]['leave_status']=='Pending' and pending not in alerts(3)
        print('PASS leave alerts, permissions, decisions, balances, archive, cancellation, deletion, rerouting, upgrade and rollback')
