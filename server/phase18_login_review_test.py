"""Isolated HR sign-in review lifecycle, ownership, and concurrency."""
import os,re,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test'):
    raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase18-test-only-0123456789abcdef012345',AI_COPILOT_GENERATION='0',AI_API_KEY='')
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
 import main
 from datetime import datetime,timezone,timedelta
 with TestClient(main.app) as client:
  ids={}
  with main.db() as c:
   for code,role in [('P18ADMIN','admin'),('P18MANAGER','manager'),('P18EMP','employee'),('P18OTHER','employee')]:
    ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',main.hash_password('SyntheticPhase18!'))).lastrowid
  def login(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPhase18!'});assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  hr,manager,emp,other=map(login,ids)
  base=f"/api/security/admin/accounts/{ids['P18EMP']}/login-review"
  def get():
   r=client.get(base,headers=hr);assert r.status_code==200,r.text;assert r.headers['cache-control']=='private, no-store';return r.json()['items']
  event=get()[0]['id'];path=f'{base}/{event}'
  for headers,status in [({},401),(emp,403),(manager,403),(other,403)]:
   assert client.get(base,headers=headers).status_code==status
   assert client.post(path,headers=headers,json={'finding_code':'manual_review'}).status_code==status
   assert client.patch(path,headers=headers,json={'review_status':'resolved'}).status_code==status
  assert client.post(path,headers=hr,json={'finding_code':'bogus'}).status_code==422
  assert client.post(path,headers=hr,json={'finding_code':'manual_review','reviewer_id':1}).status_code==422
  wrong=f"/api/security/admin/accounts/{ids['P18OTHER']}/login-review/{event}"
  assert client.post(wrong,headers=hr,json={'finding_code':'manual_review'}).status_code==404
  with main.db() as c:
   old=c.execute('INSERT INTO account_login_events(employee_id,created_at) VALUES(?,?)',(ids['P18EMP'],(datetime.now(timezone.utc)-timedelta(days=181)).isoformat())).lastrowid
  assert all(e['id']!=old for e in get())
  assert client.post(f'{base}/{old}',headers=hr,json={'finding_code':'manual_review'}).status_code==404
  def create(_):return client.post(path,headers=hr,json={'finding_code':'employee_reported'}).status_code
  with ThreadPoolExecutor(max_workers=2) as pool: assert sorted(pool.map(create,range(2)))==[201,409]
  assert get()[0]['finding_code']=='employee_reported' and get()[0]['review_status']=='open'
  def close(status):return client.patch(path,headers=hr,json={'review_status':status}).status_code
  with ThreadPoolExecutor(max_workers=2) as pool: assert sorted(pool.map(close,['resolved','dismissed']))==[200,409]
  assert get()[0]['review_status'] in ('resolved','dismissed') and get()[0]['reviewed_at']
  assert client.patch(path,headers=hr,json={'review_status':'open'}).status_code==422
  with main.db() as c:
   assert c.execute('SELECT COUNT(*) FROM account_login_investigation_notes WHERE login_event_id=?',(event,)).fetchone()[0]==1
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='security.login_review_opened'").fetchone()[0]==1
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='security.login_review_closed'").fetchone()[0]==1
 print('PASS: HR-only sign-in review, 180-day limit, event ownership, concurrent transitions, audit history')
