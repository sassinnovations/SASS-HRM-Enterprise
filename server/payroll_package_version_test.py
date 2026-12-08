"""Isolated regression for salary package and adjustment version protection."""
import os
import tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite', JWT_SECRET='isolated-package-version-test-secret-longer-than-forty-characters')
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory(prefix='sass-package-version-') as path:
    os.environ['DATABASE_PATH']=str(Path(path)/'payroll.db')
    import main
    with TestClient(main.app) as client:
        with main.db() as c:
            for code,role in [('PA','admin'),('PB','admin'),('PE','employee')]:
                c.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)''',(code,code,code.lower()+'@sass.invalid',role,'Test','Finance','Test','2026-01-01',main.hash_password('PackageVersionTest!123')))
            eid=c.execute("SELECT id FROM employees WHERE code='PE'").fetchone()[0]
        def auth(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@sass.invalid','password':'PackageVersionTest!123'}); assert r.status_code==200,r.text
            return {'Authorization':'Bearer '+r.json()['token']}
        a,b,e=map(auth,['PA','PB','PE'])
        url=f'/api/payroll-v2/salary-packages/{eid}'
        p={'employee_id':eid,'basic':30000,'hra':5000,'allowance':2000,'expected_updated_at':''}
        r=client.put(url,headers=a,json=p); assert r.status_code==200,r.text; v=r.json()['updated_at']
        assert client.put(url,headers=b,json=p).status_code==409
        assert client.put(url,headers=e,json={**p,'expected_updated_at':v}).status_code==403
        barrier=Barrier(2)
        def update(pair):
            h,amt=pair; barrier.wait(); return client.put(url,headers=h,json={**p,'basic':amt,'expected_updated_at':v})
        with ThreadPoolExecutor(2) as pool: results=list(pool.map(update,[(a,31000),(b,32000)]))
        assert sorted(r.status_code for r in results)==[200,409],[(r.status_code,r.text) for r in results]
        latest=next(r.json()['updated_at'] for r in results if r.status_code==200)
        deletion={'confirm':'DELETE','reason':'Correcting test salary configuration','expected_updated_at':v}
        assert client.request('DELETE',url,headers=a,json=deletion).status_code==409
        adjurl=f'/api/payroll-v2/adjustments/{eid}/2026-11'
        adj={'employee_id':eid,'month':'2026-11','bonus':10,'expected_updated_at':''}
        r=client.put(adjurl,headers=a,json=adj); assert r.status_code==200,r.text; av=r.json()['updated_at']
        r=client.put(adjurl,headers=b,json={**adj,'bonus':20,'expected_updated_at':av}); assert r.status_code==200,r.text; av2=r.json()['updated_at']
        assert client.request('DELETE',adjurl,headers=a,json={**deletion,'expected_updated_at':av}).status_code==409
        assert client.request('DELETE',url,headers=a,json={**deletion,'expected_updated_at':latest}).status_code==409
        assert client.request('DELETE',adjurl,headers=a,json={**deletion,'expected_updated_at':av2}).status_code==200
        assert client.request('DELETE',url,headers=a,json={**deletion,'expected_updated_at':latest}).status_code==200
        assert client.put(url,headers=a,json={**p,'expected_updated_at':latest}).status_code==409
        assert client.put(url,headers=a,json=p).status_code==200
        print('PASS concurrent salary updates, stale create/update/delete, adjustment deletion version, role restrictions and recreation protection')
