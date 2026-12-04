"""Six additional workflows exercised against an isolated SQLite database."""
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
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE=engine,JWT_SECRET='phase4-test-secret-0123456789abcdef0123456789')
with tempfile.TemporaryDirectory() as temp:
 os.environ['DATABASE_PATH']=str(Path(temp)/'phase4.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   ids={}
   for code,role in [('ADMIN','admin'),('STAFF','employee'),('OTHER','employee')]:
    ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestFeaturePassword123!'))).lastrowid
   eid,other=ids['STAFF'],ids['OTHER']
   leave=c.execute('INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at) VALUES(?,?,?,?,?,?,?,?)',(eid,'2027-01-01','2027-01-03','Annual','Test',3,'Approved','2026-01-01')).lastrowid
  def auth(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'TestFeaturePassword123!'})
   assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  admin,staff,second=map(auth,['ADMIN','STAFF','OTHER'])
  def req(method,path,body=None,headers=admin,status=200):
   r=client.request(method,'/api'+path,json=body,headers=headers)
   assert r.status_code==status,(method,path,r.status_code,r.text)
   return r.json()
  onboard=req('POST','/onboarding',{'employee_id':eid,'title':'Equipment','due_date':'2027-01-02'},status=201)['id']
  asset=req('POST','/assets',{'employee_id':eid,'asset_name':'Laptop','serial_number':'QA-123'},status=201)['id']
  wrong_asset=req('POST','/assets',{'employee_id':other,'asset_name':'Laptop','serial_number':'QA-124'},status=201)['id']
  checkin=req('POST','/performance-v2/checkins',{'employee_id':eid,'meeting_on':'2026-01-01','discussion':'Test agenda','action_items':''},status=201)['id']
  base='/feature-records/'
  pos={'position_title':'Analyst','effective_from':'2026-01-01','effective_to':'2026-12-31','change_reason':'Initial'}
  skill={'assessment_name':'Python','assessed_at':'2026-01-02T09:00','score':85.5,'assessor_note':'Manual result'}
  avail={'starts_at':'2027-01-01T09:00','ends_at':'2027-01-01T17:00','availability':'available','timezone_name':'Asia/Kolkata'}
  equip={'asset_id':None,'equipment_category':'Laptop','needed_by':'2027-01-01','request_status':'requested'}
  hand={'cover_employee_id':other,'handover_title':'Support queue','due_date':'2027-01-02','completed':False}
  agenda={'item_order':1,'topic':'Next quarter','item_status':'planned'}
  cases=[('position-history',eid,pos,{'position_title':'Senior Analyst'},{'effective_to':'2025-01-01'}),('skill-assessments',eid,skill,{'score':90},{'score':101}),('shift-availability',eid,avail,{'availability':'preferred'},{'timezone_name':'Invalid/Zone'}),('onboarding-equipment',onboard,equip,{'needed_by':'2027-01-02'},{'request_status':'allocated'}),('leave-handovers',leave,hand,{'handover_title':'New topic'},{'cover_employee_id':eid}),('checkin-agenda',checkin,agenda,{'topic':'New agenda'},{'item_order':0})]
  for kind,pid,body,changes,bad in cases:
   path=base+f'{kind}/{pid}'
   req('GET',base+kind+'/parents',headers={},status=401)
   req('GET',base+kind+'/parents',headers=staff,status=403)
   assert any(x['id']==pid for x in req('GET',base+kind+'/parents'))
   req('GET',path,headers=staff,status=403)
   req('POST',path,body,headers=staff,status=403)
   req('POST',path,{**body,**bad},status=422)
   req('POST',path,{**body,'unapproved_column':1},status=422)
   req('POST',base+kind+'/999999',body,status=404)
   rid=req('POST',path,body,status=201)['id']; item=path+'/'+str(rid)
   assert req('GET',path)[0]['id']==rid
   req('PUT',item,{**body,**changes},headers=second,status=403)
   req('PUT',item,{**body,**changes})
   assert all(req('GET',path)[0][k]==v for k,v in changes.items()),kind
   req('DELETE',item,status=422)
   req('DELETE',item+'?confirm=DELETE',headers=staff,status=403)
   req('DELETE',item+'?confirm=DELETE')
   assert req('GET',path)==[]
  path=base+f'position-history/{eid}'; row=req('POST',path,pos,status=201)
  req('POST',path,{**pos,'effective_from':'2026-06-01'},status=409)
  req('POST',path,{**pos,'effective_from':'2027-01-01','effective_to':None},status=201)
  req('PUT',base+f'position-history/{other}/{row["id"]}',pos,status=404)
  path=base+f'shift-availability/{eid}';req('POST',path,avail,status=201)
  req('POST',path,{**avail,'starts_at':'2027-01-01T10:00'},status=409)
  req('POST',path,{**avail,'starts_at':'2027-01-01T17:00','ends_at':'2027-01-01T18:00'},status=201)
  path=base+f'onboarding-equipment/{onboard}';row=req('POST',path,equip,status=201);item=path+'/'+str(row['id'])
  req('PATCH',f'/onboarding/{onboard}',{'status':'Completed'},headers=staff,status=409)
  req('PUT',item,{**equip,'asset_id':wrong_asset,'request_status':'allocated'},status=422)
  req('PUT',item,{**equip,'asset_id':asset,'request_status':'allocated'})
  req('POST',f'/assets/{asset}/lifecycle',{'action':'Return','note':'test'},status=409)
  req('POST',path,{**equip,'asset_id':asset,'request_status':'allocated'},status=409)
  req('PUT',item,{**equip,'asset_id':asset,'request_status':'delivered'})
  req('DELETE',item+'?confirm=DELETE',status=409)
  req('PATCH',f'/onboarding/{onboard}',{'status':'Completed'},headers=staff)
  req('POST',path,equip,status=409)
  path=base+f'leave-handovers/{leave}';row=req('POST',path,{**hand,'completed':True},status=201);assert row['completed'] and row['completed_at']
  req('PUT',path+'/'+str(row['id']),hand,status=409)
  req('DELETE',path+'/'+str(row['id'])+'?confirm=DELETE',status=409)
  path=base+f'checkin-agenda/{checkin}';row=req('POST',path,{**agenda,'item_status':'discussed'},status=201)
  req('POST',path,agenda,status=409)
  req('PUT',path+'/'+str(row['id']),agenda,status=409)
  req('DELETE',path+'/'+str(row['id'])+'?confirm=DELETE',status=409)
  with main.db() as c:
   assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'feature_records.%'").fetchone()['n']>=18
  report=req('GET','/admin/database/full-integration-audit')
  assert report['implemented_extension_count']==54 and report['foundation_count']==167 and report['representative_routes_registered']==75
 print('PASS: six additional record APIs, role enforcement, validation, persistence, overlap checks, onboarding/asset custody gates, completion protection, audit; engine='+engine+'.')
