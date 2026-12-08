"""Individual session revocation, distinct JWTs, legacy and all-session compatibility."""
import os,re,tempfile,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test'):
    raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='synthetic-phase17-test-only-0123456789abcdef012345',AI_COPILOT_GENERATION='0',AI_API_KEY='')
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'test.sqlite')
 import main,jwt
 from datetime import datetime,timezone,timedelta
 with TestClient(main.app) as client:
  with main.db() as c:
   ids={}
   for code in ('P17EMP','P17OTHER'):
    ids[code]=c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,code,code.lower()+'@test.invalid','employee','QA','QA','QA','2026-01-01',main.hash_password('SyntheticPhase17!'))).lastrowid
  def login(code='P17EMP'):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':'SyntheticPhase17!'}); assert r.status_code==200,r.text
   return r.json()['token']
  def h(t): return {'Authorization':'Bearer '+t}
  def get(t): return client.get('/api/auth/me',headers=h(t)).status_code
  def revoke(t): return client.post('/api/auth/logout-current',headers=h(t))
  a,b,other=login(),login(),login('P17OTHER')
  assert a!=b and jwt.decode(a,main.JWT_SECRET,algorithms=['HS256'],issuer=main.JWT_ISSUER)['jti']!=jwt.decode(b,main.JWT_SECRET,algorithms=['HS256'],issuer=main.JWT_ISSUER)['jti']
  assert client.post('/api/auth/logout-current').status_code==401
  assert get(a+'=')==200  # Decoder accepts this signature encoding before logout.
  # Two simultaneous requests can both succeed or the second may see 401; exactly one record/audit.
  with ThreadPoolExecutor(max_workers=2) as pool: statuses=[r.status_code for r in pool.map(revoke,[a,a])]
  assert 200 in statuses and all(x in (200,401) for x in statuses),statuses
  assert get(a)==401 and get(b)==200 and get(other)==200
  assert revoke(a).status_code==401
  # JWT signature padding variation must not bypass revocation.
  assert get(a+'=')==401
  with main.db() as c:
   row=c.execute('SELECT employee_id,session_digest,reason_code FROM employee_security_session_revocations').fetchone()
   assert row['employee_id']==ids['P17EMP'] and row['session_digest']==hashlib.sha256(a.rsplit('.',1)[0].encode()).hexdigest() and row['reason_code']=='owner_logout'
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action='auth.logout_current'").fetchone()[0]==1
  # Old issued tokens without jti remain valid, and their signed body is revocable.
  legacy=jwt.encode({'sub':str(ids['P17EMP']),'iss':main.JWT_ISSUER,'ver':0,'exp':datetime.now(timezone.utc)+timedelta(hours=1)},main.JWT_SECRET,algorithm='HS256')
  assert get(legacy)==200 and revoke(legacy).status_code==200 and get(legacy)==401 and get(b)==200
  d=login();assert client.post('/api/security/me/revoke-all',headers=h(b)).status_code==200
  assert get(d)==401 and get(b)==401 and get(other)==200
  e,f=login(),login();assert client.post('/api/auth/logout',headers=h(e)).status_code==200
  assert get(e)==401 and get(f)==401 and get(other)==200
  assert get(login())==200
 print('PASS: current-session revocation, duplicate requests, signature encoding, legacy tokens, owner isolation, all-session compatibility')
