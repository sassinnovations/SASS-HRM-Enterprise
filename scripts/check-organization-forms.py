"""Integration check on temporary SQLite data. Build web/dist before running.
Only the MySQL readiness flag is simulated for the editable identity scenarios.
"""
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from playwright.sync_api import expect

fixture = run_path(str(Path(__file__).with_name('check-phase54-browser.py')))


def check(page, origin, routes, password):
    import main
    page.set_default_timeout(15000)
    page.emulate_media(reduced_motion='reduce')
    page.goto(origin+'/sign-in')
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for(timeout=30000)
    url = origin + routes['orgsettings']
    page.goto(url)
    company = page.locator('#org-company')
    prefs = page.locator('#org-preferences')
    score = page.locator('.org-settings-page .org-overview strong').first
    name = company.get_by_label('Organization display name', exact=True)
    expect(company).to_contain_text('read-only until the API connects to MySQL',timeout=15000)
    expect(name).to_be_disabled()
    expect(prefs.locator('[type=submit]')).to_be_enabled()
    print('PASS identity protected on SQLite, preferences available',flush=True)

    client = TestClient(main.app)
    def readiness(route):
        reply = client.get('/api/admin/setup/overview',
                           headers={'authorization':route.request.headers['authorization']})
        assert reply.status_code == 200
        data = reply.json()
        data['database_engine'] = 'mysql'
        for item in data['checks']:
            if item['key']=='mysql':
                item['ready']=True
        data['completed']=sum(item['ready'] for item in data['checks'])
        route.fulfill(json=data)
    page.route('**/api/admin/setup/overview',readiness)
    page.reload()
    expect(name).to_be_enabled(timeout=20000)
    start = int(score.inner_text().split('/')[0])
    page.locator('.org-pending summary').click()
    page.get_by_role('button',name='Open Workspace preferences',exact=True).click()
    expect(prefs).to_be_focused()
    def completed(n):
        expect(score).to_have_text(f'{start+n}/9',timeout=12000)
    def save(form):
        form.locator('button[type=submit]').click()
        expect(form.locator('.org-alert.success')).to_be_visible(timeout=15000)
    save(prefs)
    completed(1)
    expect(page.locator('.org-pending')).not_to_contain_text('Workspace preferences')
    with main.db() as db:
        row=db.execute('SELECT * FROM organization_preferences WHERE id=1').fetchone()
        assert row['hours_per_day']==8 and row['currency']=='INR'
    save(prefs)
    expect(prefs).to_contain_text('All changes are already saved.')
    hours=prefs.get_by_label('Standard hours per day')
    hours.fill('25')
    expect(prefs.locator('[type=submit]')).to_be_disabled()
    prefs.get_by_role('button',name='Discard changes').click()
    expect(hours).to_have_value('8')
    hours.fill('7')
    prefs.get_by_label('Week starts on').select_option('Sunday')
    save(prefs)
    print('PASS first save with defaults, validation, discard and preference update',flush=True)
    name.fill('Example enterprise')
    company.get_by_label('Registered legal name').fill('Example enterprise Ltd')
    company.get_by_label('HR contact email').fill('hr@test.invalid')
    company.get_by_label('Website').fill('http://example.org')
    expect(company.locator('[type=submit]')).to_be_disabled()
    company.get_by_label('Website').fill('https://example.org')
    company.get_by_role('button',name='Search time zones').click()
    search=company.get_by_role('searchbox')
    search.fill('NotARealTimezone')
    expect(company).to_contain_text('No time zones match')
    search.fill('Asia Tokyo')
    search.press('Enter')
    zone=company.locator('.timezone-picker select')
    expect(zone).to_have_value('Asia/Tokyo')
    save(company)
    completed(2)
    expect(page.locator('.org-pending')).not_to_contain_text('Company profile')
    save(company)
    expect(company).to_contain_text('All changes are already saved.')
    with main.db() as db:
        assert db.execute("SELECT COUNT(*) FROM audit_events WHERE action='organization.preferences.updated'").fetchone()[0]==2
        assert db.execute("SELECT COUNT(*) FROM audit_events WHERE action='organization.profile.updated'").fetchone()[0]==1
    page.reload()
    expect(name).to_have_value('Example enterprise',timeout=15000)
    expect(zone).to_have_value('Asia/Tokyo')
    expect(hours).to_have_value('7')
    expect(prefs.get_by_label('Week starts on')).to_have_value('Sunday')
    expect(company.locator('[type=submit]')).to_be_enabled()
    print('PASS company identity, search, persistence, accurate score, no duplicate writes',flush=True)
    grid=page.locator('.org-settings-grid')
    for width in (1920,1440,1280,1051,1050,768,390,320):
        page.set_viewport_size({'width':width,'height':1050})
        page.evaluate('document.fonts.ready')
        layout=grid.evaluate("""grid=>{
          const r=el=>el.getBoundingClientRect();
          const cards=[...grid.children].map(r);
          const headings=[...grid.querySelectorAll('.section-heading')].map(r);
          const buttons=[...grid.querySelectorAll('button[type=submit]')].map(r);
          const fields=[...grid.querySelectorAll('input,select,button')];
          return {headers:Math.abs(headings[0].bottom-headings[1].bottom),height:Math.abs(cards[0].height-cards[1].height),
           buttons:Math.abs(buttons[0].bottom-buttons[1].bottom),
           overflow:fields.some(el=>r(el).left < r(grid).left-1 || r(el).right > r(grid).right+1)||
                    grid.scrollWidth>grid.clientWidth+1,
           aligned:Math.abs(r(grid.querySelector('.timezone-picker select')).top-
                    r(grid.querySelector('[placeholder="Country"]')).top)<2,
           columns:getComputedStyle(grid.querySelector('.org-setting-inputs')).gridTemplateColumns.split(' ').length};
        }""")
        assert not layout['overflow'],(width,layout)
        if width>1050:
            assert layout['headers']<2 and layout['height']<2 and layout['buttons']<2,(width,layout)
        if layout['columns']==2:
            assert layout['aligned'],(width,layout)
        if width==320:
            prefs.locator('[type=submit]').scroll_into_view_if_needed()
            expect(prefs.locator('[type=submit]')).to_be_in_viewport()
            prefs.locator('[type=submit]').click()
            expect(prefs).to_contain_text('All changes are already saved.')
        print(f'PASS layout {width}px',flush=True)
    page.set_viewport_size({'width':1440,'height':1000})
    page.locator('#org-offices').get_by_role('button',name='Add office').click()
    dialog=page.locator('.org-office-modal')
    for label,value in [('Office code','HYD'),('Office name','Example Office'),('City','Hyderabad')]:
        dialog.get_by_label(label,exact=True).fill(value)
    dialog.get_by_role('button',name='Save office').click()
    completed(3)
    print('PASS active office changes the score without reloading',flush=True)


if __name__=='__main__':
    with TemporaryDirectory(prefix='hrm-organization-') as tmp:
        fixture['main_test'](tmp,check)
