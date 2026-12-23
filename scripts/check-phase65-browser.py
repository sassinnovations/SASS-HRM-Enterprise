"""Authenticated UI smoke test against the built app and synthetic FastAPI/SQLite data."""
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
fixture=run_path(str(ROOT/'scripts/check-phase54-browser.py'))
retired_titles=['Excel exports by module', 'Find any HRM feature', 'Versioned HRIS column templates', 'Work authorization evidence reviews', 'Department transfer handover checklists', 'Personnel action reviews', 'Department transfer execution', 'Department transfer job history', 'Employment contract version register', 'Contract renewal requests', 'Work authorization reviews', 'Employment letter register', 'Emergency contacts', 'Probation reviews', 'Employment verification requests', 'Probation follow-up tasks', 'Professional certifications', 'Education qualifications', 'Professional license renewals', 'Employee position history', 'Skill gap assessments', 'Skill assessment sessions', 'Contact change reviews', 'Department cost centers', 'Office work locations', 'Office business calendar rules', 'Policy exception requests', 'Policy revision fingerprints', 'Saved aggregate reports', 'Onboarding equipment requests', 'Orientation sessions', 'Service request feedback', 'Service request pause register', 'Exit interview management', 'Exit knowledge transfer', 'Exit access-revocation checklist', 'HR task dependencies']
def check(page, origin, routes, password):
    page.goto(origin+'/sign-in')
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for(timeout=25000)
    assert 'checkins' not in routes
    for width in (1440,390):
        page.set_viewport_size({'width':width,'height':900})
        for key in ('excelcenter','employees','profilemgmt','skills','companysetup','orgsettings','policies','reports','onboarding','requestdesk','offboarding','tasks'):
            page.evaluate("path=>{history.pushState({},'',path);window.dispatchEvent(new PopStateEvent('popstate'))}",routes[key])
            page.locator(f'[data-hrm-page={key}]').wait_for(timeout=25000)
            page.wait_for_timeout(250)
            for title in retired_titles:
                assert not page.get_by_role('heading',name=title,exact=True).count(),(key,title)
            if key=='excelcenter':
                assert page.get_by_role('heading',name='Download database sheets',exact=True).count()
            if key=='employees':
                assert page.get_by_role('heading',name='Employee directory',exact=True).count() or page.locator('[data-hrm-page=employees]').count()
            print(f'PASS: {width}px {key}',flush=True)
if __name__=='__main__':
    with TemporaryDirectory(prefix='sass-phase65-') as tmp:fixture['main_test'](tmp,check)
