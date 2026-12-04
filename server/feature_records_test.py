"""Isolated SQLite API tests. Production uses the same endpoints through MySQL adapter."""
import os,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',JWT_SECRET='test-feature-records-secret-abcdef-12345678901234567890')
with tempfile.TemporaryDirectory() as temp:
 os.environ['DATABASE_PATH']=str(Path(temp)/'feature-records.sqlite')
 import main
 with TestClient(main.app) as client:
  with main.db() as c:
   for code,role in [('ADMIN','admin'),('STAFF','employee')]:
    c.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)''',(code,code,code.lower()+'@test.invalid',role,'QA','IT','Office','2026-01-01',main.hash_password('TestFeaturePassword123!')))
   eid=c.execute("SELECT id FROM employees WHERE code='STAFF'").fetchone()['id']
   aid=c.execute('INSERT INTO assets(employee_id,asset_name,serial_number,status,assigned_at) VALUES(?,?,?,?,?)',(eid,'Laptop','TEST-01','Assigned','2026-01-01')).lastrowid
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
  second=req('POST','/catalog/projects',{'code':'J2','name':'Other project'},status=201)['id']
  base='/feature-records/'
  cases=[('versions',product,{'version_label':'1.0','lifecycle_state':'planned','release_notes':'Initial'}),('milestones',project,{'milestone_name':'Design','status':'planned'}),('allocations',project,{'employee_id':eid,'role_name':'Engineer','starts_on':'2026-01-01','ends_on':'2026-03-01','allocation_percent':'40.25'}),('warranties',aid,{'provider_name':'Supplier','contract_reference':'W-1','start_date':'2026-01-01','expiry_date':'2027-01-01'})]
  for kind,pid,body in cases:
   path=f'{base}{kind}/{pid}'
   req('GET',base+kind+'/parents',headers={},status=401)
   req('GET',base+kind+'/parents',headers=staff,status=403)
   assert any(p['id']==pid for p in req('GET',base+kind+'/parents'))
   req('GET',path,headers=staff,status=403)
   req('POST',path,body,headers=staff,status=403)
   req('POST',path,{**body,'id':1},status=422)
   record=req('POST',path,body,status=201); rid=record['id']
   assert req('GET',path)[0]['id']==rid
   req('PUT',path+'/'+str(rid),body,headers=staff,status=403)
   # Change a domain-specific value and re-read in a separate HTTP transaction.
   key={'versions':'release_notes','milestones':'milestone_name','allocations':'role_name','warranties':'provider_name'}[kind]
   req('PUT',path+'/'+str(rid),{**body,key:'Revised'})
   assert req('GET',path)[0][key]=='Revised'
   if kind in ('versions','allocations','warranties'): req('POST',path,body,status=409)
   if kind=='milestones':
    req('PUT',f'{base}{kind}/{second}/{rid}',body,status=404)
    completed=req('POST',path,{**body,'status':'complete'},status=201)
    assert completed['completed_at']
    req('DELETE',path+'/'+str(completed['id'])+'?confirm=DELETE',status=409)
    req('PUT',path+'/'+str(completed['id']),body,status=409)
   if kind=='versions':
    req('POST',f'{base}versions/{project}',body,status=404)
    req('POST',path,{**body,'version_label':'2.0','lifecycle_state':'released'},status=422)
    released=req('POST',path,{**body,'version_label':'2.0','lifecycle_state':'released','released_on':'2026-01-01'},status=201)
    req('DELETE',path+'/'+str(released['id'])+'?confirm=DELETE',status=409)
    req('PUT',path+'/'+str(released['id']),body,status=409)
   if kind=='allocations':
    req('POST',path,{**body,'starts_on':'2026-02-01'},status=409)
    req('POST',path,{**body,'allocation_percent':101},status=422)
    req('POST',path,{**body,'ends_on':'2025-01-01'},status=422)
   if kind=='warranties': req('POST',path,{**body,'expiry_date':'2025-01-01'},status=422)
   req('DELETE',path+'/'+str(rid),status=422)
   req('DELETE',path+'/'+str(rid)+'?confirm=DELETE',headers=staff,status=403)
   req('DELETE',path+'/'+str(rid)+'?confirm=DELETE')
   assert all(x['id']!=rid for x in req('GET',path))
  req('GET','/admin/database/full-integration-audit',headers=staff,status=403)
  report=req('GET','/admin/database/full-integration-audit')
  assert report['table_count']==380 and report['feature_count']==75 and report['representative_routes_registered']==75
  assert report['implemented_extension_count']==54 and not report['live_verified']
  with main.db() as c:
   assert c.execute("SELECT COUNT(*) AS n FROM audit_events WHERE action LIKE 'feature_records.%'").fetchone()['n']>=12
  print('PASS: 4 extension CRUD workflows, 75 representative routes, 380 table inventory, ownership, authorization, validation, audit and protected deletes (SQLite only).')
