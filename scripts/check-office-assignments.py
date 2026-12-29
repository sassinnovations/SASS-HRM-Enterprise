"""Run with the built web app and Playwright on a clean, isolated extraction."""
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from playwright.sync_api import expect

fixture = run_path(str(Path(__file__).with_name('check-phase54-browser.py')))


def check(page, origin, routes, password):
    import main  # The fixture sets a temporary SQLite path before loading the API.
    with main.db() as db:
        db.execute("UPDATE employees SET location='Hyderabad'")
        # Three fixture users plus 56 staff, with a deleted record excluded.
        for i in range(57):
            db.execute("""INSERT INTO employees
                (code,name,email,role,designation,department,location,work_mode,join_date,
                 password_hash,account_active,account_deleted_at)
                VALUES(?,?,?,'employee','Analyst','Operations','Hyderabad',?,'2026-01-01',?,0,?)""",
                (f'Q{i:03}', f'Test {i}', f'q{i}@test.invalid', 'Remote' if i<9 else 'Hybrid',
                 'no-login', '2026-01-10' if i==56 else None))
        for office in [('500081', 'India office', 'Hyderabad', 'India', 'HUDA Techno Enclave, HITEC City', 'Asia/Kolkata'),
                       ('19901', 'US office', 'Dover', 'USA', 'Dover, DE', 'US/Eastern')]:
            db.execute("""INSERT INTO organization_offices
                (code,name,city,country,address,timezone,is_active,updated_at,updated_by)
                SELECT ?,?,?,?,?,?,1,'2026-01-01',id FROM employees WHERE role='admin'""", office)

    page.goto(origin + '/sign-in')
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for(timeout=30000)
    page.goto(origin + routes['employees'])
    metrics = page.locator('[data-hrm-page=employees] .metric-line b')
    expect(metrics.first).to_have_text('59', timeout=20000)
    expect(metrics.last).to_have_text('9')
    page.goto(origin + routes['orgsettings'])
    hyderabad = page.locator('.org-office').filter(has_text='HITEC City')
    dover = page.locator('.org-office').filter(has_text='Dover')
    expect(hyderabad).to_contain_text('59 employees assigned (9 remote)', timeout=20000)
    expect(dover).to_contain_text('0 employees assigned')
    expect(hyderabad.get_by_role('button', name='Delete')).to_be_disabled()
    expect(dover.get_by_role('button', name='Delete')).to_be_enabled()
    print('PASS HRIS 59 people, 9 remote. Hyderabad 59, Dover 0. Deleted account excluded.', flush=True)

    with main.db() as db:
        db.execute("UPDATE employees SET location='  dOVEr ' WHERE code='Q000'")
    page.get_by_role('button', name='Refresh data').click()
    expect(hyderabad).to_contain_text('58 employees assigned (8 remote)', timeout=20000)
    expect(dover).to_contain_text('1 employee assigned (1 remote)')
    expect(dover.get_by_role('button', name='Delete')).to_be_disabled()
    print('PASS moving one remote employee changes both office totals on refresh.', flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(prefix='hrm-office-') as tmp:
        fixture['main_test'](tmp, check)
