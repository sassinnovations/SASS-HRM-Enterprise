"""Isolated ATS score evidence regressions, optionally on disposable MySQL."""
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='phase10-test-secret-only-0123456789abcdef0123456789')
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
  with main.db() as c:
   job=c.execute("INSERT INTO jobs(title,department,location,employment_type,created_at) VALUES('Backend QA','IT','Office','Full-time','2026-01-01')").lastrowid
  skills=f'/feature-records/job-skills/{job}'
  def skill(name,required=True,status='Active',years=0):
   return {'skill_name':name,'minimum_years':years,'is_required':required,'requirement_status':status}
  rule=req('POST',skills,skill('Docker',years=4),status=201)
  req('POST',skills,skill('AWS',False),status=201)
  req('POST',skills,skill('Rust',status='Inactive'),status=201)
  jd=req('POST','/job-descriptions',{'title':'Backend QA','description':'Develop Python and SQL systems for test automation','required_skills':'Python','preferred_skills':'docker','job_opening_id':job},status=201)['id']
  candidate=req('POST','/candidate-library',{'name':'Synthetic QA','job_title':'Backend QA','skills_manual':'Python, AWS','raw_fields':{'Total Experience':'8 years'}},headers=manager,status=201)['id']
  path=f'/job-descriptions/{jd}'
  req('GET',path+'/matches',headers=staff,status=403)
  ranked=req('GET',path+'/matches',headers=manager);item=ranked['items'][0]
  assert item['candidate_id']==candidate and item['missing_skills']==['Docker'] and item['preferred_skills_matched']==['AWS']
  assert len(ranked['opening_skill_requirements'])==2 and ranked['skill_years_notice'] and ranked['scoring_version']=='jd-advisory-rules-v2'
  run=req('POST',path+'/match-runs',{},headers=manager,status=201)['run_id'];detail=f'/job-descriptions/match-runs/{run}'
  req('GET',detail,headers=staff,status=403);req('GET',detail,headers={},status=401)
  stored=req('GET',detail,headers=manager)['items'][0];factors=stored['components']
  assert len(factors)==len(item['components']) and abs(sum(x['weight_fraction'] for x in factors)-1)<0.000001
  assert {x['name']:x['evidence_percent'] for x in factors}=={x['name']:x['evidence_percent'] for x in item['components']}
  assert stored['match_score']==item['score_percent']
  req('PUT',skills+'/'+str(rule['id']),skill('Docker',status='Inactive',years=4))
  newer=req('GET',path+'/matches',headers=manager)['items'][0];assert newer['missing_skills']==[] and newer['score_percent']!=item['score_percent']
  assert req('GET',detail,headers=manager)['items'][0]['components']==factors
  with main.db() as c:
   old=c.execute("INSERT INTO recruitment_match_runs(job_description_id,scoring_version,candidate_count,run_status,requested_by,created_at) VALUES(?,?,?,?,?,?)",(jd,'jd-advisory-rules-v1',1,'Completed',ids['ADM'],'2026-01-01')).lastrowid
   c.execute("INSERT INTO recruitment_match_results(run_id,candidate_id,match_score,evidence_summary,reviewed_status,created_at) VALUES(?,?,?,?,?,?)",(old,candidate,70,'{}','NotReviewed','2026-01-01'))
  assert req('GET',f'/job-descriptions/match-runs/{old}',headers=manager)['items'][0]['components']==[]
  assert req('GET',f'/candidate-library/{candidate}',headers=manager)['stage']=='Applied'
  assert req('GET','/admin/database/full-integration-audit')['implemented_extension_count']==54
  print('PASS phase 10:',engine,'structured skills, saved factors, weights, history, authorization and unchanged hiring stage')
