"""Synthetic owner-scoped dashboard and manual search review tests."""
import os,re,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from fastapi.testclient import TestClient
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test'):
    raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase16-test-only-0123456789abcdef',AI_COPILOT_GENERATION='0',AI_API_KEY='')
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
 import main
 with TestClient(main.app) as client:
  ids={}
  with main.db() as c:
   for code,role in [('P16ADM','admin'),('P16EMP','employee'),('P16OTHER','employee')]:
    ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',main.hash_password('SyntheticPhase16!'))).lastrowid
   for code in ['P16EMP','P16OTHER']:
    c.execute('INSERT INTO tickets(employee_id,subject,category,description,status,created_at) VALUES(?,?,?,?,?,?)',(ids[code],'Test shared title','QA','Private message','Open','2026-01-01'))
  def login(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPhase16!'});assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,emp,other=map(login,['P16ADM','P16EMP','P16OTHER'])
  def req(method,path,body=None,headers=emp,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json()
  layout='/workspace/dashboard-widgets'
  default=req('GET',layout);assert [x['widget_key'] for x in default]==['people','attendance','leave','work'] and all(x['visible'] for x in default)
  req('GET',layout,headers={},status=401)
  changed=[dict(x) for x in reversed(default)];changed[0]['visible']=False
  req('PUT',layout,{'widgets':changed,'employee_id':ids['P16OTHER']},status=422)
  req('PUT',layout,{'widgets':[changed[0]]*4},status=422)
  req('PUT',layout,{'widgets':[dict(x,visible=1) for x in changed]},status=422)
  assert req('PUT',layout,{'widgets':changed})==changed and req('GET',layout)==changed
  assert req('GET',layout,headers=other)==default and req('GET',layout,headers=admin)==default
  barrier=Barrier(2,timeout=15)
  def concurrent_layout(data):
   barrier.wait();return client.put('/api'+layout,json={'widgets':data},headers=emp).status_code
  with ThreadPoolExecutor(max_workers=2) as pool: assert list(pool.map(concurrent_layout,[default,changed]))==[200,200]
  assert req('GET',layout) in (default,changed)
  with main.db() as c:assert c.execute('SELECT COUNT(*) FROM employee_dashboard_widgets WHERE employee_id=?',(ids['P16EMP'],)).fetchone()[0]==4
  sid=req('POST','/search/saved',{'query':'shared title','category':'helpdesk'},status=201)['id'];path=f'/search/reviews/{sid}'
  assert req('GET','/search/reviews')==[]
  req('GET','/search/reviews',headers={},status=401)
  req('PUT',path,{'frequency':'daily','enabled':True},headers=other,status=404)
  req('PUT',path,{'frequency':'daily','enabled':True},headers=admin,status=404)
  req('PUT',path,{'frequency':'hourly','enabled':True},status=422)
  req('PUT',path,{'frequency':'daily','enabled':1},status=422)
  req('POST',path+'/check',status=409)
  assert req('PUT',path,{'frequency':'daily','enabled':True})['due']
  assert req('GET','/search/reviews',headers=other)==[]
  req('POST',path+'/check',headers=other,status=404)
  checked=req('POST',path+'/check');assert checked['matching_records']==1 and checked['last_checked_at'] and not checked['due']
  assert req('PUT',path,{'frequency':'weekly','enabled':True})['last_checked_at']==checked['last_checked_at']
  with main.db() as c:c.execute("UPDATE employee_search_alert_subscriptions SET last_checked_at='2000-01-01 00:00:00' WHERE saved_search_id=?",(sid,))
  assert req('GET','/search/reviews')[0]['due']
  assert not req('PUT',path,{'frequency':'weekly','enabled':False})['due'];req('POST',path+'/check',status=409)
  barrier=Barrier(2,timeout=15)
  def concurrent_review(freq):
   barrier.wait();return client.put('/api'+path,json={'frequency':freq,'enabled':True},headers=emp).status_code
  with ThreadPoolExecutor(max_workers=2) as pool: assert list(pool.map(concurrent_review,['daily','weekly']))==[200,200]
  with main.db() as c:assert c.execute('SELECT COUNT(*) FROM employee_search_alert_subscriptions WHERE saved_search_id=?',(sid,)).fetchone()[0]==1
  req('DELETE',f'/search/saved/{sid}',headers=other,status=404)
  req('DELETE',f'/search/saved/{sid}');assert req('GET','/search/reviews')==[]
  req('POST',path+'/check',status=404)
  with main.db() as c:
   assert c.execute('SELECT COUNT(*) FROM employee_search_alert_subscriptions WHERE employee_id=?',(ids['P16EMP'],)).fetchone()[0]==0
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='workspace.dashboard_layout_saved' AND actor_id=?",(ids['P16EMP'],)).fetchone()[0]==3
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='search.review_checked' AND actor_id=?",(ids['P16EMP'],)).fetchone()[0]==1
  print('PASS Phase 16',engine,'dashboard preferences, manual reviews, authorization, concurrency, audit and deletion')
