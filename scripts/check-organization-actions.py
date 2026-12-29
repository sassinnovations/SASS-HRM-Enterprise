"""Build web/dist first. Run in a clean extraction with Playwright and Chromium."""
from datetime import date, timedelta
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

fixture = run_path(str(Path(__file__).with_name('check-phase54-browser.py')))

# Measure real text nodes so a bare label after an SVG is tested too.
CHECK = """buttons => buttons.flatMap(button => {
    const row = button.closest('.org-item').getBoundingClientRect();
    const bounds = button.getBoundingClientRect();
    const text = document.createTreeWalker(button, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    while (text.nextNode()) {
        if (!text.currentNode.textContent.trim()) continue;
        range.selectNodeContents(text.currentNode);
        const label = range.getBoundingClientRect();
        if (range.getClientRects().length === 1 && label.width > 0 &&
            label.left >= bounds.left && label.right <= bounds.right &&
            label.top >= bounds.top && label.bottom <= bounds.bottom &&
            bounds.left >= row.left - 1 && bounds.right <= row.right + 1 &&
            bounds.top >= row.top - 1 && bounds.bottom <= row.bottom + 1 &&
            button.scrollWidth <= button.clientWidth + 1 &&
            button.scrollHeight <= button.clientHeight + 1) return [];
    }
    return [button.getAttribute('aria-label')];
})"""


def check(page, origin, routes, password):
    import main  # The fixture has already selected its temporary SQLite database.
    with main.db() as db:
        for name in ('Business Development Manager', 'IT', 'A' * 80):
            db.execute('INSERT INTO departments(name,location) VALUES(?,?)', (name, 'Hyderabad'))
        db.execute('INSERT INTO holidays(name,day,location) VALUES(?,?,?)',
                   ('Company holiday', (date.today() + timedelta(days=7)).isoformat(), 'All'))
        db.execute("""INSERT INTO announcements(title,body,created_at,author_id)
                      SELECT 'Team news','Temporary test record',?,id FROM employees WHERE role='admin'""",
                   (date.today().isoformat(),))
    page.emulate_media(reduced_motion='reduce')
    page.goto(origin + '/sign-in')
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for()
    page.goto(origin + routes['organization'])
    workspace = page.locator('.org-workspace')
    for title in ('Business Development Manager', 'Company holiday', 'Team news'):
        workspace.get_by_role('button', name='Edit ' + title, exact=True).wait_for()
    buttons = workspace.locator('.org-controls button')
    assert buttons.count() >= 10
    for width in (1920, 1440, 1280, 1051, 1050, 768, 651, 650, 390, 320):
        page.set_viewport_size({'width': width, 'height': 900})
        page.evaluate('document.fonts.ready')
        issues = buttons.evaluate_all(CHECK)
        assert not issues, (width, issues)
        assert workspace.evaluate('el => el.scrollWidth <= el.clientWidth + 1'), width
        print(f'PASS {width}px, {buttons.count()} organization actions', flush=True)
    for title, kind in [('IT', 'department'), ('Company holiday', 'holiday'), ('Team news', 'announcement')]:
        workspace.get_by_role('button', name='Edit ' + title, exact=True).click()
        editor = page.get_by_role('dialog', name='Edit ' + kind)
        assert editor.locator('input').first.input_value() == title
        editor.get_by_role('button', name='Cancel', exact=True).click()
        workspace.get_by_role('button', name='Delete ' + title, exact=True).click()
        dialog = page.get_by_role('alertdialog', name='Delete ' + kind)
        assert dialog.locator('strong').inner_text() == title
        assert dialog.locator('button[type=submit]').is_disabled()
        dialog.get_by_role('button', name='Cancel', exact=True).click()
    print('PASS edit target, guarded deletion and cancellation for all three lists')


if __name__ == '__main__':
    with TemporaryDirectory(prefix='sass-org-actions-') as tmp:
        fixture['main_test'](tmp, check)
