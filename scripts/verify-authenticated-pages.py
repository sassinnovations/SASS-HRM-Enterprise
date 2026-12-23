"""Read-only authenticated route smoke. Use a local staging account; no business writes."""
import csv,getpass,json,os,re,sys
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]

def routes():
    with (ROOT/'docs/FEATURE_SCREEN_DATABASE_CONTRACTS.csv').open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def main():
    if not sys.stdin.isatty():
        print('BLOCKED: Run interactively to enter staging credentials.');return 2
    try: from playwright.sync_api import sync_playwright
    except ImportError:
        print('BLOCKED: Install playwright and Chromium.');return 2
    base=os.getenv('SASS_HRM_TEST_URL','http://127.0.0.1:5173').rstrip('/')
    url=urlsplit(base)
    if url.hostname not in ('localhost','127.0.0.1') or url.scheme not in ('http','https') or url.username or url.password or url.path or url.query or url.fragment:
        print('BLOCKED: Only a local HTTP(S) origin is allowed.');return 2
    email=input('Authorized staging account email: ').strip();password=getpass.getpass('Password (not logged): ')
    if not email or not password:return 2
    results=[]
    with sync_playwright() as pw:
        try: browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True)
        except Exception:
            print('BLOCKED: Chromium could not launch.');return 2
        ctx=browser.new_context(viewport={'width':1440,'height':900});page=ctx.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append('JavaScript exception'))
        page.on('response',lambda r:errors.append('HTTP '+str(r.status)+' '+re.sub(r'\d+','{id}',urlsplit(r.url).path)) if r.status>=500 and '/api/' in r.url else None)
        try:
            page.goto(base+'/sign-in',wait_until='domcontentloaded',timeout=25000)
            page.locator('#sass-login-email').fill(email,timeout=15000)
            page.locator('#sass-login-password').fill(password)
            page.get_by_role('button',name='Sign in to SASS HRM').click()
            page.wait_for_function("Boolean(sessionStorage.getItem('sass_token'))",timeout=20000)
            page.locator('#hrm-main-content').wait_for(state='visible',timeout=20000)
            print('PASS: interactive sign-in')
            del password
            for row in routes():
                key=row['feature_key'];path=row['feature_url'];expected={'helpdesk':'requestdesk','assistant':'dashboard'}.get(key,key)
                errors.clear();status='FAIL';reason=''
                try:
                    response=page.goto(base+path,wait_until='domcontentloaded',timeout=25000)
                    if not response or not response.ok:raise RuntimeError('HTTP navigation failed')
                    page.locator('#hrm-main-content').wait_for(state='visible',timeout=20000)
                    # Wait for route resolution, not the initial dashboard render.
                    page.wait_for_function("expected => [...document.querySelectorAll('[data-hrm-page]')].some(e=>[expected,'__unavailable__'].includes(e.dataset.hrmPage))",arg=expected,timeout=20000)
                    if page.locator('[data-hrm-page="__unavailable__"]').count():
                        if page.get_by_text('You cannot open this page',exact=True).count(): status='RESTRICTED';reason='Account lacks permission; not certified'
                        else:reason='Route unavailable'
                    else:
                        if key=='assistant':page.get_by_role('button',name='Close AI bot',exact=True).wait_for(state='visible',timeout=10000)
                        page.wait_for_timeout(800)
                        if page.locator('.enterprise-module-bar,.enterprise-section-bar').count():reason='Removed navigator returned'
                        elif page.locator('.sass-connectivity-warning,.data-error-banner').count():reason='Workspace data warning visible'
                        elif errors:reason='Browser/API error during route check'
                        elif not page.locator(f'[data-hrm-page="{expected}"]').is_visible():reason='Expected page not visible'
                        else:status='PASS';reason='Authenticated route rendered; no CRUD exercised'
                except Exception as exc:reason=type(exc).__name__
                results.append({'feature':key,'path':path,'status':status,'reason':reason})
                print(f'{status}: {key} — {reason}',flush=True)
        except Exception as exc:
            print('FAIL: sign-in or browser setup ('+type(exc).__name__+')');return 1
        finally:ctx.close();browser.close()
    dest=ROOT/'verification_phase47';dest.mkdir(exist_ok=True)
    (dest/'authenticated_routes.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    counts={s:sum(r['status']==s for r in results) for s in ('PASS','FAIL','RESTRICTED')}
    print(counts,'— navigation smoke only; no CRUD certification.')
    return 1 if counts['FAIL'] else 2 if counts['RESTRICTED'] else 0
if __name__=='__main__':sys.exit(main())
