"""Synthetic SQLite / disposable MySQL tax comparison, privacy and immutable revision tests."""
import os,re,tempfile,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test' or Path(__file__).with_name('.env').exists()):
 raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='tax-reference-isolated-testing-only-0123456789abcdef',AI_COPILOT_GENERATION='0',AI_API_KEY='')
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'db.sqlite')
 import main
 from payroll_engine import estimate_tax
 with TestClient(main.app) as client:
  with main.db() as c:
   for code,role in [('TAXADM','admin'),('TAXADM2','admin'),('TAXEMP','employee')]:
    c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',main.hash_password('SyntheticTax123!')))
  def auth(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticTax123!'});assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  hr,hr2,employee=map(auth,['TAXADM','TAXADM2','TAXEMP'])
  compare='/api/payroll-v2/tax-compare';history='/api/payroll-v2/tax-rule-history'
  assert client.post(compare,json={'country':'IN','annual_gross':1000000}).status_code==401
  assert client.get(history,params={'country':'IN'},headers=employee).status_code==403
  assert client.post(history,json={'country':'IN'},headers=employee).status_code==403
  for country,gross,deductions,modes in [('IN',1800000,150000,('new','old')),('GB',65000,1000,('standard','scotland')),('US',90000,0,('single','married_joint','head_household','married_separate'))]:
   r=client.post(compare,headers=employee,json={'country':country,'annual_gross':gross,'deductions':deductions});assert r.status_code==200,r.text
   assert r.headers['cache-control']=='private, no-store'
   data=r.json();assert tuple(x['regime'] for x in data['results'])==modes
   for x in data['results']:
    expected=estimate_tax(country,gross,x['regime'],0 if country=='IN' and x['regime']=='new' else deductions)
    assert x==expected
  for payload in [{'country':'US','annual_gross':1000,'deductions':1},{'country':'IN','annual_gross':5000001},{'country':'GB','annual_gross':100,'deductions':101},{'country':'AU','annual_gross':1000}]:
   assert client.post(compare,headers=employee,json=payload).status_code==422
  assert client.get(history,params={'country':'IN'},headers=hr).json()['items']==[]
  with ThreadPoolExecutor(max_workers=2) as pool:
   result=list(pool.map(lambda headers:client.post(history,headers=headers,json={'country':'IN'}),[hr,hr2]))
  assert all(r.status_code==200 for r in result),[r.text for r in result]
  assert sum(r.json()['created'] for r in result)==1
  assert len({r.json()['id'] for r in result})==1
  for country in ('GB','US','AU','AE'):
   r=client.post(history,headers=hr,json={'country':country});assert r.status_code==200,r.text
   assert r.json()['revision_number']==1
  for country in ('IN','GB','US','AU','AE'):
   r=client.get(history,headers=hr,params={'country':country});assert r.status_code==200,r.text
   data=r.json();assert len(data['items'])==1 and data['current']['country']==country
   assert len(data['current']['engine_sha256'])==64
   assert data['items'][0]['engine_sha256']==data['current']['engine_sha256']
   assert data['current']['modes']
   assert not client.post(history,headers=hr,json={'country':country}).json()['created']
  with main.db() as c:
   assert c.execute('SELECT COUNT(*) FROM tax_rule_set_revisions').fetchone()[0]==5
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='tax_reference_recorded'").fetchone()[0]==5
   for row in c.execute('SELECT rules_json FROM tax_rule_set_revisions').fetchall():
    data=json.loads(row[0]) if isinstance(row[0],str) else row[0];assert 'annual_gross' not in data and 'employee_id' not in data
   assert c.execute('SELECT COUNT(*) FROM salary_packages').fetchone()[0]==0
   assert c.execute('SELECT COUNT(*) FROM pay_runs_v2').fetchone()[0]==0
 print('PASS: eight same-currency scenarios; validation; no-cache; HR-only reference snapshots; concurrent deduplication; five jurisdictions; audit and salary privacy.')
