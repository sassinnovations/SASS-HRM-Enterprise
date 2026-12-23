"""Isolated HR report filters, summary counts, exports and permissions."""
import csv,io,os,tempfile
from datetime import datetime,timezone,timedelta
from pathlib import Path
os.environ.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',JWT_SECRET='synthetic-reporting-secret-only-0123456789abcdef',AI_COPILOT_GENERATION='0',AI_API_KEY='')
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'report.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   password=main.hash_password('SyntheticReport!2026')
   def employee(code,name,role='employee'):
    return c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,name,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',password)).lastrowid
   admin=employee('RPTADMIN','Report Admin','admin'); manager=employee('RPTMANAGER','Report Manager','manager'); member=employee('RPTMEMBER','Report Member'); subject=employee('RPT01','=SUM(1,2)'); idle=employee('RPT02','Idle Employee'); deleted=employee('RPT03','Deleted Employee')
   c.execute('UPDATE employees SET account_deleted_at=?,account_active=0 WHERE id=?',('2026-01-01',deleted))
   now=datetime.now(timezone.utc)
   def event(emp,days):return c.execute('INSERT INTO account_login_events(employee_id,created_at) VALUES(?,?)',(emp,(now-timedelta(days=days)).isoformat())).lastrowid
   e1=event(subject,1);e2=event(subject,10);e3=event(subject,60);event(subject,181);event(deleted,1)
  def login(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticReport!2026'});assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  hr=login('RPTADMIN'); mgr=login('RPTMANAGER'); emp=login('RPTMEMBER')
  base='/api/security/admin/activity';detail=f'/api/security/admin/accounts/{subject}/login-review'
  def get(path,**params):
   r=client.get(path,headers=hr,params=params);assert r.status_code==200,r.text;assert r.headers['cache-control']=='private, no-store';return r.json()
  def export(path,**params):
   r=client.get(path,headers=hr,params=params);assert r.status_code==200,r.text;assert r.headers['cache-control']=='private, no-store';assert 'attachment' in r.headers['content-disposition'];return list(csv.DictReader(io.StringIO(r.content.decode('utf-8-sig'))))
  assert client.post(f'{detail}/{e1}',headers=hr,json={'finding_code':'unexpected_time'}).status_code==201
  assert client.post(f'{detail}/{e2}',headers=hr,json={'finding_code':'manual_review'}).status_code==201
  assert client.patch(f'{detail}/{e2}',headers=hr,json={'review_status':'resolved'}).status_code==200
  for days,count in [(7,1),(30,2),(90,3),(180,3)]:
   r=get(base,q='RPT01',days=days);assert r['items'][0]['successful_logins']==count
   assert r['summary']['successful_logins']==count and r['window_days']==days
   d=get(detail,days=days);assert d['total']==count
  r=get(base,q='RPT0',days=7,role='employee',sort='signins',limit=1)
  assert r['summary']=={'matching_accounts':2,'successful_logins':1,'open_reviews':1,'without_signins':1},r
  assert r['items'][0]['id']==subject and r['has_more']
  assert get(base,role='admin')['summary']['matching_accounts']==1
  assert get(base,status='never',q='RPT0',days=7)['items'][0]['id']==idle
  assert get(base,review='resolved',days=7)['items']==[]
  assert get(base,review='resolved',days=30)['items'][0]['id']==subject
  assert get(base,status='deleted',days=7)['summary']['successful_logins']==1
  item=get(detail,category='manual_review',status='resolved',days=30)['items'][0]
  assert item['id']==e2 and item['opened_by']=='Report Admin' and item['reviewed_at'] and item['finding_created_at']
  r=export(base+'/export.csv',q='RPT0',days=7,sort='signins');assert len(r)==2 and r[0]['employee_name']=="'=SUM(1,2)" and r[0]['successful_signins']=='1'
  assert r[1]['employee_code']=='RPT02';assert not any('email' in k or 'password' in k for k in r[0])
  r=export(detail+'/export.csv',days=30,status='resolved',category='manual_review');assert len(r)==1 and r[0]['event_id']==str(e2) and r[0]['opened_by']=='Report Admin'
  for path in [base,base+'/export.csv',detail,detail+'/export.csv']:
   for headers,code in [({},401),(emp,403),(mgr,403)]:assert client.get(path,headers=headers).status_code==code
   assert client.get(path,headers=hr,params={'days':365}).status_code==422
  for params in [{'sort':'bogus'},{'role':'bogus'}]:assert client.get(base+'/export.csv',headers=hr,params=params).status_code==422
  assert client.get(detail+'/export.csv',headers=hr,params={'category':'bogus'}).status_code==422
  assert client.get(f'/api/security/admin/accounts/{deleted}/login-review/export.csv',headers=hr).status_code==404
  import security_center_v45 as security
  security._REPORT_LIMIT=1
  assert client.get(base+'/export.csv',headers=hr,params={'q':'RPT0'}).status_code==422
  assert client.get(detail+'/export.csv',headers=hr).status_code==422
  with main.db() as c:
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='security.admin_activity_exported'").fetchone()[0]==1
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='security.login_review_exported'").fetchone()[0]==1
   assert c.execute('SELECT COUNT(*) FROM account_login_events WHERE employee_id=?',(subject,)).fetchone()[0]==4
 print('PASS: selected time windows, exact filtered totals, role and sorting controls, CSV filters, formula protection, HR-only access, export cap and audit history')
