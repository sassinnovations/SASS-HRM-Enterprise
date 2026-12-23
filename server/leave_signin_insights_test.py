"""Synthetic database regression for team leave reports and admin security insights."""
import csv, io, os, re, tempfile
from datetime import datetime, timezone, timedelta
from pathlib import Path
engine='mysql' if os.getenv('SASS_HRM_DISPOSABLE_MYSQL_TEST')=='1' else 'sqlite'
if engine=='mysql' and (not re.fullmatch(r'sass_hrm_test_[0-9a-f]{12}',os.getenv('MYSQL_DATABASE','')) or os.getenv('MYSQL_HOST')!='127.0.0.1' or os.getenv('MYSQL_USER')!='sass_test' or Path(__file__).with_name('.env').exists()):
 raise SystemExit('Refusing non-disposable MySQL configuration')
os.environ.update(DB_ENGINE=engine,SASS_HRM_TESTING='1',JWT_SECRET='leave-security-isolated-testing-only-0123456789abc',AI_COPILOT_GENERATION='0',AI_API_KEY='')
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory() as tmp:
 os.environ['DATABASE_PATH']=str(Path(tmp)/'db.sqlite')
 import main
 with TestClient(main.app) as client:
  now=datetime.now(timezone.utc);year=now.year
  password='SyntheticReports123!'
  with main.db() as c:
   hashed=main.hash_password(password)
   def add(code,name,role='employee',manager=None):
    return c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active,manager_id) VALUES(?,?,?,?,?,?,?,?,?,1,?)',(code,name,code.lower()+'@test.invalid',role,'QA','QA','QA','2026-01-01',hashed,manager)).lastrowid
   admin=add('LADMIN','Admin QA','admin');mgr=add('LMGR','Manager QA','manager');emp=add('LTEAM','=QA staff',manager=mgr);other=add('LOTHER','Other QA');deleted=add('LDEL','Deleted QA',manager=mgr)
   c.execute('UPDATE employees SET account_deleted_at=?,account_active=0 WHERE id=?',(now.isoformat(),deleted))
   c.execute("INSERT INTO leave_entitlements(leave_type,days,updated_at,active,max_days,notice_days,description) VALUES('QA Leave',10,?,1,30,0,'')",(now.isoformat(),))
   c.execute("INSERT INTO leave_entitlements(leave_type,days,updated_at,active,max_days,notice_days,description) VALUES('QA Archive',5,?,0,30,0,'')",(now.isoformat(),))
   def leave(owner,days,status,month=1,yr=year,cat='QA Leave'):
    return c.execute('INSERT INTO leave_requests(employee_id,start_date,end_date,leave_type,reason,days,status,created_at) VALUES(?,?,?,?,?,?,?,?)',(owner,f'{yr}-{month:02}-01',f'{yr}-{month:02}-{days:02}',cat,'confidential reason QA',days,status,now.isoformat())).lastrowid
   leave(emp,7,'Approved');leave(emp,5,'Pending',2);leave(emp,2,'Rejected',3);leave(emp,2,'Cancelled',4);leave(emp,3,'Approved',yr=year-1);leave(emp,1,'Approved',cat='QA Archive');leave(deleted,4,'Approved');leave(other,9,'Approved')
   def event(owner,days):return c.execute('INSERT INTO account_login_events(employee_id,created_at) VALUES(?,?)',(owner,(now-timedelta(days=days)).isoformat())).lastrowid
   e1=event(emp,1);e2=event(emp,4);e3=event(other,1);e4=event(deleted,2);event(emp,100)
   def finding(ev,cat,status,days):c.execute('INSERT INTO account_login_investigation_notes(login_event_id,reviewer_id,finding_code,review_status,created_at) VALUES(?,?,?,?,?)',(ev,admin,cat,status,(now-timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')))
   finding(e1,'manual_review','open',1);finding(e2,'unexpected_time','open',4);finding(e3,'employee_reported','resolved',1);finding(e4,'manual_review','open',2)
  def auth(code):
   r=client.post('/api/auth/login',json={'email':code.lower()+'@test.invalid','password':password});assert r.status_code==200,r.text
   return {'Authorization':'Bearer '+r.json()['token']}
  hr,manager,staff=map(auth,['LADMIN','LMGR','LTEAM'])
  base='/api/leave/reports/balances';requests='/api/leave/reports/requests/export.csv';insights='/api/security/admin/activity/insights'
  def get(path,headers=hr,**params):
   r=client.get(path,headers=headers,params=params);assert r.status_code==200,r.text;assert r.headers['cache-control']=='private, no-store';return r
  def balances(headers=hr,**params):return get(base,headers,year=year,**params).json()
  row=balances(q='LTEAM',category='QA Leave')['items'][0]
  assert (row['allowance'],row['approved_days'],row['pending_days'],row['remaining_days'],row['projected_days'])==(10,7,5,3,-2),row
  assert get(base,year=year-1,q='LTEAM',category='QA Leave').json()['items'][0]['approved_days']==3
  result=balances(category='QA Leave',limit=1);assert result['total']==4 and len(result['items'])==1,result
  assert len(balances(manager,category='QA Leave')['items'])==2
  assert balances(manager,q='LOTHER')['total']==0 and balances(q='LDEL')['total']==0
  assert balances(q='LTEAM',category='QA Archive')['items'][0]['category_active']==0
  assert balances(q='LOTHER',category='QA Archive')['total']==0
  def readcsv(r):return list(csv.DictReader(io.StringIO(r.content.decode('utf-8-sig'))))
  csvrows=readcsv(get(base+'/export.csv',manager,year=year,q='LTEAM',category='QA Leave'));assert csvrows[0]['employee_name']=="'=QA staff" and csvrows[0]['projected_days']=="-2"
  reqrows=readcsv(get(requests,manager,year=year,category='QA Leave',status='Pending'));assert len(reqrows)==1 and reqrows[0]['employee_code']=='LTEAM' and 'reason' not in reqrows[0]
  assert client.get(base,headers=staff).status_code==403 and client.get(requests,headers=staff).status_code==403
  assert client.get(base,params={'year':year}).status_code==401
  assert client.get(requests,headers=hr,params={'status':'unknown'}).status_code==422
  assert client.get(base,headers=hr,params={'limit':0}).status_code==422
  data=get(insights,q='LTEAM',days=7,limit=1).json();assert data['total']==2 and data['items'][0]['event_id']==e2,data
  assert sum(d['signins'] for d in data['daily'])==3 # two synthetic events and current login
  assert get(insights,q='LTEAM',days=7,limit=1,offset=1).json()['items'][0]['event_id']==e1
  assert get(insights,q='LTEAM',days=7,category='unexpected_time').json()['total']==1
  assert get(insights,q='LOTHER',days=7,finding_status='resolved').json()['items'][0]['event_id']==e3
  assert get(insights,status='deleted',days=7).json()['items'][0]['account_deleted_at']
  assert get(insights,q='LDEL',days=7).json()['total']==0
  assert client.get(insights,headers=manager).status_code==403 and client.get(insights,headers=staff).status_code==403
  assert client.get(insights,headers=hr,params={'finding_status':'bad'}).status_code==422
  response=client.patch(f'/api/security/admin/accounts/{emp}/login-review/{e2}',headers=hr,json={'review_status':'resolved'});assert response.status_code==200,response.text
  assert get(insights,q='LTEAM',days=7).json()['total']==1
  assert get(insights,q='LTEAM',days=7,finding_status='resolved').json()['items'][0]['event_id']==e2
  with main.db() as c:
   assert c.execute("SELECT COUNT(*) FROM audit_events WHERE action IN ('leave.balances_exported','leave.requests_exported')").fetchone()[0]==2
   assert c.execute('SELECT COUNT(*) FROM leave_requests').fetchone()[0]==8
 print('PASS: leave balance and request reports, projected overage, year isolation, archived categories, scope and CSV privacy, security daily metrics, cross-account queue, pagination and finalized review persistence')
