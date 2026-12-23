"""Check the production UI against FastAPI with an isolated SQLite fixture.

Run from a clean extraction after building web/dist. Requires Playwright and
Chromium. No credentials, saved records or external services are used.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
from runpy import run_path
import json
import os

ROOT = Path(__file__).resolve().parents[1]
fixture = run_path(str(ROOT/'scripts/check-phase54-browser.py'))
WIDTHS = (1440, 768, 390, 320)
MEASURE = r"""(selector) => {
 const scope = document.querySelector(selector);
 const visible = el => el.offsetWidth && el.offsetHeight && getComputedStyle(el).visibility !== 'hidden' && getComputedStyle(el).opacity!=='0';
 const all = query => [...scope.querySelectorAll(query)].filter(visible);
 const issues = new Set(), narrow = new Set();
 const check = (el, reason) => issues.add([reason,el.tagName,el.className,el.parentElement.className].join(' '));
 const css = el=>getComputedStyle(el);
 const control = innerWidth<=820 ? 44 : 40;
 const inputText = innerWidth<=560 ? '16px' : '14px';
 if (document.documentElement.scrollWidth>innerWidth+1 || scope.scrollWidth>scope.clientWidth+1)
   check(scope,'Horizontal page overflow');
 const fields = all('input:not([type=hidden],[type=checkbox],[type=radio],[type=color],[type=range],[type=file]),select:not([multiple])');
 for(const el of fields){
   if(css(el).fontSize!==inputText)check(el,'Field font '+css(el).fontSize);
   if(el.offsetHeight!==control && !el.closest('.global-search,.sidebar-nav-search'))check(el,'Field height '+el.offsetHeight);
   if(el.offsetWidth<86 && !['number','time'].includes(el.type))narrow.add(el.tagName+' '+el.className+' '+el.parentElement.className);
 }
 const buttons = all('button');
 let actions = 0;
 if (scope.matches('.page-content')) {
   for (const el of document.querySelectorAll('.topbar button:not(.notification-popover button)')) {
     if (!visible(el)) continue;
     if (css(el).fontSize!=='14px'||el.offsetHeight<control-1) check(el,'Header control size');
     if (el.scrollHeight>el.clientHeight+2||el.scrollWidth>el.clientWidth+2) check(el,'Header control clipped');
   }
 }
 for(const el of buttons){
   const style=css(el);
   if(style.getPropertyValue('--hr-action').trim()!=='1')continue;
   actions++;
   if(style.fontSize!=='14px'||style.fontWeight!=='600'||style.borderRadius!=='8px')check(el,'Action type or corners');
   if(el.offsetHeight<control-1)check(el,'Short action');
   if(el.scrollHeight>el.clientHeight+2 || el.scrollWidth>el.clientWidth+2)check(el,'Clipped action');
 }
 for(const [query,size] of [['h1',innerWidth<=820?'24px':'28px'],['h2,h3','18px'],['label','14px'],['p:not(.helper-note),td','14px'],['small,th','12px']]){
   for(const el of all(query)){
     if(el.matches('.login-card h2'))continue;
     if(css(el).fontSize!==size)check(el,'Typography '+css(el).fontSize);
   }
 }
 return {buttons:buttons.length,actions,fields:fields.length,issues:[...issues],narrow:[...narrow]};
}"""

def review(page, origin, routes, password):
    page.set_default_timeout(15000)
    page.emulate_media(reduced_motion='reduce')
    results=[]
    extras=[]
    def sample(key, selector, widths=WIDTHS):
        page.locator(selector).first.wait_for()
        for width in widths:
            page.set_viewport_size(dict(width=width,height=900))
            item=page.evaluate(MEASURE,selector)
            if item['issues'] or item['narrow']:
                print(key,width,item['issues'][:5],item['narrow'][:4],flush=True)
            results.append(dict(screen=key,width=width,**item))
    page.goto(origin+'/sign-in')
    # Settle viewport changes immediately, including the mobile sidebar slide.
    page.add_style_tag(content='* { transition-duration: 0s !important; transition-delay: 0s !important }')
    sample('sign-in','.login-card')
    page.locator('.signup-switch button').click()
    sample('registration','.signup-card')
    page.locator('.signup-switch button').click()
    page.locator('#sass-login-email').fill('admin@test.invalid')
    page.locator('#sass-login-password').fill(password)
    page.locator('.login-submit').click()
    page.locator('#hrm-main-content').wait_for(timeout=30000)
    page.wait_for_timeout(450)
    assert len(routes)==75
    for index,(key,path) in enumerate(routes.items(),1):
        expected={'assistant':'dashboard','helpdesk':'requestdesk'}.get(key,key)
        page.evaluate("path=>{history.pushState({},'',path);window.dispatchEvent(new PopStateEvent('popstate'))}",path)
        selector='[data-hrm-page="'+expected+'"]'
        page.locator(selector).wait_for()
        page.wait_for_timeout(110)
        assert not page.locator('.enterprise-module-bar,.enterprise-section-bar,.sass-boot-failure,.sass-connectivity-warning').count(),key
        sample(key,selector)
        if key=='assistant':
            page.get_by_role('button',name='Close AI bot',exact=True).click()
            extras.append('assistant')
        if key=='employees':
            page.get_by_role('button',name='Add employee',exact=True).first.click()
            sample('employee dialog','.enterprise-workflow-dialog')
            page.locator('.enterprise-workflow-dialog .modal-footer').get_by_role('button',name='Cancel').click()
        if key=='calendar':
            page.get_by_role('button',name='Add personal event',exact=True).first.click()
            sample('calendar dialog','.v27-event-dialog')
            page.locator('.v27-event-dialog .modal-footer').get_by_role('button',name='Cancel').click()
        if index%10==0:print('Inspected',index,'routes',flush=True)
    report={'routes':len(routes),'widths':WIDTHS,'extra':extras,'measurements':results}
    if os.getenv('HRM_UI_REPORT'):
        Path(os.environ['HRM_UI_REPORT']).write_text(json.dumps(report,indent=2),encoding='utf-8')
    failures=[r for r in results if r['issues'] or r['narrow']]
    print('Mounted',len(routes),'routes plus two sign-in states and two dialogs.',len(results),'measurements.',len(failures),'failures.',flush=True)
    assert not failures,Counter(issue for r in failures for issue in r['issues']+r['narrow']).most_common(10)

if __name__=='__main__':
    with TemporaryDirectory(prefix='hrm-ui-') as tmp:
        fixture['main_test'](tmp,review)
