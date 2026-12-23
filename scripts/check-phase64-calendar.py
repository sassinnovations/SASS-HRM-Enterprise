"""Authenticated reference-style month panels and private-event regression on synthetic SQLite data.

Phase 69 replaces the former open month layout; the separate agenda range stays open.
"""
import os
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from playwright.sync_api import expect

ROOT=Path(__file__).resolve().parents[1]
fixture=run_path(str(ROOT/'scripts/check-phase54-browser.py'))

def check(page,origin,routes,password):
    page.goto(origin+'/sign-in')
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for(timeout=25000)
    page.goto(origin+routes['calendar'])
    calendar=page.locator('.v27-calendar')
    expect(calendar).to_be_visible(timeout=25000)
    expect(calendar).to_have_attribute('aria-busy','false',timeout=25000)
    month=calendar.locator('.v27-month')
    agenda=calendar.locator('.v27-agenda')
    def assert_open(section):
        style=section.evaluate("""el=>{
            const s=getComputedStyle(el);
            return {card:el.classList.contains('section-card'),background:s.backgroundColor,image:s.backgroundImage,border:[s.borderTopWidth,s.borderRightWidth,s.borderBottomWidth,s.borderLeftWidth],shadow:s.boxShadow,radius:s.borderTopLeftRadius};
        }""")
        assert not style['card'] and style['background']=='rgba(0, 0, 0, 0)' and style['image']=='none',style
        assert style['border']==['0px']*4 and style['shadow']=='none' and style['radius']=='0px',style
    def assert_panel(section):
        style=section.evaluate("""el=>{
            const s=getComputedStyle(el);
            return {background:s.backgroundColor,border:s.borderTopWidth,radius:parseFloat(s.borderTopLeftRadius),
                    padding:parseFloat(s.paddingLeft),shadow:s.boxShadow};
        }""")
        assert style['background']=='rgb(255, 255, 255)',style
        assert style['border']=='1px' and style['radius']>=14 and style['padding']>=14,style
        assert style['shadow']=='none',style
    for width in (1920,1440,1100,1024,768,390,320):
        page.set_viewport_size({'width':width,'height':900})
        page.wait_for_timeout(160)
        assert_panel(month)
        assert_panel(agenda)
        rect=calendar.locator('.v27-calendar-layout').evaluate("""el=>{
            const r=e=>{const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right,bottom:b.bottom}};
            const m=el.querySelector('.v27-month'),a=el.querySelector('.v27-agenda');
            return {layout:r(el),month:r(m),agenda:r(a),overflow:el.scrollWidth-el.clientWidth,
                week:[...m.querySelectorAll('.v27-weekday')].map(r),
                days:[...m.querySelectorAll('.v27-day')].map(r)};
        }""")
        m=rect['month'];a=rect['agenda'];layout=rect['layout']
        assert rect['overflow']<=1,(width,rect)
        assert len(rect['week'])==7 and 28<=len(rect['days'])<=42,(width,rect)
        assert all(x['x']>=m['x']-1 and x['right']<=m['right']+1 for x in rect['days']),(width,rect)
        assert abs(max(x['w'] for x in rect['week'])-min(x['w'] for x in rect['week']))<1,(width,rect)
        if width>1050:
            assert abs(m['y']-a['y'])<1 and a['x']>m['right'],(width,rect)
            assert a['h']>=422 and min(x['h'] for x in rect['days'])>=80,(width,rect)
            if width>=1440:
                assert 1.50<=m['w']/a['w']<=1.73,(width,rect)
        else:
            assert a['y']>=m['bottom'] and abs(a['x']-m['x'])<1,(width,rect)
        assert a['right']<=layout['right']+1,(width,rect)
        expect(month.locator('.v27-selected')).to_have_attribute('aria-pressed','true')
        print(f'PASS: {width}px viewport, rounded month and day panels, {"side by side" if width>1050 else "stacked"}, aligned seven-day grid',flush=True)
        if os.getenv('PHASE64_SCREENSHOT_DIR') and width in (1920,390):
            target=Path(os.environ['PHASE64_SCREENSHOT_DIR']);target.mkdir(exist_ok=True,parents=True)
            calendar.locator('.v27-calendar-layout').screenshot(path=str(target/f'calendar-{width}.png'))
    page.set_viewport_size({'width':1440,'height':900})
    heading=month.locator('h2')
    original=heading.inner_text()
    calendar.get_by_role('button',name='Next month',exact=True).click()
    expect(heading).not_to_have_text(original)
    calendar.get_by_role('button',name='Previous month',exact=True).click()
    expect(heading).to_have_text(original)
    choice=month.locator('.v27-day:not(.v27-other):not(.v27-selected)').first
    target=choice.get_attribute('aria-label').rsplit(', ',1)[0]
    choice.click()
    expect(agenda.locator('h3')).to_have_text(target)
    expect(calendar).to_have_attribute('aria-busy','false',timeout=25000)
    calendar.get_by_role('button',name='Add event on selected day').click()
    dialog=page.get_by_role('dialog',name='Add personal event')
    dialog.get_by_label('Event title').fill('QA Calendar Entry')
    dialog.get_by_role('button',name='Save personal event').click()
    expect(agenda.get_by_text('QA Calendar Entry',exact=True)).to_be_visible(timeout=25000)
    agenda.get_by_role('button',name='Edit',exact=True).click()
    dialog=page.get_by_role('dialog',name='Edit personal event')
    dialog.get_by_label('Event title').fill('QA Calendar Updated')
    dialog.get_by_role('button',name='Save personal event').click()
    expect(agenda.get_by_text('QA Calendar Updated',exact=True)).to_be_visible(timeout=25000)
    # Verify the saved event through the separate agenda view.
    calendar.get_by_role('button',name='Agenda',exact=True).click()
    range_view=calendar.locator('.v27-agenda-range')
    expect(range_view).to_be_visible()
    assert_open(range_view)
    expect(range_view.get_by_text('QA Calendar Updated',exact=True)).to_be_visible(timeout=25000)
    range_view.get_by_role('button',name='Duplicate',exact=True).click()
    dialog=page.get_by_role('dialog',name='Add personal event')
    dialog.get_by_label('Event title').fill('QA Calendar Copy')
    dialog.get_by_role('button',name='Save personal event').click()
    expect(range_view.get_by_text('QA Calendar Copy',exact=True)).to_be_visible(timeout=25000)
    for title in ('QA Calendar Copy','QA Calendar Updated'):
        row=range_view.locator('.v27-agenda-item').filter(has_text=title)
        page.once('dialog',lambda dialog:dialog.accept())
        row.get_by_role('button',name='Delete',exact=True).click()
        expect(row).to_have_count(0,timeout=25000)
    calendar.get_by_role('button',name='Month',exact=True).click()
    expect(month).to_be_visible()
    assert_panel(month)
    print('PASS: month/date navigation, add, edit, agenda view, duplicate and delete personal events',flush=True)

if __name__=='__main__':
    with TemporaryDirectory(prefix='sass-phase64-calendar-') as tmp:
        fixture['main_test'](tmp,check)
