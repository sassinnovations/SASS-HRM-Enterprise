"""Authenticated UI smoke test against the built app and synthetic FastAPI/SQLite data."""
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
fixture=run_path(str(ROOT/'scripts/check-phase54-browser.py'))
retired_titles=[
    'Personal page display settings','Project milestones','Project team allocations',
    'Project milestone dependencies','Product versions','Product release checklist',
    'Confidential resolution milestones','Course learning units','Learning unit progress',
    'Training compliance reviews','Training certificate renewal reviews','Course prerequisites',
    '1:1 conversation history','1:1 check-in agenda items','Manual appraisal criterion notes',
    'Review cycle rating labels','Goal dependencies','Published payroll reconciliation',
    'Published payroll payment exceptions','Published payroll deduction reviews',
    'Tax residency declaration reviews','Payroll tax document reviews',
    'Provident Fund eligibility reviews','ESI eligibility reviews','Project billing codes',
]
def check(page, origin, routes, password):
    page.goto(origin+'/sign-in')
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for(timeout=25000)
    assert 'checkins' not in routes
    for width in (1440,390):
        page.set_viewport_size({'width':width,'height':900})
        for key in ('coverage','settings','projects','products','voice','training','appraisals','performancecycles','performance','payrollengine','timesheets'):
            page.evaluate("path=>{history.pushState({},'',path);window.dispatchEvent(new PopStateEvent('popstate'))}",routes[key])
            page.locator(f'[data-hrm-page={key}]').wait_for(timeout=25000)
            page.wait_for_timeout(250)
            for title in retired_titles:
                assert not page.get_by_role('heading',name=title,exact=True).count(),(key,title)
            if key=='coverage':
                for label in ('Jump to month','Current month'):
                    assert not page.get_by_text(label,exact=True).count(),label
                assert page.get_by_role('button',name='Previous month').count()
                assert page.get_by_role('button',name='Next month').count()
            print(f'PASS: {width}px {key}',flush=True)
if __name__=='__main__':
    with TemporaryDirectory(prefix='sass-phase62-') as tmp:fixture['main_test'](tmp,check)
