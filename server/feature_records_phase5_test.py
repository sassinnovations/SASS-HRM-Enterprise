"""Phase 5 record APIs and owner-only service feedback, isolated SQLite."""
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
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE=engine,JWT_SECRET='phase5-test-secret-0123456789abcdef0123456789')
with tempfile.TemporaryDirectory() as temp:
 os.environ['DATABASE_PATH']=str(Path(temp)/'phase5.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   ids={}
   for code,role in [('ADMIN','admin'),('STAFF','employee'),('OTHER','employee')]:
    ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestFeaturePassword123!'))).lastrowid
   eid,aid=ids['STAFF'],ids['ADMIN']
   job=c.execute("INSERT INTO jobs(title,department,location,employment_type,created_at) VALUES('Engineer','IT','Office','Full-time','2026-01-01')").lastrowid
   def cycle(name,status):return c.execute('INSERT INTO performance_review_cycles(name,starts_on,ends_on,self_due_on,manager_due_on,status,created_by,created_at) VALUES(?,?,?,?,?,?,?,?)',(name,'2026-01-01','2027-12-31','2027-01-01','2027-12-01',status,aid,'2026-01-01')).lastrowid
   draft,opened=cycle('Draft QA','Draft'),cycle('Open QA','Open')
   appraisal=c.execute('INSERT INTO performance_appraisals(cycle_id,employee_id,self_summary,self_strengths,self_growth,self_submitted_at) VALUES(?,?,?,?,?,?)',(opened,eid,'QA','QA','QA','2026-01-01')).lastrowid
  def auth(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'TestFeaturePassword123!'})
   assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,staff,other=map(auth,['ADMIN','STAFF','OTHER'])
  def req(method,path,body=None,headers=admin,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers)
   assert r.status_code==status,(method,path,r.status_code,r.text)
   return r.json()
  cert={'certificate_name':'Cloud certificate','issuer':'QA Institute','credential_reference':'QA-1','issued_on':'2026-01-01','expires_on':'2027-01-01','status':'Active','notes':'Manual'}
  edu={'education_level':'Masters','qualification':'MSc','institution':'QA Institute','completion_year':2026,'verification_status':'Unverified'}
  lic={'license_type':'Professional','renewal_due':'2027-01-01','verification_status':'Pending','evidence_reference':''}
  skill={'skill_name':'Python','minimum_years':2,'is_required':True,'requirement_status':'Active'}
  scale={'rating_value':3,'rating_label':'Meets expectations','description':'Human rating'}
  criterion={'criterion_key':'Quality','score':4,'maximum_score':5,'weight':0.5}
  cases=[('certificates',eid,cert,{'issuer':'New issuer'},{'expires_on':'2025-01-01'}),('education-records',eid,edu,{'institution':'New institution'},{'completion_year':1800}),('license-renewals',eid,lic,{'license_type':'New license'},{'verification_status':'Verified'}),('job-skills',job,skill,{'minimum_years':3},{'minimum_years':-1}),('rating-scales',draft,scale,{'rating_label':'Expected'},{'rating_value':6}),('appraisal-criteria',appraisal,criterion,{'score':3},{'score':6})]
  for kind,pid,body,changes,bad in cases:
   base=f'/feature-records/{kind}';path=f'{base}/{pid}'
   assert any(p['id']==pid for p in req('GET',base+'/parents'))
   req('GET',base+'/parents',headers={},status=401)
   req('GET',path,headers=staff,status=403)
   req('POST',path,body,headers=staff,status=403)
   req('POST',path,{**body,**bad},status=422)
   req('POST',path,{**body,'created_by':aid},status=422)
   req('POST',base+'/999999',body,status=404)
   row=req('POST',path,body,status=201);item=f'{path}/{row["id"]}'
   assert req('GET',path)[0]['id']==row['id']
   req('PUT',item,{**body,**changes},headers=staff,status=403)
   req('PUT',item,{**body,**changes});got=req('GET',path)[0]
   assert all(got[k]==v for k,v in changes.items()),(kind,got)
   req('DELETE',item,status=422)
   req('DELETE',item+'?confirm=DELETE',headers=staff,status=403)
   req('DELETE',item+'?confirm=DELETE');assert req('GET',path)==[]
  p=f'/feature-records/education-records/{eid}';r=req('POST',p,{**edu,'verification_status':'Verified'},status=201);assert r['verified_by']==aid and r['verified_at'];req('DELETE',f'{p}/{r["id"]}?confirm=DELETE',status=409);req('PUT',f'{p}/{r["id"]}',edu,status=409)
  p=f'/feature-records/license-renewals/{eid}';r=req('POST',p,{**lic,'verification_status':'Verified','evidence_reference':'QA-EVIDENCE'},status=201);assert r['reviewer_id']==aid and r['reviewed_at'];req('PUT',f'{p}/{r["id"]}',lic,status=409)
  p=f'/feature-records/certificates/{eid}';r=req('POST',p,{**cert,'status':'Revoked'},status=201);assert r['created_by']==aid;req('DELETE',f'{p}/{r["id"]}?confirm=DELETE',status=409)
  p=f'/feature-records/job-skills/{job}';r=req('POST',p,skill,status=201);assert r['updated_by']==aid;req('POST',p,skill,status=409)
  p=f'/feature-records/rating-scales/{draft}';r=req('POST',p,scale,status=201);req('POST',p,scale,status=409);req('PATCH',f'/performance-v2/cycles/{draft}',{'status':'Open'});req('PUT',f'{p}/{r["id"]}',scale,status=409)
  p=f'/feature-records/appraisal-criteria/{appraisal}';r=req('POST',p,criterion,status=201);req('POST',p,{**criterion,'criterion_key':'Extra','weight':0.6},status=422);req('POST',p,{**criterion,'criterion_key':'Extra'},status=201)
  with main.db() as c:
   c.execute("UPDATE performance_appraisals SET manager_submitted_at='2026-02-01' WHERE id=?",(appraisal,));c.execute("UPDATE jobs SET status='Closed' WHERE id=?",(job,))
  req('PUT',f'{p}/{r["id"]}',criterion,status=409);req('POST',f'/feature-records/job-skills/{job}',{**skill,'skill_name':'SQL'},status=409)
  category=req('POST','/request-desk/categories',{'name':'QA support','description':'QA test'},status=201)['id']
  request=req('POST','/request-desk/requests',{'category_id':category,'subject':'QA request','details':'Please resolve this test request.'},headers=staff,status=201)['id']
  path=f'/request-desk/requests/{request}/satisfaction';body={'rating':4,'comment_text':'Helpful resolution'}
  req('POST',path,body,headers=staff,status=409)
  req('GET',path,headers=other,status=404)
  req('POST',path,body,headers=admin,status=404)
  req('POST',f'/request-desk/requests/{request}/decision',{'status':'In Progress','hr_response':''})
  req('POST',f'/request-desk/requests/{request}/decision',{'status':'Fulfilled','hr_response':'Resolved QA issue'})
  assert req('GET',path,headers=staff)['can_submit']
  req('POST',path,{'rating':6},headers=staff,status=422)
  req('POST',path,body,headers=staff,status=201);req('POST',path,body,headers=staff,status=409)
  assert req('GET',path,headers=staff)['rating']['rating']==4
  assert req('GET',path)['rating']['comment_text']==body['comment_text'] and not req('GET',path)['can_submit']
  req('GET',path,headers=other,status=404)
  with main.db() as c:
   assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'feature_records.%'").fetchone()['n']>=18
   assert c.execute('SELECT COUNT(*) AS n FROM service_request_satisfaction_ratings').fetchone()['n']==1
   assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action='requestdesk.satisfaction.submitted'").fetchone()['n']==1
  report=req('GET','/admin/database/full-integration-audit');assert report['implemented_extension_count']==54 and report['foundation_count']==167 and report['representative_routes_registered']==75
 print('PASS: six record APIs, HR permissions, review immutability, criterion weights, owner-only feedback, audit and persistence ; engine='+engine+'.')
