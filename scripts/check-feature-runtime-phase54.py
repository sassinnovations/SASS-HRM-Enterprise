"""Probe every registered feature GET with three synthetic roles and isolated SQLite.

This test never initializes a production database or runs external integrations.
It captures representative GET results, not proof of complete feature workflows.
"""
import argparse
import csv
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
assert not any(p.exists() for p in (ROOT / '.env', ROOT / 'server/.env')), 'Use a clean test copy.'
sys.path.insert(0, str(ROOT / 'server'))

# These representative routes are deliberately narrower than signed-in access.
HR_ONLY = frozenset((
    'dataquality','excelcenter','profilemgmt','accounts','companysetup','orgsettings',
    'settingscenter','talentsettings','audit','readiness','developer','payrollengine',
    'products','projects','securityaudit',
))
MANAGEMENT_ONLY = frozenset(('reports','recruitment','candidatesearch','interviews','tasktemplates','approvals'))
def expected_status(feature, role):
    if role!='admin' and feature in HR_ONLY or role=='employee' and feature in MANAGEMENT_ONLY:
        return 403
    return 200


def verify(tmp):
    os.environ.update(DB_ENGINE='sqlite', DATABASE_PATH=str(Path(tmp)/'test.sqlite'),
                      SASS_HRM_TESTING='1', JWT_SECRET='test-only-phase54-aaaaaaaaaaaaaaaaaaaaaaaaaaaa',
                      AI_COPILOT_GENERATION='0')
    import main
    import create_admin
    from unittest.mock import patch
    from feature_registry import canonical_feature_contracts
    roles=('admin','manager','employee')
    with TestClient(main.app) as client:
        password='Temporary-Phase54-QA-2026!'
        with patch.object(sys,'argv',['create_admin.py','--email','admin@test.invalid','--developer',
                                       '--name','QA Admin','--code','QADMIN','--location','QA']),              patch.object(create_admin.getpass,'getpass',side_effect=[password]*2):
            create_admin.main()
        with main.db() as connection:
            hashed=main.hash_password(password)
            for role in ('manager','employee'):
                connection.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash)
                    VALUES(?,?,?,?,?,?,?,?,?)''',
                    (role,role+' QA',role+'@test.invalid',role,'QA','QA','QA','2026-01-01',hashed))
        auth={}
        for role in roles:
            login=client.post('/api/auth/login',json={'email':role+'@test.invalid','password':password})
            assert login.status_code==200,(role,login.status_code)
            auth[role]={'Authorization':'Bearer '+login.json()['token']}
        rows=[]
        for feature in canonical_feature_contracts():
            key=feature['feature_key']
            route=feature['representative_get_route']
            if '{kind}' in route:
                assert key in ('products','projects'),key
                route=route.replace('{kind}',key)
            query={'globalsearch':{'q':'QA'},'candidatesearch':{'q':'QA'},'coverage':{'month':'2026-12'}}.get(key,{})
            statuses={}
            for role in roles:
                response=client.get(route,headers=auth[role],params=query)
                statuses[role+'_get_status']=response.status_code
            rows.append({'feature':key,'url':feature['feature_url'],'representative_get':route,
                         'query':urlencode(query),'settings_page':feature['settings_page'],**statuses,
                         'evidence':'Synthetic SQLite representative GET only'})
        return rows

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv',type=Path,help='Write the role-by-feature result matrix.')
    args=parser.parse_args()
    with TemporaryDirectory(prefix='sass-phase54-features-') as tmp:
        results=verify(tmp)
    if args.csv:
        with args.csv.open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(results[0]))
            writer.writeheader(); writer.writerows(results)
    from collections import Counter
    totals=Counter(row[role+'_get_status'] for row in results for role in ('admin','manager','employee'))
    print(f'{len(results)} canonical features; {sum(totals.values())} representative GET calls; status totals: {dict(totals)}')
    nonstandard=[row for row in results if any(
        row[role+'_get_status']!=expected_status(row['feature'],role) for role in ('admin','manager','employee')
    )]
    for row in nonstandard:
        print('REVIEW:',row['feature'],row['representative_get'],row['admin_get_status'],row['manager_get_status'],row['employee_get_status'])
    sys.exit(bool(nonstandard))
