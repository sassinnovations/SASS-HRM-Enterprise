"""Synthetic policy campaign regression; optional disposable MySQL."""
import os,re,tempfile,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from fastapi.testclient import TestClient
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test'):
    raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-policy-test-only-0123456789abcdef',AI_COPILOT_GENERATION='0',AI_API_KEY='')
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   for code,role in [('P13ADM','admin'),('P13EMP','employee')]:
    c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',main.hash_password('SyntheticPolicy123!')))
  def login(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPolicy123!'});assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,employee=map(login,['P13ADM','P13EMP'])
  def req(method,path,body=None,headers=admin,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json()
  body={'title':'Synthetic policy','category':'Test','content':'Initial approved synthetic text.'}
  pid=req('POST','/policies',body,status=201)['id']
  path='/policy-campaigns'; campaign={'policy_id':pid,'campaign_name':'Synthetic campaign','opens_at':'2025-01-01T09:00:00+05:30','due_at':'2090-01-02T09:00:00+05:30'}
  req('GET',path,headers=employee,status=403);req('GET',path,headers={},status=401)
  req('POST',path,campaign,headers=employee,status=403)
  req('POST',path,{**campaign,'policy_id':999999999},status=404)
  req('POST',path,{**campaign,'due_at':'2024-01-01T00:00:00Z'},status=422)
  req('POST',path,{**campaign,'opens_at':'2025-01-01T09:00:00'},status=422)
  cid=req('POST',path,campaign,status=201)['id']; item=f'{path}/{cid}'
  row=next(x for x in req('GET',path) if x['id']==cid)
  assert row['campaign_status']=='draft' and str(row['opens_at']).startswith('2025-01-01') and '03:30:00' in str(row['opens_at'])
  assert row['acknowledged']==0 and row['active_employees']==2
  req('POST',f'/policy-compliance/{pid}/acknowledge?expected_revision=1',headers=employee)
  assert next(x for x in req('GET',path) if x['id']==cid)['acknowledged']==1
  with main.db() as c: c.execute("UPDATE employees SET account_active=0 WHERE code='P13EMP'")
  row=next(x for x in req('GET',path) if x['id']==cid); assert row['active_employees']==1 and row['acknowledged']==0
  row=next(x for x in req('GET','/policy-compliance/summary') if x['policy_id']==pid); assert row['active_employees']==1 and row['acknowledged']==0
  req('PATCH',item+'/status',{'expected_status':'draft','campaign_status':'closed'},status=409)
  barrier=Barrier(2,timeout=15)
  def open_campaign(_):
   barrier.wait(); return client.patch('/api'+item+'/status',json={'expected_status':'draft','campaign_status':'open'},headers=admin).status_code
  with ThreadPoolExecutor(max_workers=2) as pool: assert sorted(pool.map(open_campaign,[1,2]))==[200,409]
  req('DELETE',item,status=409)
  req('PATCH',item+'/status',{'expected_status':'open','campaign_status':'closed'})
  req('DELETE',item,status=409)
  req('PATCH',f'/policies/{pid}',{**body,'content':'Updated synthetic content.','expected_revision':1})
  assert next(x for x in req('GET',path) if x['id']==cid)['current_revision']==2
  draft=req('POST',path,campaign,status=201)['id']; req('DELETE',f'{path}/{draft}')
  assert all(x['id']!=draft for x in req('GET',path))
  expired=req('POST',path,{**campaign,'due_at':'2025-01-02T09:00:00+05:30'},status=201)['id']
  req('PATCH',f'{path}/{expired}/status',{'expected_status':'draft','campaign_status':'open'},status=409)
  with main.db() as c:
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='policy_campaign.opened' AND target=?",(f'policy_campaign:{cid}',)).fetchone()[0]==0
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='policy_campaign.open' AND target=?",(f'policy_campaign:{cid}',)).fetchone()[0]==1
  print('PASS phase14',engine,'campaign lifecycle, concurrent transition, UTC validation, authorization and active-workforce coverage')
