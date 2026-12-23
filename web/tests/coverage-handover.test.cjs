const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const ts=require('typescript');
const {createElement}=require('react');
const {renderToStaticMarkup}=require('react-dom/server');
const root=path.join(__dirname,'../src');
const source=fs.readFileSync(path.join(root,'CoverageHandover.tsx'),'utf8');
test('the HR-only coverage screen mounts the new task manager and renders accessible settings',()=>{
 const app=fs.readFileSync(path.join(root,'App.tsx'),'utf8');
 assert.match(app,/isHR&&page==='coverage'&&<CoverageHandover/);
 assert.doesNotMatch(app,/CoverageServiceControls[^>]+kind="coverage"/);
 const js=ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.ReactJSX}});
 const exported={exports:{}};
 new Function('require','module','exports',js.outputText)(name=>name==='./useRefreshData'?{useRefreshData(){}}:require(name),exported,exported.exports);
 const html=renderToStaticMarkup(createElement(exported.exports.CoverageHandover,{api:()=>{throw Error('SSR must not make requests');}}));
 for(const label of ['Coverage handover tasks','Search coverage plans','Previous plans','Next plans','Personal view settings','Task status','Task sort','Rows per page','Overdue','Save current view','Reset saved defaults']){
  assert.ok(html.includes(label),label+' was not rendered');
 }
 assert.ok(!html.includes('Cancel task'),'task actions must wait until a plan and its tasks load');
});
