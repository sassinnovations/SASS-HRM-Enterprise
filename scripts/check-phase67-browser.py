"""Exercise every remaining route at desktop and mobile widths using isolated synthetic records."""
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
fixture=run_path(str(ROOT/'scripts/check-phase54-browser.py'))

def check(page, origin, routes, password):
    page.goto(origin+'/sign-in')
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for(timeout=30000)
    page.emulate_media(reduced_motion='reduce')
    assert len(routes)==75
    for width in (1440,390):
        page.set_viewport_size({'width':width,'height':900})
        for key,path in routes.items():
            expected={'assistant':'dashboard','helpdesk':'requestdesk'}.get(key,key)
            page.evaluate("path=>{history.pushState({},'',path);window.dispatchEvent(new PopStateEvent('popstate'))}",path)
            scope=page.locator(f'[data-hrm-page="{expected}"]')
            scope.wait_for(timeout=30000)
            page.wait_for_timeout(180)
            assert not page.locator('.sass-boot-failure,.sass-connectivity-warning').count(),key
            assert scope.inner_text().strip(),key
            if key=='assistant':
                page.get_by_role('button',name='Close AI bot',exact=True).click()
            print(f'PASS: {width}px {key}',flush=True)

if __name__=='__main__':
    with TemporaryDirectory(prefix='sass-phase67-') as tmp:
        fixture['main_test'](tmp,check)
