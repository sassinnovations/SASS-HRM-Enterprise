"""Test both leave decisions in the built UI with isolated API data and two logins."""
from datetime import date
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect

fixture = run_path(str(Path(__file__).with_name('check-phase54-browser.py')))


def check(employee, origin, routes, password):
    import main
    with main.db() as db:
        db.execute("UPDATE employees SET manager_id=(SELECT id FROM employees WHERE role='manager') WHERE role='employee'")
        db.execute("INSERT INTO leave_entitlements(leave_type,days,updated_at) VALUES('QA Leave',6,'2026-01-01')")
    manager = employee.context.new_page()
    errors = []
    manager.on('pageerror', lambda e: errors.append(str(e)))
    year = str(date.today().year + 1)
    modal = '.enterprise-workflow-dialog'
    bell = 'button[aria-label="Notifications"]'
    popover = '#sass-notification-popover'
    for page,role,route in [(employee,'employee','leave'),(manager,'manager','inbox')]:
        page.set_default_timeout(25000)
        page.goto(origin+'/sign-in')
        page.locator('#sass-login-email').fill(role+'@test.invalid')
        page.locator('#sass-login-password').fill(password)
        page.locator('.login-submit').click()
        page.locator('#hrm-main-content').wait_for()
        page.goto(origin+routes[route])
        page.locator(bell).wait_for()
    employee.locator('.leave-balances-body select').select_option(year)
    balance = employee.locator('.leave-balances-body .metric-line > div').filter(has_text='QA Leave')
    expect(balance).to_contain_text('0 approved / 6 allowed',timeout=20000)

    def focus(page):
        page.bring_to_front()
        page.wait_for_timeout(1100)
        page.evaluate("window.dispatchEvent(new Event('focus'))")

    for day, action, status in [('02','Approve','Approved'),('04','Reject','Rejected')]:
        employee.bring_to_front()
        employee.get_by_role('button',name='Request leave',exact=True).click()
        form = employee.locator(modal)
        form.locator('select').select_option('QA Leave')
        for field in form.locator('input[type=date]').all():
            field.fill(year+'-03-'+day)
        form.locator('textarea').fill('Synthetic private example')
        form.locator('[type=submit]').click()
        expect(form).to_have_count(0,timeout=20000)
        expect(employee.get_by_text('Awaiting manager QA',exact=True)).to_be_visible(timeout=20000)
        focus(manager)
        notice = manager.locator('.wc-alert').filter(has_text='Leave approval requested')
        expect(notice).to_contain_text('employee QA',timeout=20000)
        expect(notice).not_to_contain_text('Synthetic private example')
        if action=='Approve':
            manager.locator(bell).click()
            panel = manager.locator(popover)
            expect(panel).to_contain_text('Leave approval requested',timeout=15000)
        else:
            panel = notice
        panel.get_by_role('button',name=action,exact=True).click()
        confirm = manager.locator(modal)
        expect(confirm).to_contain_text(year+'-03-'+day)
        confirm.locator('[type=submit]').click()
        expect(confirm).to_have_count(0,timeout=20000)
        expect(notice).to_have_count(0,timeout=20000)
        manager.locator(bell).click()
        expect(manager.locator(popover)).not_to_contain_text('Leave approval requested')
        expect(manager.locator(bell+' .notification-indicator')).to_have_count(0)
        manager.locator(bell).click()
        focus(employee)
        expect(employee.get_by_text(status+' by manager QA',exact=True)).to_be_visible(timeout=20000)
        expect(balance).to_contain_text('1 approved / 6 allowed',timeout=15000)
        employee.locator(bell).click()
        expect(employee.locator(popover)).to_contain_text('was '+status.lower()+' by manager QA (reporting manager)',timeout=20000)
        expect(employee.locator(popover+' .leave-alert-actions')).to_have_count(0)
        employee.locator(bell).click()
        print('PASS',status,'manager alert cleared, employee result, history and personal balance',flush=True)

    manager.goto(origin+routes['leave'])
    manager.locator('.leave-report-filters input[type=number]').fill(year)
    manager.locator('.leave-report-filters button[type=submit]').click()
    row = manager.locator('.leave-report-table tbody tr').filter(has_text='employee QA').filter(has_text='QA Leave')
    expect(row).to_contain_text('2 decisions',timeout=20000)
    row.locator('summary').click()
    expect(row).to_contain_text('Approved by manager QA')
    expect(row).to_contain_text('Rejected by manager QA')
    assert row.locator('td').all_text_contents()[3:8]==['6','1','0','5','5']
    employee.goto(origin+routes['inbox'])
    expect(employee.locator('.wc-alert').filter(has_text='by manager QA')).to_have_count(2,timeout=20000)
    assert not errors, errors
    print('PASS team balances, both reviewers and employee notification history',flush=True)


if __name__=='__main__':
    with TemporaryDirectory(prefix='hrm-leave-') as tmp:
        fixture['main_test'](tmp,check)
