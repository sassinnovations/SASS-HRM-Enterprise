"""Synthetic policy version and acknowledgement regression; optional disposable MySQL."""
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
  pid=req('POST','/policies',body,status=201)['id'];path=f'/policies/{pid}';history=path+'/revisions';ack=f'/policy-compliance/{pid}/acknowledge'
  req('GET',history,headers=employee,status=403);req('GET',history,headers={},status=401)
  h=req('GET',history);assert len(h)==1 and h[0]['revision_number']==1 and h[0]['published_at'] and h[0]['content_sha256']==hashlib.sha256(body['content'].encode()).hexdigest()
  req('POST',ack+'?expected_revision=1',headers=employee)
  req('POST',ack+'?expected_revision=1',headers=employee)
  new={**body,'content':'Updated synthetic policy text.','expected_revision':1}
  req('PATCH',path,new,headers=employee,status=403);req('PATCH',path,new)
  req('POST',ack+'?expected_revision=1',headers=employee,status=409);req('PATCH',path,new,status=409)
  assert next(x for x in req('GET','/policy-compliance/me',headers=employee) if x['policy_id']==pid)['acknowledged_at'] is None
  req('POST',ack+'?expected_revision=2',headers=employee)
  h=req('GET',history);assert [r['revision_number'] for r in h]==[2,1] and h[1]['content_sha256']==hashlib.sha256(body['content'].encode()).hexdigest()
  barrier=Barrier(2,timeout=15)
  def edit(n):
   barrier.wait();return client.patch('/api'+path,json={**body,'content':f'Concurrent synthetic text {n}.','expected_revision':2},headers=admin).status_code
  with ThreadPoolExecutor(max_workers=2) as pool: assert sorted(pool.map(edit,[1,2]))==[200,409]
  assert [r['revision_number'] for r in req('GET',history)]==[3,2,1]
  with main.db() as c:
   assert c.execute('SELECT COUNT(*) FROM policy_acknowledgements WHERE policy_id=?',(pid,)).fetchone()[0]==2
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE target=? AND action='policy.acknowledged'",(f'policy:{pid}',)).fetchone()[0]==2
   legacy=c.execute('INSERT INTO policies(title,category,content,last_updated,revision) VALUES(?,?,?,?,?)',('Legacy synthetic','Test','Legacy synthetic text.','2025-01-01',7)).lastrowid
  req('PATCH',f'/policies/{legacy}',{**body,'expected_revision':7})
  h=req('GET',f'/policies/{legacy}/revisions');assert [r['revision_number'] for r in h]==[8,7] and h[1]['published_at'] is None
  print('PASS phase13',engine,'policy fingerprints, stale writes, concurrent edits, permissions, idempotent acknowledgements and legacy baseline')
