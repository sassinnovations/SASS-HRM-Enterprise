"""Phase 7 evidence, reservations and confidential milestones, isolated SQLite."""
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
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE=engine,JWT_SECRET='phase7-test-secret-0123456789abcdef0123456789')
with tempfile.TemporaryDirectory() as temp:
 os.environ['DATABASE_PATH']=str(Path(temp)/'phase7.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   ids={}
   for code,role in [('ADMIN','admin'),('STAFF','employee'),('OTHER','employee')]:
    ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestFeaturePassword123!'))).lastrowid
   eid,aid=ids['STAFF'],ids['ADMIN']
   asset=c.execute("INSERT INTO assets(employee_id,asset_name,serial_number,status,assigned_at) VALUES(?,?,?,?,?)",(eid,'QA laptop','QA-123','Assigned','2026-01-01')).lastrowid
   case=c.execute("INSERT INTO employee_voice_cases(reporter_id,category,title,description,resolution_note,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",(eid,'Other','QA concern','Synthetic test case','','2026-01-01','2026-01-01')).lastrowid
   own=c.execute("INSERT INTO employee_voice_cases(reporter_id,category,title,description,resolution_note,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",(aid,'Other','Own QA concern','Synthetic test case','','2026-01-01','2026-01-01')).lastrowid
   plan=c.execute("INSERT INTO performance_development_plans(employee_id,title,focus_area,success_outcome,support_needed,target_date,created_by,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)",(eid,'QA plan','Skill','Improve','None','2090-01-01',aid,'2026-01-01','2026-01-01')).lastrowid
   milestone=c.execute("INSERT INTO performance_development_milestones(plan_id,title,due_on,created_by,created_at) VALUES(?,?,?,?,?)",(plan,'QA milestone','2089-01-01',aid,'2026-01-01')).lastrowid
  def auth(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'TestFeaturePassword123!'})
   assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,staff,other=map(auth,['ADMIN','STAFF','OTHER'])
  def req(method,path,body=None,headers=admin,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers)
   assert r.status_code==status,(method,path,r.status_code,r.text)
   return r.json()
  base='/feature-records/'
  v=f'{base}voice-milestones/{case}'; d=f'{base}development-evidence/{milestone}'; a=f'{base}asset-reservations/{asset}'
  voice={'milestone':'Investigate','due_at':'2090-01-01T12:00:00','outcome':'','completed':False}
  evidence={'evidence_reference':'QA-reference','review_status':'pending'}
  reserve={'employee_id':eid,'starts_at':'2090-01-01T12:00:00','ends_at':'2090-01-01T13:00:00','reservation_status':'pending'}
  for path,kind,pid,body in [(v,'voice-milestones',case,voice),(d,'development-evidence',milestone,evidence),(a,'asset-reservations',asset,reserve)]:
   assert any(r['id']==pid for r in req('GET',base+kind+'/parents'))
   req('GET',path,headers=staff,status=403)
   req('POST',path,body,headers=staff,status=403)
   req('POST',path,body,headers={},status=401)
   req('POST',path,{**body,'invalid':True},status=422)
   rec=req('POST',path,body,status=201)
   assert req('GET',path)[0]['id']==rec['id']
   req('PUT',path+'/'+str(rec['id']),body)
   req('DELETE',path+'/'+str(rec['id']),status=422)
   req('DELETE',path+'/'+str(rec['id'])+'?confirm=DELETE')
   assert req('GET',path)==[]
  assert not any(r['id']==own for r in req('GET',base+'voice-milestones/parents'))
  req('GET',f'{base}voice-milestones/{own}',status=403)
  req('POST',f'{base}voice-milestones/{own}',voice,status=403)
  vid=req('POST',v,voice,status=201)['id']
  req('POST',f'/voice/cases/{case}/decision',{'status':'In Review'})
  req('POST',f'/voice/cases/{case}/decision',{'status':'Resolved','resolution_note':'Review completed'},status=409)
  req('PUT',v+'/'+str(vid),{**voice,'completed':True},status=422)
  req('PUT',v+'/'+str(vid),{**voice,'completed':True,'outcome':'Reviewed'})
  assert req('GET',v)[0]['completed']
  req('DELETE',v+'/'+str(vid)+'?confirm=DELETE',status=409)
  req('POST',f'/voice/cases/{case}/decision',{'status':'Resolved','resolution_note':'Review completed'})
  req('POST',v,voice,status=409)
  did=req('POST',d,evidence,status=201)['id']
  req('PATCH',f'/performance-growth/milestones/{milestone}/completion?complete=true',headers=staff,status=409)
  req('PUT',d+'/'+str(did),{**evidence,'review_status':'accepted','evidence_reference':'new'},status=422)
  req('PUT',d+'/'+str(did),{**evidence,'review_status':'accepted'})
  req('DELETE',d+'/'+str(did)+'?confirm=DELETE',status=409)
  req('PATCH',f'/performance-growth/milestones/{milestone}/completion?complete=true',headers=staff)
  req('POST',d,evidence,status=409)
  req('POST',a,{**reserve,'ends_at':reserve['starts_at']},status=422)
  approved={**reserve,'reservation_status':'approved'}
  rid=req('POST',a,approved,status=201)['id']
  req('POST',a,approved,status=409)
  req('POST',a,{**approved,'starts_at':reserve['ends_at'],'ends_at':'2090-01-01T14:00:00'},status=201)
  req('PUT',a+'/'+str(rid),{**approved,'employee_id':aid},status=409)
  req('DELETE',a+'/'+str(rid)+'?confirm=DELETE',status=409)
  req('PUT',a+'/'+str(rid),{**approved,'reservation_status':'cancelled'})
  req('POST',a,approved,status=201)
  with main.db() as c: assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'feature_records.%'").fetchone()['n']>=14
  report=req('GET','/admin/database/full-integration-audit');assert report['implemented_extension_count']==54 and report['foundation_count']==167
  print('PASS phase 7:',engine,'three workflows, completion guards, overlap checks, permissions and audit')
