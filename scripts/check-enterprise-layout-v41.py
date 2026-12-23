"""Synthetic responsive layout fixture. Requires Playwright and Chromium.
Does not run React, authenticate, or connect to MySQL."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'web/src'
styles='\n'.join((root/name).read_text(encoding='utf-8') for name in ['catalog-workspace.css','payroll-extra.css','module-settings-navigation.css','style.css','enterprise-white.css','botanical-white.css','sign-in-blue.css','frontend-layout.css','enterprise-layout-v41.css'])
columns=''.join(f'<th>Column {i}</th>' for i in range(1,12)); cells=''.join(f'<td>Long employee record {i}</td>' for i in range(1,12))
fields=''.join(f'<label class="field">Field {i}<input value="Example {i}"></label>' for i in range(14))
fixture=f'''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>{styles}</style></head><body><div class="shell enterprise-layout"><aside class="sidebar"><div class="brand">SASS HRM</div><div class="sidebar-scroll"><div class="sidebar-directory-label">HR WORKSPACE</div><div class="nav-group"><nav class="nav-list"><a>Employee HRIS</a></nav></div></div></aside><div class="main-area"><header class="topbar"><div class="breadcrumb"><button class="mobile-toggle">Menu</button><strong>Employee HRIS</strong></div><div class="top-actions"><button class="btn outline">Refresh data</button></div></header><nav class="enterprise-module-bar"><div class="enterprise-module-label">Module navigator</div><label><span>Area</span><select><option>People Management</option></select></label><label><span>Page</span><select><option>Employee HRIS</option></select></label></nav><main class="content"><div class="page-content"><div class="page-header"><div><div class="eyebrow">CORE HR</div><h1>Employee directory</h1><p>Workforce and reporting lines.</p></div><div class="header-right"><div class="button-pair"><button class="btn outline">Import staff</button><button class="btn primary">Add employee</button></div></div></div><div class="metric-line"><div>Employees<b>123</b></div><div>Departments<b>7</b></div><div>Locations<b>4</b></div></div><section class="section-card"><div class="section-heading"><div><h3>Records</h3><p>Authorized rows</p></div><div class="section-actions"><button class="btn outline">Export</button></div></div><div class="section-body"><div class="sass-table-container"><div class="sass-table-controls"><span>10 records</span><label>Rows <select><option>10</option></select></label></div><div class="table-scroll" tabindex="0"><table><thead><tr>{columns}</tr></thead><tbody><tr>{cells}</tr></tbody></table></div><div class="sass-table-pagination"><span>Showing 1–10 of 10</span><div><button>Previous</button><span>Page 1 of 1</span><button>Next</button></div></div></div></div></section><section class="ms-directory"><h2>Settings directory</h2><details open><summary>People</summary><ul><li>Employee HRIS</li><li>Company settings</li><li>Account administration</li></ul></details></section></div></main><footer class="footer">SASS HRM</footer></div><div class="modal-overlay" hidden style="display:none"><div class="modal-box enterprise-workflow-dialog" role="dialog"><div class="modal-header"><h2>Edit employee</h2><button>Close</button></div><form><div class="form-content">{fields}</div><div class="modal-footer"><button class="btn outline">Cancel</button><button class="btn primary">Save changes</button></div></form></div></div></div></body></html>'''
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or None,args=['--no-sandbox'])
 for width in (360,768,1024,1440,1920):
  page=browser.new_page(viewport={'width':width,'height':800});page.set_content(fixture)
  assert page.locator('.content > .page-content').count()==1
  assert page.locator('.content > .enterprise-section-nav').count()==0
  assert page.locator('.page-header h1').is_visible()
  result=page.evaluate('''()=>{const content=document.querySelector('.content'), table=document.querySelector('.table-scroll'), bar=document.querySelector('.enterprise-module-bar');return {content:content.clientWidth,scroll:content.scrollWidth,table:table.clientWidth,tableScroll:table.scrollWidth,bar:bar.clientWidth,barScroll:bar.scrollWidth}}''')
  assert result['scroll']<=result['content']+1 and result['barScroll']<=result['bar']+1,result
  assert result['tableScroll']>result['table'],result
  page.locator('.table-scroll').evaluate('(e)=>e.scrollLeft=e.scrollWidth');assert page.locator('.table-scroll').evaluate('(e)=>e.scrollLeft')>0
  page.locator('.modal-overlay').evaluate('(e)=>{e.hidden=false;e.style.display="flex"}')
  rect=page.locator('.modal-footer').bounding_box();assert rect and rect['y']>=0 and rect['y']+rect['height']<=800,rect
  assert page.locator('.form-content').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
  print(f'PASS {width}px: no page-level horizontal overflow; table scroll and dialog actions available')
  page.close()
 browser.close()
