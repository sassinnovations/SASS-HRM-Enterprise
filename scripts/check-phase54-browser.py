"""Exercise the built UI and real FastAPI routes with synthetic SQLite data only."""
import json
import mimetypes
import os
import re
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'web' / 'dist'
assert (DIST / 'index.html').is_file(), 'Build the frontend first.'
assert not any(p.exists() for p in (ROOT / '.env', ROOT / 'server/.env')), 'Use a clean test copy.'
sys.path.insert(0, str(ROOT / 'server'))
ORIGIN = 'http://sass-hrm-test.invalid'
pages = dict(re.findall(r"^\s*(\w+): '(/[^']+)'", (ROOT/'web/src/pageRoutes.ts').read_text(), re.M))
def main_test(tmp, inspect_ui=None):
    os.environ.update(DB_ENGINE='sqlite', DATABASE_PATH=str(Path(tmp)/'test.sqlite'), SASS_HRM_TESTING='1',
                      JWT_SECRET='test-only-phase54-aaaaaaaaaaaaaaaaaaaaaaaaaaaa', AI_COPILOT_GENERATION='0')
    import main
    with TestClient(main.app) as client:
        passwd='Demo-Phase-54-Only!987'
        with main.db() as db:
            hashed=main.hash_password(passwd)
            for role in ('employee','manager','admin'):
                db.execute('''INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash)
                    VALUES(?,?,?,?,?,?,?,?,?)''',
                    (role,role+' QA',role+'@test.invalid',role,'QA','QA','QA','2026-01-01',hashed))
            if inspect_ui:
                # Developer console is in the UI registry. Enable it only on this synthetic admin.
                db.execute("INSERT INTO developer_grants(employee_id,enabled,granted_at) SELECT id,1,'2026-01-01' FROM employees WHERE role='admin'")
        def token(role):
            response=client.post('/api/auth/login',json={'email':role+'@test.invalid','password':passwd})
            assert response.status_code==200,response.text
            return response.json()['token']
        employee=token('employee')
        admin=token('admin')
        manager=token('manager')
        api_failures=[]
        errors=[]
        auth_mode={'value':'down'}
        def serve(route):
            request=route.request
            u=urlsplit(request.url)
            if f'{u.scheme}://{u.netloc}'!=ORIGIN:
                route.abort()
                return
            if u.path.startswith('/api/'):
                if u.path=='/api/auth/me' and auth_mode['value']!='normal':
                    if auth_mode['value']=='invalid-payload':
                        route.fulfill(status=200, json={'invalid':True})
                    elif auth_mode['value']=='expired':
                        route.fulfill(status=401, json={'detail':'Session expired'})
                    else:
                        route.fulfill(status=503, content_type='text/plain', body='QA simulated outage')
                    return
                headers={k:v for k,v in request.headers.items() if k in ('authorization','content-type')}
                response=client.request(request.method,u.path+('?' + u.query if u.query else ''),
                                        headers=headers,content=request.post_data_buffer)
                if response.status_code>=500:
                    api_failures.append((request.method,u.path,response.status_code))
                route.fulfill(status=response.status_code,body=response.content,
                              headers={k:v for k,v in response.headers.items() if k in ('content-type','cache-control')})
                return
            path=(DIST/u.path.lstrip('/')).resolve()
            if u.path.startswith('/assets/') and path.is_relative_to(DIST) and path.is_file():
                route.fulfill(path=str(path),content_type=mimetypes.guess_type(path)[0])
            elif request.is_navigation_request():
                route.fulfill(path=str(DIST/'index.html'),content_type='text/html')
            else:
                route.fulfill(status=404,body='')
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or shutil.which('chromium') or None,
                                       args=['--no-sandbox'])
            def new_page(auth):
                context=browser.new_context(viewport={'width':1440,'height':900})
                context.route('**/*',serve)
                page=context.new_page()
                page.on('pageerror',lambda error:errors.append(str(error)))
                # Set once per context, not after each page reload, so token clears can be checked.
                context.add_init_script(f'''if(location.origin==={json.dumps(ORIGIN)}&&!sessionStorage.qaSessionSet){{
                  sessionStorage.qaSessionSet='1';sessionStorage.setItem('sass_token',{json.dumps(auth)});}}''')
                return page
            if inspect_ui:
                auth_mode['value']='normal'
                try:
                    inspect_ui(new_page(''),ORIGIN,pages,passwd)
                    assert not errors, errors
                    assert not api_failures, api_failures
                finally:
                    browser.close()
                return
            page=new_page(employee)
            page.goto(ORIGIN+pages['settings'])
            page.get_by_role('heading',name='Could not reconnect to your workspace').wait_for()
            assert page.evaluate("Boolean(sessionStorage.getItem('sass_token'))")
            auth_mode['value']='invalid-payload'
            page.get_by_role('button',name='Retry connection').click()
            page.get_by_role('heading',name='Could not reconnect to your workspace').wait_for()
            assert page.evaluate("Boolean(sessionStorage.getItem('sass_token'))")
            auth_mode['value']='normal'
            page.get_by_role('button',name='Retry connection').click()
            page.locator('[data-hrm-page=settings]').wait_for(timeout=25000)
            assert urlsplit(page.url).path==pages['settings']
            assert not page.get_by_role('region',name='Personal page display settings').count()
            print('PASS: transient API outage, malformed identity response, deep-link retry',flush=True)
            for key in ('coverage','selfservice','inbox','calendar','mysecurity','assets','documents'):
                page.goto(ORIGIN+pages[key])
                page.locator(f'[data-hrm-page={key}]').wait_for(timeout=25000)
            page.goto(ORIGIN+pages['accounts'])
            page.get_by_role('heading',name='You cannot open this page').wait_for()
            auth_mode['value']='expired'
            page.reload()
            page.get_by_role('button',name='Sign in to SASS HRM',exact=True).wait_for(timeout=25000)
            assert not page.evaluate("Boolean(sessionStorage.getItem('sass_token'))")
            page.context.close()
            auth_mode['value']='normal'
            page=new_page(manager)
            for key in ('coverage','approvals','leave'):
                page.goto(ORIGIN+pages[key])
                page.locator(f'[data-hrm-page={key}]').wait_for(timeout=25000)
            page.context.close()
            page=new_page(admin)
            for key in ('employees','accounts','orgsettings','settingscenter','workflowsettings','leave','payrollengine','recruitment','readiness','projects','products'):
                page.goto(ORIGIN+pages[key])
                page.locator(f'[data-hrm-page={key}]').wait_for(timeout=25000)
            page.context.close()
            assert not errors, errors
            assert not api_failures, api_failures
            print('PASS: 21 role-scoped page mounts, restricted route, and confirmed 401 sign-out',flush=True)
            browser.close()

if __name__=='__main__':
    with TemporaryDirectory(prefix='sass-phase54-') as tmp:
        main_test(tmp)
