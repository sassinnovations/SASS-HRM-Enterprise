"""Synthetic API tests for draft campaign editing and personal action shortcut settings."""
import os,re,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from fastapi.testclient import TestClient
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test'):
    raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase15-test-only-0123456789abcdef',AI_COPILOT_GENERATION='0',AI_API_KEY='')
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   for code,role in [('P15ADM','admin'),('P15EMP','employee'),('P15OTHER','employee')]:
    c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',main.hash_password('SyntheticPhase15!')))
  def login(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPhase15!'});assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,emp,other=map(login,['P15ADM','P15EMP','P15OTHER'])
  def req(method,path,body=None,headers=admin,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers);assert r.status_code==status,(method,path,r.status_code,r.text);return r.json()
  pid=req('POST','/policies',{'title':'Phase 15 policy','category':'QA','content':'Synthetic policy content.'},status=201)['id']
  root='/policy-campaigns';body={'policy_id':pid,'campaign_name':'Draft phase 15','opens_at':'2026-01-01T08:00:00Z','due_at':'2090-01-02T09:00:00Z'}
  cid=req('POST',root,body,status=201)['id'];path=f'{root}/{cid}'
  def row():return next(x for x in req('GET',root) if x['id']==cid)
  token=row()['edit_token'];edit={**body,'campaign_name':'Updated phase 15','expected_token':token}
  req('PATCH',path,edit,headers=emp,status=403);req('PATCH',path,edit,headers={},status=401)
  req('PATCH',path,{**edit,'due_at':'2025-01-01T00:00:00Z'},status=422)
  req('PATCH',path,{**edit,'policy_id':999999999},status=404)
  req('PATCH',path,edit);assert row()['campaign_name']=='Updated phase 15' and row()['edit_token']!=token
  req('PATCH',path,edit,status=409);req('DELETE',path+'?expected_token='+token,status=409)
  req('PATCH',path+'/status',{'expected_status':'draft','campaign_status':'open','expected_token':token},status=409)
  current=row()['edit_token'];barrier=Barrier(2,timeout=15)
  def concurrent(n):
   barrier.wait();return client.patch('/api'+path,json={**body,'campaign_name':f'Parallel draft {n}','expected_token':current},headers=admin).status_code
  with ThreadPoolExecutor(max_workers=2) as pool: assert sorted(pool.map(concurrent,[1,2]))==[200,409]
  current=row()['edit_token'];req('PATCH',path+'/status',{'expected_status':'draft','campaign_status':'open','expected_token':current})
  req('PATCH',path,{**edit,'expected_token':row()['edit_token']},status=409);req('DELETE',path,status=409)
  snooze='/workspace/action-snoozes';tasks=snooze+'/tasks'
  req('GET',snooze,headers={},status=401);req('GET',snooze,headers=emp);req('PUT',tasks,{'hours':0},headers=emp,status=422);req('PUT',tasks,{'hours':169},headers=emp,status=422);req('PUT',tasks,{'hours':True},headers=emp,status=422);req('PUT',tasks,{'hours':1,'employee_id':999},headers=emp,status=422);req('PUT',snooze+'/invalid',{'hours':1},headers=emp,status=422)
  req('PUT',tasks,{'hours':24},headers=emp);assert len(req('GET',snooze,headers=emp))==1 and req('GET',snooze,headers=other)==[]
  req('DELETE',tasks,headers=other);assert len(req('GET',snooze,headers=emp))==1
  barrier=Barrier(2,timeout=15)
  def snooze_concurrent(n):
   barrier.wait();return client.put('/api'+tasks,json={'hours':n},headers=emp).status_code
  with ThreadPoolExecutor(max_workers=2) as pool: assert sorted(pool.map(snooze_concurrent,[1,168]))==[200,200]
  with main.db() as c:
   eid=c.execute("SELECT id FROM employees WHERE code='P15EMP'").fetchone()[0]
   assert c.execute('SELECT COUNT(*) FROM employee_action_snoozes WHERE employee_id=?',(eid,)).fetchone()[0]==1
   c.execute("UPDATE employee_action_snoozes SET snoozed_until='2000-01-01 00:00:00' WHERE employee_id=?",(eid,))
  assert req('GET',snooze,headers=emp)==[]
  req('PUT',tasks,{'hours':1},headers=emp);req('DELETE',tasks,headers=emp);req('DELETE',tasks,headers=emp);assert req('GET',snooze,headers=emp)==[]
  with main.db() as c:
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='workspace.action_restored' AND actor_id=?",(eid,)).fetchone()[0]==1
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='policy_campaign.updated' AND target=?",(f'policy_campaign:{cid}',)).fetchone()[0]==2
  print('PASS phase15',engine,'campaign editing, stale writes, concurrent updates, owner-scoped snoozing, expiry and audit')
