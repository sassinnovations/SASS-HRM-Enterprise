"""Isolated Timesheet and benefit workflow regressions, optionally on disposable MySQL."""
import os,tempfile,json,base64,re
from pathlib import Path
from fastapi.testclient import TestClient
engine='mysql' if os.environ.get('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql':
 from mysql_backend import raw_mysql_connection
 assert re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.environ.get('MYSQL_DATABASE',''))
 assert os.environ.get('MYSQL_HOST')=='127.0.0.1'
 raw=raw_mysql_connection()
 try:
  with raw.cursor() as cur:
   cur.execute('SELECT COUNT(*) AS n FROM information_schema.tables WHERE table_schema=DATABASE()')
   assert cur.fetchone()['n']==0
 finally:raw.close()
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='phase11-test-secret-only-0123456789abcdef0123456789')
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   ids={}
   for code,role in [('ADM','admin'),('MGR','manager'),('EMP','employee')]:
    ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestFeaturePassword123!'))).lastrowid
  def login(code):
   x=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'TestFeaturePassword123!'});assert x.status_code==200,x.text
   return {'Authorization':'Bearer '+x.json()['token']}
  admin,manager,staff=map(login,['ADM','MGR','EMP'])
  def req(method,path,body=None,headers=admin,status=200):
   x=client.request(method,'/api'+path,json=body,headers=headers);assert x.status_code==status,(method,path,x.status_code,x.text)
   return x.json()
  from datetime import date
  with main.db() as c:
   c.execute('UPDATE employees SET manager_id=? WHERE id=?',(ids['MGR'],ids['EMP']))
  day=date.today().isoformat()
  item=req('POST','/timesheets',{'work_day':day,'project':'Synthetic project','hours':6},headers=staff,status=201)['id']
  path=f'/timesheets/{item}'
  req('PUT',path,{'hours':7.25,'reason':'Corrected time'},headers=staff)
  req('PUT',path,{'hours':7.1,'reason':'Invalid fraction'},headers=staff,status=422)
  req('PUT',path,{'hours':8,'reason':'Unauthorized edit'},headers=manager,status=403)
  req('POST','/timesheets',{'work_day':day,'project':'Second project','hours':8},headers=staff,status=201)
  req('PUT',path,{'hours':9,'reason':'Exceeds cap'},headers=staff,status=422)
  req('POST',path+'/submit',headers=staff)
  req('PUT',path,{'hours':6,'reason':'Late edit'},headers=staff,status=409)
  req('POST',path+'/decision',{'decision':'Approved'},headers=manager)
  h=req('GET',path+'/history',headers=staff)
  assert [x['change_reason'] for x in h]==['Approved','Submitted','Edited: Corrected time','Created'],h
  assert float(h[2]['hours_before'])==6 and float(h[2]['hours_after'])==7.25
  assert req('GET',path+'/history',headers=manager)==h
  req('GET',path+'/history',headers={},status=401)
  with main.db() as c:
   other=c.execute("INSERT INTO timesheet_entries(employee_id,work_day,project,hours,created_at) VALUES(?,?,?,?,?)",(ids['ADM'],day,'Legacy',2,day)).lastrowid
  req('GET',f'/timesheets/{other}/history',headers=staff,status=403)
  assert req('GET',f'/timesheets/{other}/history')==[]
  plan=req('POST','/benefits/plans',{'name':'Synthetic benefit','category':'Test','description':'Synthetic test benefit plan only'},status=201)['id']
  enrollment=req('POST','/benefits/enrollments',{'plan_id':plan},headers=staff,status=201)['id']
  b=f'/benefits/enrollments/{enrollment}'
  assert req('GET',b+'/history',headers=staff)[0]['review_status']=='pending'
  req('GET',b+'/history',headers=manager,status=403)
  req('POST','/benefits/enrollments',{'plan_id':plan},headers=staff,status=409)
  req('POST',f'/compensation/benefits/{enrollment}/verify',{'decision':'Verified','notes':'Synthetic HR review'})
  assert req('GET',b+'/history')[0]['review_status']=='approved'
  req('POST',b+'/cancel',headers=staff)
  req('POST',f'/compensation/benefits/{enrollment}/verify',{'decision':'Not Eligible','notes':'Cannot review cancelled'},status=409)
  assert req('POST','/benefits/enrollments',{'plan_id':plan},headers=staff,status=201)['id']==enrollment
  h=req('GET',b+'/history',headers=staff)
  assert [(x['change_type'],x['review_status']) for x in h]==[('enroll','pending'),('cancel','approved'),('enroll','approved')],h
  req('POST',f'/compensation/benefits/{enrollment}/verify',{'decision':'Not Eligible','notes':'Synthetic rejection'})
  assert req('GET',b+'/history')[0]['review_status']=='rejected'
  print('PASS phase 11:',engine,'timesheet edits and history, daily limit, permissions, benefit lifecycle and review history')
