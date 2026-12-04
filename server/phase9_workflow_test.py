"""Isolated revision and pulse regressions, optionally on disposable MySQL."""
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
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='phase9-test-secret-only-0123456789abcdef0123456789')
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
 import main
 from module_excel_center import build_xlsx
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
  base='/workforce/task-templates';body={'title':'New hire checklist','guidance':'Initial guidance','priority':'Normal','due_offset_days':3}
  tid=req('POST',base,body,status=201)['id'];path=f'{base}/{tid}';hist=path+'/revisions'
  assert req('GET',hist)[0]['snapshot']['guidance']=='Initial guidance'
  req('GET',hist,headers=manager,status=403);req('GET',hist,headers=staff,status=403);req('GET',hist,headers={},status=401)
  req('PUT',path,body);assert len(req('GET',hist))==1
  req('PUT',path,{**body,'guidance':'Updated instructions'});req('PATCH',path,{'active':False});req('PATCH',path,{'active':False});req('PATCH',path,{'active':True})
  snapshots=req('GET',hist);assert [x['revision_no'] for x in snapshots]==[4,3,2,1];assert snapshots[1]['snapshot']['active'] is False and snapshots[0]['snapshot']['active'] is True
  assert req('GET',hist+'?limit=1&offset=2')[0]['revision_no']==2
  # Legacy template captured only on its next change.
  with main.db() as c:
   legacy=c.execute('INSERT INTO hr_task_templates(title,guidance,priority,due_offset_days,created_by,created_at) VALUES(?,?,?,?,?,?)',('Legacy template','Before upgrade','Normal',3,ids['ADM'],'2026-01-01')).lastrowid
  req('PUT',f'{base}/{legacy}',{**body,'title':'Legacy template','guidance':'After upgrade'});assert req('GET',f'{base}/{legacy}/revisions')[1]['snapshot']['guidance']=='Before upgrade'
  req('PATCH',path,{'active':False});req('DELETE',path,{'confirm':'DELETE','reason':'Test unused template removal'});req('GET',hist,status=404)
  with main.db() as c:
   assert c.execute('SELECT COUNT(*) AS n FROM hr_task_template_revisions WHERE template_id IS NULL').fetchone()['n']==5
  payload={'filename':'templates.xlsx','file_base64':base64.b64encode(build_xlsx([('Import',['title','guidance','priority','due_offset_days'],[['Imported template','Excel snapshot','Normal',7]])])).decode()}
  excel='/admin/excel/import/hr_task_templates';preview=req('POST',excel+'/preview',payload);req('POST',excel+'/commit',{**payload,'preview_token':preview['preview_token']},status=201)
  imported=next(x['id'] for x in req('GET',base) if x['title']=='Imported template');assert req('GET',f'{base}/{imported}/revisions')[0]['snapshot']['guidance']=='Excel snapshot'
  survey={'title':'Pulse feedback','question':'How is the workplace experience?','choices':['Excellent','Needs attention','Good']}
  req('POST','/surveys',survey,headers=staff,status=403);sid=req('POST','/surveys',survey,status=201)['id'];sp=f'/surveys/{sid}'
  with main.db() as c:
   q=c.execute('SELECT id,prompt,response_type FROM employee_pulse_question_bank WHERE survey_id=?',(sid,)).fetchone();assert q['prompt']==survey['question'] and q['response_type']=='choice'
   opts=c.execute('SELECT option_label FROM employee_pulse_question_options WHERE question_id=? ORDER BY option_order',(q['id'],)).fetchall();assert [x['option_label'] for x in opts]==survey['choices']
  assert next(x for x in req('GET','/surveys',headers=staff) if x['id']==sid)['choices']==survey['choices']
  req('POST',sp+'/responses',{'answer_index':3},headers=staff,status=422)
  req('POST',sp+'/responses',{'answer_index':1},headers=staff,status=201);req('POST',sp+'/responses',{'answer_index':1},headers=staff,status=409)
  assert req('GET',sp+'/results')['results'] is None;req('GET',sp+'/results',headers=staff,status=403)
  req('POST',sp+'/responses',{'answer_index':1},headers=manager,status=201);req('POST',sp+'/responses',{'answer_index':0},status=201)
  assert req('GET',sp+'/results')['results'][1]=={'choice':'Needs attention','count':2}
  req('PATCH',sp,{'status':'Closed'});req('POST',sp+'/responses',{'answer_index':0},headers=staff,status=409)
  # Existing votes are never reinterpreted by incompatible normalized data.
  with main.db() as c:
   c.execute('UPDATE employee_pulse_question_options SET option_label=? WHERE question_id=? AND option_order=2',('Changed label',q['id']))
   old=c.execute('INSERT INTO surveys(title,question,choices,created_at) VALUES(?,?,?,?)',('Old survey','Original question?',json.dumps(['Yes','No']),'2026-01-01')).lastrowid
  assert req('GET',sp+'/results')['results'][1]['choice']=='Needs attention'
  assert next(x for x in req('GET','/surveys',headers=staff) if x['id']==old)['choices']==['Yes','No']
  report=req('GET','/admin/database/full-integration-audit');assert report['implemented_extension_count']==54 and report['foundation_count']==167
  print('PASS phase 9:',engine,'template revisions, import, legacy baseline, permissions, retained history, normalized pulse options and privacy')
