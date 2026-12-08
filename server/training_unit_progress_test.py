"""Real HTTP transactions on disposable SQLite; no production database writes."""
import os,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',JWT_SECRET='training-progress-isolated-test-secret-012345678901234567890')
with tempfile.TemporaryDirectory() as temp:
 os.environ['DATABASE_PATH']=str(Path(temp)/'training.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   for code,role in [('ADMIN','admin'),('STUDENT','employee'),('OTHER','employee')]:
    c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestLearningPassword123!')))
  def token(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'TestLearningPassword123!'})
   assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,student,other=map(token,('ADMIN','STUDENT','OTHER'))
  def req(method,path,body=None,headers=admin,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers)
   assert r.status_code==status,(method,path,r.status_code,r.text)
   return r.json()
  def course(title): return req('POST','/training/courses',{'title':title,'category':'QA','duration_hours':1},status=201)['id']
  first,second=course('Course A'),course('Course B')
  def unit(course_id,num,required=True): return req('POST',f'/feature-records/learning-units/{course_id}',{'unit_no':num,'unit_title':f'Unit {num}','required_flag':required},status=201)['id']
  u1,u2,u3,cross=unit(first,1),unit(first,2),unit(first,3,False),unit(second,1)
  en=req('POST','/training/enrollments',{'course_id':first},headers=student,status=201)['id']
  path=f'/training/enrollments/{en}'
  req('GET',path+'/units',headers={},status=401)
  req('GET',path+'/units',headers=other,status=404)
  req('PUT',path+f'/units/{u1}',{'progress_percent':100},headers=other,status=404)
  initial=req('GET',path+'/units',headers=student)
  assert initial['status']=='Enrolled' and len(initial['units'])==3 and all(u['progress_percent']==0 for u in initial['units'])
  req('PATCH',path,{'status':'Completed'},headers=student,status=409)
  req('PUT',path+f'/units/{cross}',{'progress_percent':100},headers=student,status=404)
  for bad in (-1,101,20.5,'10',True): req('PUT',path+f'/units/{u1}',{'progress_percent':bad},headers=student,status=422)
  req('PUT',path+f'/units/{u1}',{'progress_percent':40},headers=student)
  assert req('GET',path+'/units',headers=student)['status']=='In Progress'
  done=req('PUT',path+f'/units/{u1}',{'progress_percent':100},headers=student)
  assert done['completed_at']
  assert req('PUT',path+f'/units/{u1}',{'progress_percent':100},headers=student)['completed_at']==done['completed_at']
  req('PATCH',path,{'status':'Completed'},headers=student,status=409)
  req('PUT',path+f'/units/{u2}',{'progress_percent':100},headers=admin)
  req('PATCH',path,{'status':'Completed'},headers=student)
  final=req('GET',path+'/units',headers=student)
  assert final['status']=='Completed' and [u['progress_percent'] for u in final['units']]==[100,100,0]
  req('PUT',path+f'/units/{u1}',{'progress_percent':0},headers=student,status=409)
  req('PATCH',path,{'status':'In Progress'},headers=student)
  assert req('PUT',path+f'/units/{u1}',{'progress_percent':0},headers=student)['completed_at'] is None
  req('PATCH',path,{'status':'Completed'},headers=student,status=409)
  # An existing course without units preserves the legacy completion behavior.
  empty=course('Legacy course')
  legacy=req('POST','/training/enrollments',{'course_id':empty},headers=student,status=201)['id']
  req('PATCH',f'/training/enrollments/{legacy}',{'status':'Completed'},headers=student)
  with main.db() as c:
   assert c.execute('SELECT COUNT(*) AS n FROM training_enrollment_unit_progress WHERE enrollment_id=?',(en,)).fetchone()['n']==2
   assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action='training.unit_progress.updated'").fetchone()['n']==5
 print('PASS: employee enrollment progress, scoped authorization, wrong-course rejection, persisted updates, completion gating, audit and legacy compatibility (SQLite only).')
