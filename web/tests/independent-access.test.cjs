const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const ts=require('typescript');
const {createElement}=require('react');
const {renderToStaticMarkup}=require('react-dom/server');
const source=path.join(__dirname,'../src');
test('HR data quality mounts the independent access review register, without a grant or export action',()=>{
 const app=fs.readFileSync(path.join(source,'App.tsx'),'utf8');
 assert.match(app,/isHR&&page==='dataquality'&&<><IndependentAccessReviews/);
 assert.doesNotMatch(app,/GovernanceControls[^>]+mode="access"/);
 const file=fs.readFileSync(path.join(source,'IndependentAccessReviews.tsx'),'utf8');
 const {outputText}=ts.transpileModule(file,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.ReactJSX}});
 const target={exports:{}};
 new Function('require','module','exports',outputText)(name=>name==='./useRefreshData'?{useRefreshData(){}}:require(name),target,target.exports);
 const html=renderToStaticMarkup(createElement(target.exports.IndependentAccessReviews,{employeeId:1,api:()=>{throw Error('The first render must not call APIs');}}));
 for(const text of ['Independent data-access reviews','Approval does not grant access or export records.','Awaiting my review','Resource filter','Personal review settings','Save current view','Reset saved defaults','Add review request'])
  assert.ok(html.includes(text),text+' is missing');
 assert.doesNotMatch(html,/>\s*(?:Grant access|Export records)\s*</i);
 assert.match(file,/expected:snapshot\(action\.row\)/);
});
