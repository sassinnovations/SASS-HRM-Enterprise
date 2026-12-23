"""Authenticated UI smoke test against the built app and synthetic FastAPI/SQLite data."""
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
fixture=run_path(str(ROOT/'scripts/check-phase54-browser.py'))
retired_titles=['Missing punch case register', 'Manual punch approval register', 'Roster change review', 'Employee availability windows', 'Historical payslip dispute register', 'Benefit eligibility rules', 'Benefit enrollment history', 'Internal mobility applications']
def check(page, origin, routes, password):
    page.goto(origin+'/sign-in')
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for(timeout=25000)
    assert 'checkins' not in routes
    for width in (1440,390):
        page.set_viewport_size({'width':width,'height':900})
        for key in ('corrections','shifts','payroll','benefits','career','timesheets','attendance','payrollengine','recruitment'):
            page.evaluate("path=>{history.pushState({},'',path);window.dispatchEvent(new PopStateEvent('popstate'))}",routes[key])
            page.locator(f'[data-hrm-page={key}]').wait_for(timeout=25000)
            page.wait_for_timeout(250)
            for title in retired_titles:
                assert not page.get_by_role('heading',name=title,exact=True).count(),(key,title)
            if key=='timesheets':
                assert page.get_by_role('heading',name='Timesheet revision history',exact=True).count()
            print(f'PASS: {width}px {key}',flush=True)
if __name__=='__main__':
    with TemporaryDirectory(prefix='sass-phase66-') as tmp:fixture['main_test'](tmp,check)
