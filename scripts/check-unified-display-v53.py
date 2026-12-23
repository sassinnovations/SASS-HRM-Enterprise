"""Synthetic Chromium layout coverage; not a mounted React or database test."""
from pathlib import Path
import os, re, shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'web/src'
# Resolve CSS in the static import dependency order used by main.tsx.
seen=set(); styles=[]
def visit(path):
    if path in seen:return
    seen.add(path)
    if path.suffix=='.css':styles.append(path);return
    for name in re.findall(r"\bimport\s+(?:[^;\n]*?\sfrom\s*)?['\"](\.[^'\"]+)['\"]",path.read_text(encoding='utf-8')):
        p=path.parent/name
        for candidate in (p,p.with_suffix('.tsx'),p.with_suffix('.ts')):
            if candidate.is_file() and candidate.suffix in ('.tsx','.ts','.css'):
                visit(candidate.resolve());break
visit(SRC/'main.tsx')
overlays=[SRC/'unified-display-v53.css',SRC/'interface-scale.css']; assert styles[-2:]==overlays
css='\n'.join(p.read_text(encoding='utf-8') for p in styles[:-2]); overlay='\n'.join(p.read_text(encoding='utf-8') for p in overlays)
assert not re.search(r'(?:^|[;{])\s*(?:background(?:-[\w-]+)?|color|border-color|box-shadow)\s*:',overlay,re.M),'Palette/background declaration in geometry-only stylesheet'
app=(SRC/'App.tsx').read_text();assert '<WorkspaceModuleBar' not in app and '<WorkspaceSection' not in app and 'className="enterprise-section-nav"' not in app
assert 'data-page-density={pageDisplay.values[page]}' not in app
# Representative real CSS class families, with synthetic contents only.
families=[('Core HR','section-card','field','table-scroll','section-heading'),('Recruitment','candidate-panel','candidate-filter-grid','candidate-table-wrap','candidate-panel-title'),('Management workflows','cw cw-card','cw-grid','cw-table-scroll','cw-title'),('Payroll','pay-card','pay-fields','pay-table-wrap','pay-actions'),('Employee services','es-card','es-fields','table-scroll','es-heading'),('Performance','ps-panel','ps-fields','table-scroll','ps-record-heading'),('Talent','talent-panel','talent-field','table-scroll','talent-panel-head'),('Workforce','wf-panel','wf-form-grid','table-scroll','wf-panel-title'),('Workspace controls','wc-panel','wc-field','table-scroll','wc-toolbar'),('HR service','cs-panel','cs-form','table-scroll','cs-panel-head'),('Security','sec-panel','sec-edit-form','sec-table-wrap','sec-panel-title'),('Self service','ssh-panel','ssh-control-grid','table-scroll','ssh-panel-header'),('Profile','profile-card','field','table-scroll','profile-card-heading'),('Operations','ops-card','field','ops-table-wrap','ops-card-head'),('Excel','exc-panel','field','table-scroll','exc-section-head'),('Data quality','dq-panel','dq-policy-grid','table-scroll','section-heading'),('Admin settings','asc-section','field','table-scroll','section-heading'),('Assets','am-card','am-fields','am-table-wrap','am-toolbar'),('Organization','org-panel','org-fields','table-scroll','section-heading'),('Compensation','cset-card','pay-fields','table-scroll','section-heading'),('Dashboard','gd-panel','field','table-scroll','gd-panel-head'),('Calendar','section-card','v27-event-fields','table-scroll','section-heading'),('Settings','ms-directory','field','table-scroll','section-heading')]
cols=''.join(f'<th>Column {i}</th>' for i in range(10)); cells=''.join(f'<td>Sample employee record {i}</td>' for i in range(9))+'<td><button class="cw-button">Edit record</button><button class="cw-button cw-danger">Delete</button></td>'
fields=''.join(f'<label class="field">Field {i}<input value="Sample value {i}"></label>' for i in range(5))+'<label class="field">Select employee<select><option>Sample employee</option></select></label>'
header='<div class="page-header"><div><div class="eyebrow">SASS HRM</div><h1>Employee management</h1><p>Manage employee records, settings and workflows.</p></div><div class="header-right"><button class="btn primary">Add record</button></div></div>'
def fixture(f,density=''):
    name,panel,grid,table,heading=f
    controls=f'<div class="{grid}" style="display:grid">{fields}</div>'
    data=f'<div class="{table}" tabindex="0"><table style="min-width:1100px"><thead><tr>{cols}</tr></thead><tbody><tr>{cells}</tr></tbody></table></div>'
    inner=f'<div class="{heading}"><h3>{name}</h3></div>{controls}{data}<div class="cw-actions"><button class="btn outline">Previous</button><button class="btn primary">Next</button></div>'
    if panel=='section-card':inner=f'<div class="section-heading"><h3>{name}</h3></div><div class="section-body">{controls}{data}<div class="button-pair"><button class="btn primary">Save</button></div></div>'
    return f'<div class="shell enterprise-layout"><aside class="sidebar"><div class="brand">SASS HRM</div><div class="sidebar-scroll"><div class="nav-list"><a>Employee HRIS</a></div></div></aside><div class="main-area"><header class="topbar"><div class="breadcrumb"><strong>{name}</strong></div><div class="top-actions"><button class="btn outline">Refresh</button></div></header><main class="content"><div class="page-content" data-page-density="{density}">{header}<section class="{panel}" id="panel">{inner}</section></div></main></div></div>'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or None,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':900});page.set_content('<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><style>'+css+'</style><style id="v53"></style><div id="root"><div id="fixture"></div></div>')
    page.evaluate('''()=>{const s=document.createElement('style');s.textContent='*{scroll-behavior:auto!important}';document.head.append(s)}''')
    palette='''()=>['.content','.page-header','#panel','#panel input','#panel button','#panel thead'].map(sel=>{const e=document.querySelector(sel),s=getComputedStyle(e);return [s.backgroundColor,s.backgroundImage,s.backgroundPosition,s.backgroundSize,s.color]})'''
    cases=0
    for w in (360,768,1024,1440,1920):
        page.set_viewport_size({'width':w,'height':900})
        for f in families:
            page.evaluate('([html])=>{document.querySelector("#fixture").innerHTML=html;document.querySelector("#v53").textContent=""}',[fixture(f)])
            before=page.evaluate(palette);page.evaluate('(css)=>document.querySelector("#v53").textContent=css',overlay);after=page.evaluate(palette)
            assert before==after,(w,f[0],'palette changed',before,after)
            result=page.evaluate('''()=>{const c=document.querySelector('.content'),t=document.querySelector('#panel table').parentElement,p=document.querySelector('#panel');return {content:c.clientWidth,scroll:c.scrollWidth,table:t.clientWidth,tableScroll:t.scrollWidth,panel:p.clientWidth,panelScroll:p.scrollWidth}}''')
            assert result['scroll']<=result['content']+1,(w,f[0],result)
            assert result['panelScroll']<=result['panel']+1,(w,f[0],result)
            if result['tableScroll']>result['table']+1:
                page.locator('#panel table').locator('..').evaluate('(e)=>e.scrollLeft=e.scrollWidth');assert page.locator('#panel table').locator('..').evaluate('(e)=>e.scrollLeft')>0
            cases+=1
        print(f'PASS {w}px: {len(families)} component-family fixtures; overflow and background checks',flush=True)
    # Verify saved density affects the real shared sizing variables and table cells.
    heights={}
    for d in ('compact','comfortable'):
        page.evaluate('(html)=>document.querySelector("#fixture").innerHTML=html',fixture(families[2],d));heights[d]=page.locator('#panel td').first.evaluate('(e)=>getComputedStyle(e).paddingTop')
    assert heights=={'compact':'7px','comfortable':'12px'},heights
    print(f'PASS {cases} responsive fixtures; original computed palette retained; compact/comfortable spacing: {heights}')
    login='<div class="login-shell enterprise-login-layout"><aside class="login-intro"><div class="login-brand">SASS HRM</div><div class="login-statement"><h1>People first.</h1><p>Everything connected.</p></div></aside><main class="login-main"><div class="login-panel"><form class="login-card"><h2>Sign in to your workspace</h2><label>Email</label><input type="email"><label>Password</label><div class="login-password-field"><input type="password"><button type="button" class="login-password-visibility" aria-label="Show password"><svg width="18" height="18" viewBox="0 0 18 18"><circle cx="9" cy="9" r="5"/></svg></button></div><label class="remember-account"><input type="checkbox">Remember account</label><button class="btn primary login-submit">Sign in</button></form></div></main></div>'
    modal='<div class="modal-overlay"><div class="modal-box enterprise-workflow-dialog" role="dialog"><div class="modal-header"><h2>Edit record</h2><button>Close</button></div><form><div class="form-content">'+fields*4+'</div><div class="modal-footer"><button class="btn outline">Cancel</button><button class="btn primary">Save changes</button></div></form></div></div>'
    for w in (360,768,1024,1440,1920):
        page.set_viewport_size({'width':w,'height':800})
        page.evaluate('([html])=>{document.querySelector("#fixture").innerHTML=html;document.querySelector("#v53").textContent=""}',[login])
        login_palette="""()=>['.login-main','.login-intro','.login-card'].map(sel=>{const s=getComputedStyle(document.querySelector(sel));return [s.backgroundImage,s.backgroundColor,s.backgroundPosition,s.backgroundSize,s.color]})"""
        before=page.evaluate(login_palette);page.evaluate('(css)=>document.querySelector("#v53").textContent=css',overlay);assert before==page.evaluate(login_palette)
        assert page.locator('.login-card').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1'),(w,page.locator('.login-card').evaluate('(e)=>[e.scrollWidth,e.clientWidth,Array.from(e.querySelectorAll("*")).map(x=>[x.className,x.clientWidth,x.scrollWidth,x.getBoundingClientRect().right])]'))
        assert page.locator('.login-submit').is_visible()
        html=fixture(families[0]).replace('</main></div></div>','</main></div>'+modal+'</div>')
        page.evaluate('(html)=>document.querySelector("#fixture").innerHTML=html',html)
        rect=page.locator('.modal-footer').bounding_box();assert rect and rect['y']>=0 and rect['y']+rect['height']<=800,(w,rect)
        assert page.locator('.form-content').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
    print('PASS 10 additional sign-in and dialog fixtures; sign-in background retained and modal actions visible')
    browser.close()
