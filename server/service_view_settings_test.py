"""Exercise real signed-in settings routes against disposable SQLite."""
import os
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path

from fastapi.testclient import TestClient

with TemporaryDirectory(prefix='sass-service-settings-') as tmp:
    os.environ.update(DB_ENGINE='sqlite', DATABASE_PATH=str(Path(tmp)/'test.db'), SASS_HRM_TESTING='1',
                      JWT_SECRET='synthetic-isolated-hrm-view-defaults-test-secret')
    import main
    from service_view_settings import CHOICES, defaults
    from mysql_backend import rewrite_sql

    def variant(module):
        return {**defaults(module), 'order': CHOICES[module]['order'][1]}

    with TestClient(main.app) as client:
        pw = 'SyntheticSettingsQA-2026!'
        names = {'qa1':'employee', 'qa2':'employee', 'qa-manager':'manager', 'qa-admin':'admin'}
        with main.db() as c:
            hashed = main.hash_password(pw)
            for name, role in names.items():
                c.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,
                             join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,?)''',
                          (name,name,name+'@test.invalid',role,'QA','QA','QA','2026-01-01',hashed,1))

        def login(name):
            result = client.post('/api/auth/login', json={'email':name+'@test.invalid','password':pw})
            assert result.status_code == 200, result.text
            return {'Authorization':'Bearer '+result.json()['token']}

        staff, another, manager, admin = map(login, names)

        def req(method,module,headers,body=None,code=200):
            r = client.request(method,'/api/services/view-settings/'+module,headers=headers,json=body)
            assert r.status_code == code, (module,method,r.status_code,r.text)
            if code == 200:
                assert r.headers['cache-control'] == 'no-store'
            return r.json()

        def write(module, headers, desired, expected, code=200):
            return req('PUT',module,headers,{'settings':desired,'expected':expected},code)

        for module in CHOICES:
            req('GET',module,{},code=401)
            scope = admin if module in ('products','projects') else manager if module == 'approvals' else staff
            initial = defaults(module)
            assert req('GET',module,scope) == initial
            changed = variant(module)
            assert write(module,scope,changed,initial) == changed
            assert req('GET',module,scope) == changed
            assert write(module,scope,{**changed,'order':'bad'},changed,422)['detail']
            assert write(module,scope,initial,initial,409)['detail']
            assert req('GET',module,scope) == changed
            write(module,scope,initial,changed)
            assert req('GET',module,scope) == initial

        for module in ('products','projects','approvals'):
            req('GET',module,staff,code=403)
            write(module,staff,variant(module),defaults(module),403)

        write('approvals',manager,{**defaults('approvals'),'filter':'Expense'},defaults('approvals'),422)
        write('approvals',admin,{**defaults('approvals'),'filter':'Expense'},defaults('approvals'))
        assert req('GET','approvals',manager) == defaults('approvals')

        staff_upload = {**defaults('vault'),'category':'Education','filter':'Identity'}
        write('vault',staff,staff_upload,defaults('vault'))
        assert req('GET','vault',another) == defaults('vault')
        assert req('GET','vault',admin) == defaults('vault')
        assert req('GET','documents',staff) == defaults('documents')
        req('PUT','vault',staff,{'employee_id':2,'settings':staff_upload,'expected':staff_upload},422)
        req('GET','unknown',staff,code=422)
        req('PUT','assets',staff,{'settings':variant('assets')},422)

        def race(option):
            return client.put('/api/services/view-settings/assets',headers=staff,
                              json={'settings':{**defaults('assets'),'filter':option},'expected':defaults('assets')})
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(race, ('Assigned', 'Returned')))
        assert sorted(r.status_code for r in results) == [200,409], [r.text for r in results]
        assert req('GET','assets',staff) == next(r.json() for r in results if r.status_code == 200)
        assert req('GET','assets',another) == defaults('assets')
        assert 'ON DUPLICATE KEY UPDATE settings_json=VALUES(settings_json)' in rewrite_sql(
            'INSERT INTO t(employee_id,module,settings_json) VALUES(?,?,?) ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json'
        )
        with main.db() as c:
            for table in ('assets','documents','document_vault','hrm_work_catalog','hrm_work_catalog_settings','leave_requests'):
                assert c.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0] == 0, table
            assert c.execute('SELECT COUNT(*) FROM employee_service_view_settings').fetchone()[0] == 3

print('PASS six private module settings, defaults/reset, independent accounts and modules, role controls, stale writes and no HR record changes')
