"""Check that shared data-source payload shapes match each signed-in role."""
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

root=Path(__file__).resolve().parents[1]
app=(root/'web/src/App.tsx').read_text()
load=(root/'web/src/workspaceLoad.ts').read_text()
entities=dict(re.findall(r"(\w+):'(/[^']+)'",app.split('const entities:',1)[1].split('async function req',1)[0]))

def option_set(name):
    line=next(line for line in load.splitlines() if line.startswith('const '+name+'='))
    return set(re.findall(r"'([^']+)'",line))

admin=option_set('adminOnly')
management=option_set('managementOnly')
objects=option_set('objectSources')
assert admin|management|objects <= entities.keys()

with TemporaryDirectory(prefix='sass-shared-source-contract-qa-') as tmp:
    os.environ.update(DB_ENGINE='sqlite',DATABASE_PATH=str(Path(tmp)/'shared.db'),SASS_HRM_TESTING='1',
                      JWT_SECRET='disposable-source-contract-synthetic-test-only')
    import main
    with TestClient(main.app) as client:
        password='DisposableSourceQA-2026!'
        with main.db() as conn:
            secret=main.hash_password(password)
            for role in ('admin','manager','employee'):
                conn.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash)
                    VALUES(?,?,?,?,?,?,?,?,?)''',(role,role,role+'@test.invalid',role,'QA','QA','QA','2026-01-01',secret))
        count=0
        for role in ('admin','manager','employee'):
            auth=client.post('/api/auth/login',json={'email':role+'@test.invalid','password':password})
            assert auth.status_code==200,auth.text
            headers={'Authorization':'Bearer '+auth.json()['token']}
            for key,path in entities.items():
                if key in admin and role!='admin' or key in management and role=='employee':
                    continue
                r=client.get('/api'+path,headers=headers)
                assert r.status_code==200, (role,key,r.status_code,r.text[:700])
                val=r.json()
                if key in objects:
                    assert isinstance(val,dict),(role,key,val)
                    if key=='notifications':
                        assert isinstance(val['items'],list) and isinstance(val['unread_count'],int)
                else:
                    assert isinstance(val,list) and all(isinstance(row,dict) for row in val),(role,key,val)
                count+=1
        print(f'PASS {count} shared frontend data-source responses for admin, manager and employee accounts')
