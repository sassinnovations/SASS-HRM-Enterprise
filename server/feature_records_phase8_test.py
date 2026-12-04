"""Phase 8 interview, expense and benefit records, isolated SQLite."""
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
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE=engine,JWT_SECRET='phase8-test-secret-0123456789abcdef0123456789')
with tempfile.TemporaryDirectory() as temp:
 os.environ['DATABASE_PATH']=str(Path(temp)/'phase8.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   ids={}
   for code,role in [('ADMIN','admin'),('STAFF','employee'),('OTHER','employee')]:
    ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestFeaturePassword123!'))).lastrowid
   eid,aid=ids['STAFF'],ids['ADMIN']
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
  from datetime import date
  with main.db() as c:
   candidate=c.execute("INSERT INTO candidates(name,job_title,stage,source,applied_at) VALUES(?,?,?,?,?)",('Test candidate','QA','Applied','QA','2026-01-01')).lastrowid
   interview=c.execute("INSERT INTO interviews(candidate_id,interviewer_id,scheduled_at,duration_minutes,mode,created_at) VALUES(?,?,?,?,?,?)",(candidate,aid,'2090-01-01T09:00:00+00:00',45,'Video','2026-01-01')).lastrowid
   plan=c.execute("INSERT INTO benefit_plans(name,category,description) VALUES(?,?,?)",('QA benefit','Wellness','Test')).lastrowid
  claim={'title':'Test travel','amount':0.30,'category':'Travel','expense_date':date.today().isoformat()}
  expense=req('POST','/expenses',claim,headers=staff,status=201)['id']
  own=req('POST','/expenses',claim,headers=admin,status=201)['id']
  i=f'{base}interview-proposals/{interview}'; e=f'{base}expense-lines/{expense}'; b=f'{base}benefit-rules/{plan}'
  proposal={'proposed_start':'2090-01-01T10:00:00','duration_minutes':45,'timezone_name':'Asia/Kolkata','proposal_status':'pending'}
  line={'line_number':1,'description':'Travel ticket','amount':'0.10','expense_date':date.today().isoformat()}
  rule={'rule_name':'Tenure requirement','criteria_text':'Review six months of service manually.','effective_from':'2026-01-01','effective_to':'2026-12-31'}
  for path,kind,pid,body in [(i,'interview-proposals',interview,proposal),(e,'expense-lines',expense,line),(b,'benefit-rules',plan,rule)]:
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
  req('POST',i,{**proposal,'timezone_name':'Invalid/Zone'},status=422)
  req('POST',i,{**proposal,'proposal_status':'declined'},status=422)
  rid=req('POST',i,proposal,status=201)['id']
  req('PUT',i+'/'+str(rid),{**proposal,'proposal_status':'declined'})
  req('DELETE',i+'/'+str(rid)+'?confirm=DELETE',status=409)
  req('PUT',i+'/'+str(rid),proposal,status=409)
  req('PATCH',f'/recruitment/interviews/{interview}',{'status':'Completed'})
  req('POST',i,proposal,status=409)
  req('GET',f'{base}expense-lines/{own}',status=403)
  req('POST',f'{base}expense-lines/{own}',line,status=403)
  assert not any(r['id']==own for r in req('GET',base+'expense-lines/parents'))
  first=req('POST',e,line,status=201)
  assert first['currency']=='INR'
  req('POST',e,{**line,'line_number':2,'amount':'0.21'},status=409)
  req('POST',f'/compensation/expenses/{expense}/review',{'decision':'Approved','reason':'Verified receipt'},status=409)
  req('PUT',f'/expenses/{expense}/details',{**claim,'amount':0.05,'reason':'Change to smaller value'},headers=staff,status=409)
  req('POST',e,{**line,'line_number':2,'amount':'0.20'},status=201)
  req('POST',f'/compensation/expenses/{expense}/review',{'decision':'Approved','reason':'Verified receipt'})
  req('DELETE',e+'/'+str(first['id'])+'?confirm=DELETE',status=409)
  req('PUT',e+'/'+str(first['id']),line,status=409)
  rec=req('POST',b,rule,status=201)
  assert rec['criteria_text']==rule['criteria_text'] and not rec['legacy_criteria']
  req('POST',b,{**rule,'effective_from':'2026-06-01'},status=409)
  req('POST',b,{**rule,'effective_from':'2027-01-01','effective_to':None},status=201)
  req('POST',b,{**rule,'effective_from':'2028-01-01','effective_to':'2027-01-01'},status=422)
  with main.db() as c:
   c.execute('UPDATE benefit_plans SET active=0 WHERE id=?',(plan,))
  req('DELETE',b+'/'+str(rec['id'])+'?confirm=DELETE',status=409)
  req('POST',b,rule,status=409)
  report=req('GET','/admin/database/full-integration-audit');assert report['implemented_extension_count']==54 and report['foundation_count']==167
  print('PASS phase 8:',engine,'three workflows, role restrictions, item totals, proposal lifecycle and effective dates')
