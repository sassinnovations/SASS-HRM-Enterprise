"""Phase 6 graph and pause APIs, isolated SQLite."""
import os,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
# Only the dedicated disposable-container runner may opt into MySQL.
engine='mysql' if os.environ.get('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql':
 from mysql_backend import raw_mysql_connection
 import re
 assert re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.environ.get('MYSQL_DATABASE','')), 'Refusing non-test schema'
 assert os.environ.get('MYSQL_HOST')=='127.0.0.1', 'Refusing non-local MySQL'
 raw=raw_mysql_connection()
 try:
  with raw.cursor() as cur:
   cur.execute('SELECT COUNT(*) AS n FROM information_schema.tables WHERE table_schema=DATABASE()')
   assert cur.fetchone()['n']==0, 'Refusing non-empty schema'
 finally: raw.close()
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE=engine,JWT_SECRET='phase6-test-secret-0123456789abcdef0123456789')
with tempfile.TemporaryDirectory() as temp:
 os.environ['DATABASE_PATH']=str(Path(temp)/'phase6.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   ids={}
   for code,role in [('ADMIN','admin'),('STAFF','employee'),('OTHER','employee')]:
    ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestFeaturePassword123!'))).lastrowid
   eid,aid=ids['STAFF'],ids['ADMIN']
   def task(title): return c.execute("INSERT INTO hr_tasks(title,assignee_id,created_by,due_date,created_at) VALUES(?,?,?,?,?)",(title,eid,aid,'2027-01-01','2026-01-01')).lastrowid
   def goal(title): return c.execute("INSERT INTO goals(employee_id,title,due_date) VALUES(?,?,?)",(eid,title,'2027-01-01')).lastrowid
   t1,t2,t3=task('First'),task('Second'),task('Third')
   g1,g2=goal('First'),goal('Second')
   cat=c.execute("INSERT INTO service_categories(name,description) VALUES('QA category','QA')").lastrowid
   r1=c.execute("INSERT INTO service_requests(employee_id,category_id,subject,details,hr_response,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",(eid,cat,'QA case','QA','', '2025-01-01','2025-01-01')).lastrowid
  def auth(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'TestFeaturePassword123!'})
   assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,staff,other=map(auth,['ADMIN','STAFF','OTHER'])
  def req(method,path,body=None,headers=admin,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers)
   assert r.status_code==status,(method,path,r.status_code,r.text)
   return r.json()
  base='/feature-records/'
  tp=f'{base}task-dependencies/{t2}'
  gp=f'{base}goal-dependencies/{g2}'
  sp=f'{base}sla-pauses/{r1}'
  for kind,pid,body in [('task-dependencies',t2,{'depends_on_id':t1,'relationship':'finish_to_start'}),('goal-dependencies',g2,{'depends_on_id':g1,'relationship':'blocks'}),('sla-pauses',r1,{'paused_at':'2025-01-01T10:00:00','pause_reason':'Awaiting reply'})]:
   path=f'{base}{kind}/{pid}'
   assert any(r['id']==pid for r in req('GET',base+kind+'/parents'))
   req('GET',path,headers=staff,status=403)
   req('POST',path,body,headers=staff,status=403)
   req('POST',path,body,headers={},status=401)
   req('POST',path,{**body,'invalid':True},status=422)
   rec=req('POST',path,body,status=201)
   assert req('GET',path)[0]['id']==rec['id']
   req('PUT',path+'/'+str(rec['id']),body)
   req('DELETE',path+'/'+str(rec['id']),status=422)
   req('DELETE',path+'/'+str(rec['id'])+'?confirm=DELETE')
   assert req('GET',path)==[]
  tlink=req('POST',tp,{'depends_on_id':t1,'relationship':'finish_to_start'},status=201)['id']
  req('POST',tp,{'depends_on_id':t1,'relationship':'finish_to_start'},status=409)
  req('POST',f'{base}task-dependencies/{t1}',{'depends_on_id':t2,'relationship':'start_to_start'},status=409)
  req('POST',tp,{'depends_on_id':t2,'relationship':'start_to_start'},status=422)
  req('PATCH',f'/tasks/{t2}',{'status':'In Progress'},headers=staff,status=409)
  req('PATCH',f'/tasks/{t1}',{'status':'Completed'},headers=staff)
  req('PATCH',f'/tasks/{t2}',{'status':'In Progress'},headers=staff)
  req('PATCH',f'/tasks/{t1}',{'status':'Open'},headers=staff,status=409)
  req('DELETE',tp+'/'+str(tlink)+'?confirm=DELETE',status=409)
  req('POST',f'{base}task-dependencies/{t3}',{'depends_on_id':t2,'relationship':'start_to_start'},status=201)
  req('PATCH',f'/tasks/{t3}',{'status':'In Progress'},headers=staff)
  req('PATCH',f'/tasks/{t2}',{'status':'Open'},headers=staff,status=409)
  glink=req('POST',gp,{'depends_on_id':g1,'relationship':'blocks'},status=201)['id']
  req('POST',f'{base}goal-dependencies/{g1}',{'depends_on_id':g2,'relationship':'supports'},status=409)
  req('PATCH',f'/performance/goals/{g2}',{'progress':100},headers=staff,status=409)
  req('PATCH',f'/performance/goals/{g1}',{'progress':100},headers=staff)
  req('PATCH',f'/performance/goals/{g2}',{'progress':100},headers=staff)
  req('PATCH',f'/performance/goals/{g1}',{'progress':50},headers=staff,status=409)
  req('DELETE',gp+'/'+str(glink)+'?confirm=DELETE',status=409)
  pause={'paused_at':'2025-01-01T10:00:00','pause_reason':'Awaiting reply'}
  pid=req('POST',sp,pause,status=201)['id']
  req('POST',sp,{**pause,'paused_at':'2025-01-01T11:00:00'},status=409)
  req('PUT',sp+'/'+str(pid),{**pause,'resumed_at':'2025-01-01T09:00:00'},status=422)
  req('PUT',sp+'/'+str(pid),{**pause,'resumed_at':'2025-01-01T11:00:00'})
  req('DELETE',sp+'/'+str(pid)+'?confirm=DELETE',status=409)
  req('POST',sp,{**pause,'paused_at':'2025-01-01T11:00:00'},status=201)
  assert len(req('GET',sp))==2
  req('POST',f'/request-desk/requests/{r1}/decision',{'status':'In Progress','hr_response':''})
  req('POST',f'/request-desk/requests/{r1}/decision',{'status':'Fulfilled','hr_response':'Completed QA'},status=409)
  open_pause=next(x for x in req('GET',sp) if not x['resumed_at'])
  req('PUT',sp+'/'+str(open_pause['id']),{**pause,'paused_at':'2025-01-01T11:00:00','resumed_at':'2025-01-01T12:00:00'})
  req('POST',f'/request-desk/requests/{r1}/decision',{'status':'Fulfilled','hr_response':'Completed QA'})
  req('POST',sp,pause,status=409)
  with main.db() as c: assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'feature_records.%'").fetchone()['n']>=14
  report=req('GET','/admin/database/full-integration-audit');assert report['implemented_extension_count']==54 and report['foundation_count']==167
  print('PASS phase 6:',engine,'three workflow CRUDs, dependency enforcement, cycles, pause validation, permissions and audit')
