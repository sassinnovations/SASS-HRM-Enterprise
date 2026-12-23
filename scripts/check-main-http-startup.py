"""Start the actual packaged FastAPI server on loopback and test every feature.

Only runs on a clean extraction; creates a disposable SQLite database, three
synthetic accounts, and a temporary Uvicorn process. No live MySQL, SMTP,
external AI, biometric hardware or production-configured .env is accessed.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from runpy import run_path
import json, os, socket, subprocess, sys, time
import httpx
ROOT=Path(__file__).resolve().parents[1]

def verify():
    if any((ROOT/p).exists() for p in ('.env','server/.env')):
        raise RuntimeError('Use a clean extraction without real environment files.')
    sys.path.insert(0,str(ROOT/'server'))
    from feature_registry import canonical_feature_contracts
    expected=run_path(str(ROOT/'scripts/check-feature-runtime-phase54.py'))['expected_status']
    version=json.loads((ROOT/'web/package.json').read_text())['version']
    roles=('admin','manager','employee')
    # Reserve a random loopback port rather than touching the existing 8000 server.
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    with TemporaryDirectory(prefix='sass-main-http-qa-') as folder:
        tmp=Path(folder)
        env={k:v for k,v in os.environ.items() if not k.startswith(('MYSQL','SMTP_','OPENAI','GEMINI','GOOGLE_API_KEY','AI_COPILOT_','VAULT_','SASS_HRM_DISPOSABLE_MYSQL_TEST'))}
        env.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',TEST_DB_ENGINE='sqlite',APP_ENV='development',
                   DATABASE_PATH=str(tmp/'isolated.sqlite'),JWT_SECRET='synthetic-loopback-test-only-0123456789abcdef',
                   AI_COPILOT_GENERATION='0',PUBLIC_APP_URL='http://localhost:5173',CORS_ORIGINS='http://localhost:5173')
        with (tmp/'api.log').open('w+',encoding='utf-8') as log:
            process=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(port)],
                                     cwd=ROOT/'server',env=env,stdout=log,stderr=subprocess.STDOUT)
            try:
                with httpx.Client(base_url=f'http://127.0.0.1:{port}',timeout=20,trust_env=False) as client:
                    for _ in range(120):
                        if process.poll() is not None: raise RuntimeError('Uvicorn exited before readiness')
                        try:
                            if client.get('/api/ready',timeout=1).status_code==200: break
                        except httpx.RequestError: pass
                        time.sleep(.25)
                    else: raise RuntimeError('Uvicorn readiness timed out')
                    assert client.get('/api/live').json()['status']=='alive'
                    health=client.get('/api/health').json()
                    assert health['status']=='ok' and health['database']=='sqlite' and health['version']==version
                    assert client.get('/openapi.json').status_code==200
                    assert client.get('/api/auth/me').status_code==401
                    # A clean install must not contain demo users or an implicit admin.
                    seed="""import sys
from unittest.mock import patch
import main,create_admin
with main.db() as c:
 assert c.execute('SELECT COUNT(*) FROM employees').fetchone()[0]==0
password='Synthetic-Loopback-Test-2026!'
with patch.object(sys,'argv',['create_admin.py','--email','admin@test.invalid','--name','QA Admin','--code','QAADMIN','--location','QA','--developer']), patch.object(create_admin.getpass,'getpass',side_effect=[password]*2):
 create_admin.main()
with main.db() as c:
 for role in ('manager','employee'):
  c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash) VALUES(?,?,?,?,?,?,?,?,?)',(role,role+' QA',role+'@test.invalid',role,'QA','QA','QA','2026-01-01',main.hash_password(password)))
"""
                    subprocess.run([sys.executable,'-c',seed],cwd=ROOT/'server',env=env,check=True,timeout=60)
                    auth={}
                    for role in roles:
                        r=client.post('/api/auth/login',json={'email':role+'@test.invalid','password':'Synthetic-Loopback-Test-2026!'})
                        assert r.status_code==200,(role,r.status_code)
                        auth[role]={'Authorization':'Bearer '+r.json()['token']}
                        assert client.get('/api/auth/me',headers=auth[role]).status_code==200
                    result=[]
                    for feature in canonical_feature_contracts():
                        key=feature['feature_key'];route=feature['representative_get_route'].replace('{kind}',key)
                        params={'globalsearch':{'q':'QA'},'candidatesearch':{'q':'QA'},'coverage':{'month':'2026-12'}}.get(key,{})
                        for role in roles:
                            r=client.get(route,params=params,headers=auth[role]);want=expected(key,role)
                            assert r.status_code==want,(key,role,r.status_code,want)
                            result.append(r.status_code)
                    assert len(result)==222 and result.count(200)==186 and result.count(403)==36
                    print('PASS: real Uvicorn HTTP startup, health/readiness, OpenAPI, empty first install, admin bootstrap, 3 role sign-ins, 74 feature contracts / 222 expected HTTP responses')
            except BaseException:
                log.flush();log.seek(0);print(log.read()[-7000:],file=sys.stderr)
                raise
            finally:
                process.terminate()
                try:process.wait(timeout=10)
                except subprocess.TimeoutExpired:process.kill();process.wait()

if __name__=='__main__':verify()
