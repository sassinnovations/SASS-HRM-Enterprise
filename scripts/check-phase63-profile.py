"""Check professional-profile layout and saving with an authenticated synthetic user.
Requires built frontend, Python app dependencies and Playwright/Chromium.
Never connects to an existing HRM database.
"""
from io import BytesIO
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
import os
from PIL import Image
from playwright.sync_api import expect

ROOT=Path(__file__).resolve().parents[1]
fixture=run_path(str(ROOT/'scripts/check-phase54-browser.py'))

def check(page,origin,routes,password):
    page.goto(origin+'/sign-in')
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for(timeout=25000)
    page.goto(origin+routes['profile'])
    card=page.locator('.profile-professional-card')
    expect(card).to_be_visible(timeout=25000)
    controls=card.locator('.profile-professional-fields')
    display=card.get_by_label('Preferred display name',exact=True)
    headline=card.get_by_label('Professional headline',exact=True)
    phone=card.get_by_label('Work contact number',exact=True)
    language=card.get_by_label('Preferred language (metadata)')
    search=card.get_by_role('searchbox',name='Search timezone')
    zone=card.get_by_label('Timezone',exact=True)
    def layout():
        return card.evaluate("""card=>{
            const r=e=>{const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right,bottom:b.bottom}};
            const fields=[...card.querySelectorAll('.profile-professional-fields>.profile-field:not(.profile-timezone-field)>:is(input,select)')];
            const timezone=card.querySelector('.profile-timezone-field');
            const tz=[timezone.querySelector('input'),timezone.querySelector('select')];
            const css=getComputedStyle(card);
            const width=card.clientWidth-parseFloat(css.paddingLeft)-parseFloat(css.paddingRight);
            const about=card.querySelector('.profile-professional-form textarea');
            return {width, fields:fields.map(r),zone:tz.map(r),about:r(about),card:r(card),overflow:card.scrollWidth-card.clientWidth,controlHeight:parseFloat(getComputedStyle(fields[0]).height)};
        }""")
    for width in (1920,1440,1100,1024,768,390,320):
        page.set_viewport_size({'width':width,'height':900})
        page.wait_for_timeout(160)
        d=layout()
        f=d['fields'];z=d['zone'];wide=d['width']>480
        assert len(f)==4 and len(z)==2,(width,d)
        assert max(abs(a['h']-d['controlHeight']) for a in f+z)<1,(width,d)
        assert d['overflow']<=1,(width,d)
        for a in f+z+[d['about']]:
            assert a['x']>=d['card']['x'] and a['right']<=d['card']['right']+1,(width,d)
        assert z[0]['y']>=max(a['bottom'] for a in f) and d['about']['y']>=max(a['bottom'] for a in z),(width,d)
        if wide:
            for a,b in ((f[0],f[1]),(f[2],f[3]),(z[0],z[1])):
                assert abs(a['y']-b['y'])<1 and abs(a['w']-b['w'])<1 and b['x']>a['right'],(width,d)
            assert abs(f[0]['x']-f[2]['x'])<1 and abs(f[1]['x']-f[3]['x'])<1,(width,d)
            assert abs(f[0]['x']-z[0]['x'])<1 and abs(f[1]['x']-z[1]['x'])<1,(width,d)
        else:
            for a,b in zip(f+z,(f+z)[1:]):
                assert b['y']>=a['bottom'] and abs(a['x']-b['x'])<1 and abs(a['w']-b['w'])<1,(width,d)
        print(f'PASS: {width}px viewport, {d["width"]:.0f}px editor, {"2-column" if wide else "stacked"} form, aligned {d["controlHeight"]:.0f}px controls',flush=True)
        if os.getenv('PHASE63_SCREENSHOT_DIR') and width in (1440,1024,390):
            folder=Path(os.environ['PHASE63_SCREENSHOT_DIR'])
            folder.mkdir(parents=True,exist_ok=True)
            card.screenshot(path=str(folder/f'profile-{width}.png'))
    page.set_viewport_size({'width':1440,'height':900})
    display.fill('QA Professional')
    headline.fill('QA Operations Specialist')
    phone.fill('+91 90000 00000')
    language.select_option('te')
    search.fill('Tokyo')
    expect(zone.locator('option[value="Asia/Tokyo"]')).to_have_count(1)
    zone.select_option('Asia/Tokyo')
    expect(search).to_have_value('')
    card.get_by_label('About me',exact=True).fill('Synthetic profile for layout regression.')
    card.get_by_role('button',name='Save profile changes').click()
    expect(page.get_by_text('Professional profile saved.',exact=False)).to_be_visible(timeout=15000)
    page.reload()
    expect(display).to_have_value('QA Professional',timeout=20000)
    expect(headline).to_have_value('QA Operations Specialist')
    expect(phone).to_have_value('+91 90000 00000')
    expect(language).to_have_value('te')
    expect(zone).to_have_value('Asia/Tokyo')
    display.fill('Unsaved edit')
    card.get_by_role('button',name='Discard unsaved edits').click()
    expect(display).to_have_value('QA Professional')
    picture=BytesIO()
    Image.new('RGB',(48,48),(90,100,220)).save(picture,format='PNG')
    card.get_by_label('Upload profile photo').set_input_files({'name':'qa.png','mimeType':'image/png','buffer':picture.getvalue()})
    expect(card.get_by_text('Replace photo',exact=True)).to_be_visible(timeout=15000)
    page.once('dialog',lambda dialog:dialog.accept())
    card.get_by_role('button',name='Remove photo').click()
    expect(card.get_by_text('Upload photo',exact=True)).to_be_visible(timeout=15000)
    print('PASS: timezone search/selection, profile save/reload, discard, photo upload/removal',flush=True)

if __name__=='__main__':
    with TemporaryDirectory(prefix='sass-phase63-profile-') as tmp:
        fixture['main_test'](tmp,check)
