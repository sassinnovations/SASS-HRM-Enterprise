"""Isolated account and investigation pagination and retention checks."""
import os,tempfile
from pathlib import Path
from datetime import datetime,timezone,timedelta
os.environ.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',JWT_SECRET='synthetic-admin-review-pagination-secret-123456789abcdef',AI_COPILOT_GENERATION='0',AI_API_KEY='')
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'review.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   password=main.hash_password('SyntheticReview!2026')
   def employee(code,role='employee'):
    return c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',password)).lastrowid
   admin=employee('REVIEWADMIN','admin'); subject=employee('REVIEW_SUBJECT'); deleted=employee('REVIEWDELETED'); stale=employee('REVIEWSTALE')
   for i in range(105): employee(f'REVIEW{i:03d}')
   c.execute('UPDATE employees SET account_deleted_at=?,account_active=0 WHERE id=?',('2026-01-01',deleted))
   now=datetime.now(timezone.utc)
   def event(emp,days=0,seconds=0):
    return c.execute('INSERT INTO account_login_events(employee_id,created_at) VALUES(?,?)',(emp,(now-timedelta(days=days,seconds=seconds)).isoformat())).lastrowid
   events=[event(subject,seconds=i) for i in range(105)]
   old=event(subject,days=181); event(stale,days=181)
  def login(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticReview!2026'});assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  hr=login('REVIEWADMIN'); emp=login('REVIEW000')
  base='/api/security/admin/activity'; detail=f'/api/security/admin/accounts/{subject}/login-review'
  def get(path=base,**params):
   r=client.get(path,headers=hr,params=params);assert r.status_code==200,r.text;assert r.headers['cache-control']=='private, no-store';return r.json()
  first=get(limit=100); second=get(limit=100,offset=100)
  assert first['has_more'] and not second['has_more'] and len(first['items'])==100
  ids=[x['id'] for x in first['items']+second['items']];assert len(ids)==108 and len(set(ids))==108 and deleted not in ids,ids
  assert get(status='deleted')['items'][0]['id']==deleted
  s=get(q='REVIEW_SUBJECT')['items'][0];assert s['successful_logins']==105 and s['open_reviews']==0
  assert not get(q='%')['items'];assert not get(q='_NO_MATCH')['items']
  assert get(status='never',q='REVIEWSTALE')['items'][0]['last_login'] is None
  p1=get(detail,limit=100);p2=get(detail,limit=100,offset=100)
  assert p1['has_more'] and len(p1['items'])==100 and len(p2['items'])==5 and not p2['has_more']
  assert {x['id'] for x in p1['items']+p2['items']}==set(events)
  path=f'{detail}/{events[0]}'
  assert client.post(path,headers=hr,json={'finding_code':'manual_review'}).status_code==201
  assert get(review='open')['items'][0]['open_reviews']==1
  assert get(detail,status='open')['items'][0]['id']==events[0]
  assert len(get(detail,status='unreviewed',limit=200)['items'])==104
  assert client.patch(path,headers=hr,json={'review_status':'resolved'}).status_code==200
  assert not get(review='open')['items'] and get(review='resolved')['items'][0]['id']==subject
  assert get(detail,status='resolved')['items'][0]['review_status']=='resolved'
  assert client.get(base,headers=emp).status_code==403
  assert client.get(detail,headers=emp).status_code==403
  for path,params in [(base,{'offset':-1}),(base,{'review':'invalid'}),(detail,{'limit':201}),(detail,{'status':'invalid'})]:
   assert client.get(path,headers=hr,params=params).status_code==422
  with main.db() as c: assert c.execute('SELECT id FROM account_login_events WHERE id=?',(old,)).fetchone(), 'Read queries must not prune records'
 print('PASS: account and event pagination beyond 100, recent counts, literal search, review filters, deleted visibility, authorization and non-destructive reads')
