"""Source regression: no global page outline, preserve the workspace and navigation."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'web/src'
app=(root/'App.tsx').read_text(encoding='utf-8')
layout=(root/'EnterpriseWorkspaceLayout.tsx').read_text(encoding='utf-8')
css=(root/'enterprise-layout-v41.css').read_text(encoding='utf-8')
assert 'PageSectionNavigator' not in app+layout
assert 'MutationObserver' not in layout
assert 'enterprise-section-nav' not in css+app+layout
assert all(label not in layout for label in ('On this page','Jump to a section','Page top'))
assert '<main className="content" ref={contentRef} id="hrm-main-content"><div className="page-content" key={page} data-hrm-page={page}>' in app
assert 'WorkspaceModuleBar' not in app
assert 'export function WorkspaceModuleBar' in layout
print('PASS: global outline and module bar absent; route content preserved')
