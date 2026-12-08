"""Phase 3 API integration tests; isolated SQLite, never production data."""
import os,tempfile
from pathlib import Path
from datetime import date,timedelta
from fastapi.testclient import TestClient
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',JWT_SECRET='phase3-test-secret-0123456789abcdef0123456789')
with tempfile.TemporaryDirectory() as temp:
 os.environ['DATABASE_PATH']=str(Path(temp)/'phase3.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   for code,role in [('ADMIN','admin'),('STAFF','employee'),('OTHER','employee')]:
    c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestFeaturePassword123!')))
   eid=c.execute("SELECT id FROM employees WHERE code='STAFF'").fetchone()['id']
   other=c.execute("SELECT id FROM employees WHERE code='OTHER'").fetchone()['id']
   did=c.execute('INSERT INTO departments(name,location) VALUES(?,?)',('IT','Office')).lastrowid
   a,b,d=[c.execute('INSERT INTO courses(title,category,duration_hours,description) VALUES(?,?,?,?)',(name,'Test',1,'test')).lastrowid for name in ['Basics','Advanced','Expert']]
  def auth(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'TestFeaturePassword123!'})
   assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,staff,second=map(auth,['ADMIN','STAFF','OTHER'])
  def req(method,path,body=None,headers=admin,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers)
   assert r.status_code==status,(method,path,r.status_code,r.text)
   return r.json()
  today=(date.today()+timedelta(days=2)).isoformat()
  shift=req('POST','/shifts',{'name':'QA day','start_time':'09:00','end_time':'17:00','location':'Office'},status=201)['id']
  job=req('POST','/recruitment/jobs',{'title':'QA engineer','department':'IT','location':'Office','employment_type':'Full-time','openings':1},status=201)['id']
  onboarding=req('POST','/onboarding',{'employee_id':eid,'title':'QA orientation','due_date':today},status=201)['id']
  off=req('POST','/offboarding',{'last_working_day':today,'reason':'Test exit request'},headers=staff,status=201)['id']
  base='/feature-records/'
  cases=[('prerequisites',b,{'prerequisite_id':a,'mandatory':True},{'mandatory':False},{'prerequisite_id':b}),('shift-coverage',shift,{'department_id':did,'effective_date':today,'minimum_staff':1,'maximum_staff':2},{'maximum_staff':3},{'minimum_staff':3,'maximum_staff':2}),('orientation',onboarding,{'session_title':'Welcome','starts_at':'2020-01-01T09:00','attendance_status':'scheduled'},{'session_title':'Intro'},{'starts_at':'bad'}),('job-channels',job,{'channel_code':'career','external_reference':'','publication_status':'draft'},{'external_reference':'reference-1'},{'publication_status':'published'}),('knowledge-transfer',off,{'recipient_id':other,'topic':'Handover','due_date':today,'status':'pending'},{'topic':'Updated handover'},{'recipient_id':eid}),('access-revocation',off,{'owner_id':other,'system_key':'Test system','revocation_status':'pending'},{'system_key':'Updated system'},{'owner_id':eid})]
  for kind,pid,body,changes,bad in cases:
   path=f'{base}{kind}/{pid}'
   req('GET',base+kind+'/parents',headers=staff,status=403)
   assert any(x['id']==pid for x in req('GET',base+kind+'/parents'))
   req('GET',path,headers=staff,status=403)
   req('POST',path,body,headers=staff,status=403)
   req('POST',path,{**body,**bad},status=422)
   req('POST',path,{**body,'other_column':1},status=422)
   req('POST',base+kind+'/999999',body,status=404)
   rid=req('POST',path,body,status=201)['id']; item=path+'/'+str(rid)
   assert req('GET',path)[0]['id']==rid
   req('PUT',item,{**body,**changes},headers=staff,status=403)
   req('PUT',item,{**body,**changes})
   assert all(req('GET',path)[0][k]==v for k,v in changes.items())
   req('DELETE',item,status=422)
   req('DELETE',item+'?confirm=DELETE',headers=staff,status=403)
   req('DELETE',item+'?confirm=DELETE')
   assert req('GET',path)==[]
  pre=req('POST',base+f'prerequisites/{b}',{'prerequisite_id':a,'mandatory':True},status=201)
  req('POST',base+f'prerequisites/{d}',{'prerequisite_id':b,'mandatory':True},status=201)
  req('POST',base+f'prerequisites/{a}',{'prerequisite_id':d,'mandatory':True},status=409)
  req('POST',base+f'prerequisites/{b}',{'prerequisite_id':a,'mandatory':True},status=409)
  req('POST','/training/enrollments',{'course_id':b},headers=staff,status=409)
  enrollment=req('POST','/training/enrollments',{'course_id':a},headers=staff,status=201)['id']
  req('PATCH',f'/training/enrollments/{enrollment}',{'status':'Completed'},headers=staff)
  req('POST','/training/enrollments',{'course_id':b},headers=staff,status=201)
  req('POST','/training/enrollments',{'course_id':b},headers=second,status=409)
  coverage=base+f'shift-coverage/{shift}'
  req('POST',coverage,{'department_id':did,'effective_date':today,'minimum_staff':1,'maximum_staff':1},status=201)
  assert req('GET',coverage)[0]['coverage_state']=='understaffed'
  req('DELETE',f'/shifts/{shift}',{'confirm':'DELETE','reason':'test protection'},status=409)
  req('POST','/schedule',{'employee_id':eid,'shift_id':shift,'work_day':today},status=201)
  assert req('GET',coverage)[0]['coverage_state']=='within target'
  req('POST','/schedule',{'employee_id':other,'shift_id':shift,'work_day':today},status=201)
  assert req('GET',coverage)[0]['coverage_state']=='overstaffed'
  path=base+f'orientation/{onboarding}'; session={'session_title':'Welcome','starts_at':'2020-01-01T09:00','attendance_status':'scheduled'}
  rid=req('POST',path,session,status=201)['id']; item=path+'/'+str(rid)
  req('PATCH',f'/onboarding/{onboarding}',{'status':'Completed'},headers=staff,status=409)
  req('PUT',item,{**session,'attendance_status':'attended'})
  assert req('GET',path)[0]['completed_at']
  req('DELETE',item+'?confirm=DELETE',status=409)
  req('PATCH',f'/onboarding/{onboarding}',{'status':'Completed'},headers=staff)
  req('POST',path,session,status=409)
  path=base+f'job-channels/{job}'; published={'channel_code':'career','external_reference':'posting-1','publication_status':'published'}
  rid=req('POST',path,published,status=201)['id']; item=path+'/'+str(rid)
  assert req('GET',path)[0]['published_at']
  req('DELETE',item+'?confirm=DELETE',status=409)
  req('PUT',item,{**published,'publication_status':'withdrawn'})
  assert req('GET',path)[0]['published_at']
  transfer=base+f'knowledge-transfer/{off}'; revocation=base+f'access-revocation/{off}'
  t={'recipient_id':other,'topic':'Handover','due_date':today,'status':'pending'}; v={'owner_id':other,'system_key':'Test system','revocation_status':'pending'}
  tid=req('POST',transfer,t,status=201)['id']; vid=req('POST',revocation,v,status=201)['id']
  req('PATCH',f'/offboarding/{off}',{'status':'Under Review'})
  cid=req('POST',f'/talent/offboarding/{off}/clearance',{'title':'Return badge'},status=201)['id']
  req('PATCH',f'/talent/offboarding/clearance/{cid}',{'status':'Completed'})
  req('PATCH',f'/offboarding/{off}',{'status':'Approved'})
  req('PATCH',f'/offboarding/{off}',{'status':'Closed'},status=409)
  req('PUT',transfer+'/'+str(tid),{**t,'status':'accepted'})
  assert req('GET',transfer)[0]['accepted_at']
  req('PATCH',f'/offboarding/{off}',{'status':'Closed'},status=409)
  req('PUT',revocation+'/'+str(vid),{**v,'revocation_status':'completed'})
  assert req('GET',revocation)[0]['completed_at']
  req('PATCH',f'/offboarding/{off}',{'status':'Closed'})
  req('POST',transfer,t,status=409)
  req('PUT',revocation+'/'+str(vid),v,status=409)
  with main.db() as c:
   assert c.execute('SELECT account_active FROM employees WHERE id=?',(eid,)).fetchone()['account_active']==1
   assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'feature_records.%'").fetchone()['n']>=18
  report=req('GET','/admin/database/full-integration-audit'); assert report['implemented_extension_count']==54 and report['foundation_count']==167
 print('PASS: six extension records, authorization, validation, persistence, confirmed deletion, prerequisite and cycle gates, coverage calculations, orientation/exit closure gates, manual publication and audit (SQLite only).')
