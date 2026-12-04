"""Atomic manual reminder dispatch and owner-scoped delivery history; isolated DB only."""
import os,re,tempfile
from pathlib import Path
from datetime import date,timedelta
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test'):
    raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase19-test-only-0123456789abcdef012345',AI_COPILOT_GENERATION='0',AI_API_KEY='')
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
    import main,workflow_reminders_v35 as reminders
    with TestClient(main.app,raise_server_exceptions=False) as client:
        ids={};tasks=[]
        with main.db() as c:
            for code,role in [('P19A','admin'),('P19B','admin'),('P19E','employee'),('P19O','employee')]:
                ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',main.hash_password('SyntheticPhase19!'))).lastrowid
            for i in range(3):
                due=(date.today()-timedelta(days=3-i)).isoformat()
                tasks.append(c.execute('INSERT INTO hr_tasks(title,assignee_id,created_by,due_date,status,created_at) VALUES(?,?,?,?,?,?)',(f'Synthetic task {i}',ids['P19E'],ids['P19A'],due,'Open',due)).lastrowid)
        def login(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPhase19!'});assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e,o=map(login,ids)
        endpoint='/api/workflow/reminders/dispatch';history='/api/workflow/reminders/my-deliveries'
        assert client.get(history).status_code==401
        assert client.post(endpoint,headers=e,json={}).status_code==403
        def dispatch(h,record=None):
            return client.post(endpoint,headers=h,json={'max_items':1,**({'kind':'task','record_id':record} if record else {})})
        with ThreadPoolExecutor(max_workers=2) as ex:
            results=list(ex.map(lambda h:dispatch(h,tasks[0]),(a,b)))
        assert all(r.status_code==200 for r in results),[(r.status_code,r.text) for r in results]
        assert sum(r.json()['sent'] for r in results)==1
        assert sum(r.json()['already_sent_today'] for r in results)==1
        assert dispatch(a).json()['sent']==1  # previously sent item must not starve next item
        assert client.get(history,headers=o).json()['items']==[]
        assert client.get(history,headers=a).json()['items']==[]  # admin endpoint is also owner-only
        records=client.get(history,headers=e).json()['items'];assert len(records)==2 and all(r['result']=='sent' for r in records),records
        assert client.get(history+'?limit=1',headers=e).json()['items']==records[:1]
        assert client.get(history+'?limit=101',headers=e).status_code==422
        own=client.get('/api/workflow/reminders',headers=e).json()['items'];assert sum(x['sent_today'] for x in own)==2
        def counts():
            with main.db() as c:
                return tuple(c.execute(f'SELECT COUNT(*) AS n FROM {t}').fetchone()['n'] for t in ('workflow_reminder_dispatches','notifications','notification_delivery_attempts'))
        before=counts();assert before==(2,2,2),before
        original=reminders.audit
        def fail(*args,**kwargs):raise RuntimeError('synthetic rollback probe')
        try:
            reminders.audit=fail
            assert dispatch(a,tasks[2]).status_code==500
        finally:reminders.audit=original
        assert counts()==before
        assert dispatch(a,tasks[2]).json()['sent']==1 and counts()==(3,3,3)
        assert dispatch(b,tasks[2]).json()['already_sent_today']==1 and counts()==(3,3,3)
    print('PASS: reminder concurrent deduplication, batch progress, employee-scoped history, atomic rollback, retry, permissions')
