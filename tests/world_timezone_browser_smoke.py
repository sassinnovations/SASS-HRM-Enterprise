"""Verify worldwide selections on an isolated synthetic SASS HRM stack."""
import json
import os
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

if (os.environ.get('SASS_HRM_TESTING'), os.environ.get('DB_ENGINE')) != ('1', 'sqlite'):
    raise RuntimeError('Use only a disposable SQLite test stack')
base = 'http://127.0.0.1:5173'
root = Path(__file__).resolve().parents[1]
catalog = json.loads((root/'web/src/iana-timezones.json').read_text())['zones']
assert set(('UTC', 'Asia/Kolkata', 'US/Eastern', 'Pacific/Chatham',
            'Antarctica/Troll', 'America/Argentina/Buenos_Aires')).issubset(catalog)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':1280,'height':920})
    errors=[]
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(base + '/sign-in')
    page.locator('#sass-login-email').fill(os.environ['SASS_TIMEZONE_TEST_EMAIL'])
    page.locator('#sass-login-password').fill(os.environ['SASS_TIMEZONE_TEST_PASSWORD'])
    page.get_by_role('button', name='Sign in to SASS HRM').click()
    page.wait_for_function("Boolean(sessionStorage.getItem('sass_token'))")
    def picker(label, panel=page):
        select = panel.get_by_label(label, exact=True)
        expect(select).to_be_visible()
        assert set(select.locator('optgroup option').evaluate_all('(xs)=>xs.map(el=>el.value)')) == set(catalog)
        return select, panel.get_by_label('Search '+label.lower(), exact=True)

    page.goto(base+'/people/organization-settings')
    select, search = picker('Organization timezone (IANA)')
    expect(select).to_have_value('Asia/Kolkata')
    search.fill('no real city here')
    expect(page.get_by_text('No time zones match your search.')).to_be_visible()
    expect(select).to_have_value('Asia/Kolkata')
    search.fill('chatham')
    expect(select.locator('optgroup option')).to_have_count(1)
    select.select_option('Pacific/Chatham')
    for label,value in [('Organization display name','Timezone QA'),('Registered legal name','Timezone QA Legal'),('HR contact email','qa@example.invalid')]:
        page.get_by_label(label, exact=True).fill(value)
    page.get_by_role('button',name='Save company details').click()
    expect(page.get_by_text('Company profile saved.')).to_be_visible()
    page.reload()
    expect(page.get_by_label('Organization timezone (IANA)',exact=True)).to_have_value('Pacific/Chatham')
    page.get_by_role('button',name='Add office',exact=True).click()
    dialog=page.get_by_role('dialog',name='Add office location')
    select, search = picker('Timezone (IANA)', dialog)
    search.fill('buenos aires')
    select.select_option('America/Argentina/Buenos_Aires')
    for label,value in [('Office code','TZ-OFF'),('Office name','Timezone Test Office'),('City','Buenos Aires'),('Country','Argentina')]:
        dialog.get_by_label(label,exact=True).fill(value)
    dialog.get_by_role('button',name='Save office').click()
    expect(page.get_by_text('America/Argentina/Buenos_Aires',exact=False)).to_be_visible()

    page.goto(base+'/people/company-setup-import')
    select,_=picker('Timezone (IANA)')
    expect(select).to_have_value('Pacific/Chatham')
    # The application intentionally gates Company Setup writes on a verified MySQL connection.
    expect(page.get_by_role('button',name='Save company profile')).to_be_disabled()

    page.goto(base+'/people/excel-data-center')
    page.get_by_role('button',name='Add manually').click()
    select,search=picker('Timezone (IANA)')
    search.fill('troll')
    select.select_option('Antarctica/Troll')
    expect(select).to_have_value('Antarctica/Troll')

    page.goto(base+'/workspace/my-profile')
    select,search=picker('Timezone')
    search.fill('st johns')
    expect(select.locator('optgroup option')).to_have_count(1)
    select.select_option('America/St_Johns')
    page.get_by_role('button',name='Save profile changes').click()
    expect(page.get_by_text('Professional profile saved.',exact=False)).to_be_visible()
    page.reload()
    expect(page.get_by_label('Timezone',exact=True)).to_have_value('America/St_Johns')

    page.goto(base+'/settings/account-security')
    select,search=picker('Time zone')
    expect(select).to_have_value('local')
    select.select_option('UTC')
    page.get_by_role('button',name='Save display settings').click()
    expect(page.get_by_text('Display settings saved.')).to_be_visible()
    search.fill('new york')
    select.select_option('America/New_York')
    page.get_by_role('button',name='Save display settings').click()
    expect(page.get_by_text('recent successful sign-ins in America/New_York.',exact=False)).to_be_visible()
    page.reload()
    expect(page.get_by_label('Time zone',exact=True)).to_have_value('America/New_York')
    page.set_viewport_size({'width':390,'height':850})
    assert page.locator('.timezone-picker').evaluate('(el)=>el.scrollWidth<=el.clientWidth+1')
    expect(page.get_by_label('Time zone',exact=True)).to_be_visible()

    page.goto(base+'/workspace/overview')
    page.get_by_role('button',name='Open AI bot').click()
    ai=page.locator('#sass-ai-floating-window')
    ai.get_by_role('tab',name='Assisted actions',exact=True).click()
    ai.get_by_label('Choose an HRM operation').select_option('admin_office_create')
    select,search=picker('Timezone (IANA)', ai)
    search.fill('europe kyiv')
    select.select_option('Europe/Kyiv')
    expect(select).to_have_value('Europe/Kyiv')
    assert not errors, errors
    print(f'PASS 6 screens, {len(catalog)} identifiers, mobile fit, and saved organization/office/profile/security settings')
    browser.close()
