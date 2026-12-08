"""Seven new record workflows, isolated SQLite API and business-rule tests."""
import os,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',JWT_SECRET='extended-records-test-secret-0123456789abcdef0123456789')
with tempfile.TemporaryDirectory() as temp:
 os.environ['DATABASE_PATH']=str(Path(temp)/'extended.sqlite')
 import main
 from feature_records import SPECS
 with TestClient(main.app) as client:
  with main.db() as c:
   for code,role in [('ADMIN','admin'),('STAFF','employee')]:
    c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestFeaturePassword123!')))
   eid=c.execute("SELECT id FROM employees WHERE code='STAFF'").fetchone()['id']
   did=c.execute('INSERT INTO departments(name,location) VALUES(?,?)',('Engineering','Test Office')).lastrowid
   did2=c.execute('INSERT INTO departments(name,location) VALUES(?,?)',('Finance','Test Office')).lastrowid
   course=c.execute('INSERT INTO courses(title,category,duration_hours,description) VALUES(?,?,?,?)',('QA course','Test',1,'test')).lastrowid
   office=c.execute('INSERT INTO organization_offices(code,name,city,country,address,timezone,is_active,updated_at,updated_by) VALUES(?,?,?,?,?,?,1,?,?)',('OFF-QA','QA office','Test city','India','','Asia/Kolkata','2026-01-01',eid)).lastrowid
  def token(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'TestFeaturePassword123!'})
   assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,staff=token('ADMIN'),token('STAFF')
  def req(method,path,body=None,headers=admin,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers)
   assert r.status_code==status,(method,path,r.status_code,r.text)
   return r.json()
  product=req('POST','/catalog/products',{'code':'P1','name':'Product'},status=201)['id']
  project=req('POST','/catalog/projects',{'code':'J1','name':'Project'},status=201)['id']
  project2=req('POST','/catalog/projects',{'code':'J2','name':'Other project'},status=201)['id']
  base='/feature-records/'
  version_body={'version_label':'1.0','lifecycle_state':'planned'}
  version=req('POST',base+f'versions/{product}',version_body,status=201)['id']
  a,b,cross=[req('POST',base+f'milestones/{p}',{'milestone_name':name,'status':'planned'},status=201)['id'] for p,name in [(project,'A'),(project,'B'),(project2,'C')]]
  cases=[('cost-centers',did,{'center_code':'ENG-1','center_name':'Engineering','active':True},{'active':False},{'center_code':'bad code'}),('work-locations',office,{'location_code':'L1','location_name':'QA lab','timezone_name':'Asia/Kolkata','is_active':True},{'location_name':'QA lab 2'},{'timezone_name':'Not/AZone'}),('business-days',office,{'weekday_no':1,'is_working_day':True,'effective_from':'2027-01-01'},{'is_working_day':False},{'weekday_no':8}),('billing-codes',project,{'billing_code':'BILL','description':'Billable work','billable':True,'active':True},{'billable':False},{'billing_code':''}),('learning-units',course,{'unit_no':1,'unit_title':'Intro','estimated_minutes':30,'required_flag':True},{'estimated_minutes':45},{'unit_no':0}),('release-checks',version,{'check_key':'QA','check_status':'pending','owner_id':eid},{'owner_id':None},{'owner_id':999999}),('milestone-dependencies',a,{'predecessor_id':b,'dependency_type':'finish_to_start','lag_days':0},{'lag_days':2},{'predecessor_id':cross})]
  for kind,pid,body,changes,bad in cases:
   path=f'{base}{kind}/{pid}'
   req('GET',base+kind+'/parents',headers={},status=401)
   req('GET',base+kind+'/parents',headers=staff,status=403)
   assert any(x['id']==pid for x in req('GET',base+kind+'/parents'))
   req('GET',path,headers=staff,status=403)
   req('POST',path,body,headers=staff,status=403)
   req('POST',path,{**body,**bad},status=422)
   req('POST',path,{**body,'arbitrary_column':1},status=422)
   req('POST',base+kind+'/999999',body,status=404)
   row=req('POST',path,body,status=201); rid=row['id']; record_path=path+'/'+str(rid)
   assert req('GET',path)[0]['id']==rid
   req('POST',path,body,status=409)
   req('PUT',record_path,{**body,**changes},headers=staff,status=403)
   req('PUT',record_path,{**body,**changes})
   row=req('GET',path)[0]
   assert all(row[k]==v for k,v in changes.items()),(kind,row)
   if kind=='cost-centers': req('PUT',base+f'{kind}/{did2}/{rid}',body,status=404)
   if kind=='work-locations': req('DELETE',f'/admin/organization/offices/{office}',{'confirm':'DELETE','reason':'test linked office'},status=409)
   if kind=='release-checks':
    req('PUT',base+f'versions/{product}/{version}',{**version_body,'lifecycle_state':'released','released_on':'2027-01-01'},status=409)
    req('DELETE',base+f'versions/{product}/{version}?confirm=DELETE',status=409)
   if kind=='milestone-dependencies':
    req('POST',base+f'{kind}/{b}',{**body,'predecessor_id':a},status=409)
    req('POST',path,{**body,'predecessor_id':a},status=422)
    req('DELETE',base+f'milestones/{project}/{b}?confirm=DELETE',status=409)
   req('DELETE',record_path,status=422)
   req('DELETE',record_path+'?confirm=DELETE',headers=staff,status=403)
   req('DELETE',record_path+'?confirm=DELETE')
   assert req('GET',path)==[]
  check=req('POST',base+f'release-checks/{version}',{'check_key':'QA','check_status':'passed'},status=201)
  assert check['checked_at']
  req('PUT',base+f'versions/{product}/{version}',{**version_body,'lifecycle_state':'released','released_on':'2027-01-01'})
  req('PUT',base+f'release-checks/{version}/{check["id"]}',{'check_key':'QA','check_status':'pending'},status=409)
  req('DELETE',base+f'release-checks/{version}/{check["id"]}?confirm=DELETE',status=409)
  unit=req('POST',base+f'learning-units/{course}',{'unit_no':1,'unit_title':'Introduction'},status=201)
  with main.db() as c:
   enrollment=c.execute('INSERT INTO enrollments(employee_id,course_id,status,enrolled_at) VALUES(?,?,?,?)',(eid,course,'Enrolled','2026-01-01')).lastrowid
   c.execute('INSERT INTO training_enrollment_unit_progress(enrollment_id,unit_id,progress_percent) VALUES(?,?,?)',(enrollment,unit['id'],50))
  req('DELETE',base+f'learning-units/{course}/{unit["id"]}?confirm=DELETE',status=409)
  req('PUT',base+f'learning-units/{course}/{unit["id"]}',{'unit_no':2,'unit_title':'Introduction'},status=409)
  report=req('GET','/admin/database/full-integration-audit')
  assert report['implemented_extension_count']==54 and report['foundation_count']==167 and report['representative_routes_registered']==75
  with main.db() as c:
   assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'feature_records.%'").fetchone()['n']>=21
  assert len(SPECS)==38
 print('PASS: 7 new record CRUD workflows, role checks, validation, uniqueness, separate-transaction persistence, parent scope, protected delete, release gate, dependency cycle, training history and audit (SQLite only).')
