const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const ts=require('typescript');
const {createElement}=require('react');
const {renderToStaticMarkup}=require('react-dom/server');
const root=path.join(__dirname,'../src');
test('the two shared review registers render separate settings and no data release or hold enforcement action',()=>{
 const app=fs.readFileSync(path.join(root,'App.tsx'),'utf8');
 assert.match(app,/isHR&&page==='dataquality'[^\n]*<EmployeeExportReviews/);
 assert.doesNotMatch(app,/mode="exports"/);
 const source=fs.readFileSync(path.join(root,'AdvisoryHoldRequests.tsx'),'utf8');
 const {outputText}=ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.ReactJSX}});
 const target={exports:{}};
 new Function('require','module','exports',outputText)(name=>name==='./useRefreshData'?{useRefreshData(){}}:require(name),target,target.exports);
 const props={employeeId:1,api:()=>{throw Error('First render must not call the API')}};
 const html=renderToStaticMarkup(createElement(target.exports.EmployeeExportReviews,props));
 const holds=renderToStaticMarkup(createElement(target.exports.AdvisoryHoldRequests,props));
 for(const label of ['Employee data-export reviews','No files are generated, permissions changed or employee data released.','Awaiting my review','Scope filter','Recorded date from','Recorded date to','Save current view','Review purpose']){
  assert.ok(html.includes(label),label);
 }
 assert.match(holds,/Advisory retention-hold requests/);
 assert.match(holds,/Recorded date from/);
 assert.doesNotMatch(html+holds,/>\s*(?:Download export|Release records|Enforce hold|Grant access)\s*</i);
});
