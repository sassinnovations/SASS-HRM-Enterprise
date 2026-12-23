const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const ts=require('typescript');
const {createElement}=require('react');
const {renderToStaticMarkup}=require('react-dom/server');
const src=path.join(__dirname,'../src');
function render(name){
 const source=fs.readFileSync(path.join(src,name+'.tsx'),'utf8');
 const code=ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.ReactJSX}}).outputText;
 const m={exports:{}};
 new Function('require','module','exports',code)(name=>name==='./useRefreshData'?{useRefreshData(){}}:require(name),m,m.exports);
 return renderToStaticMarkup(createElement(m.exports[name],{employeeId:1,api:()=>{throw Error('Initial render must not make network calls');}}));
}
test('HR data quality mounts two distinct advisory editors and labels the safeguards',()=>{
 const app=fs.readFileSync(path.join(src,'App.tsx'),'utf8');
 assert.match(app,/isHR&&page==='dataquality'[^\n]*<AdvisoryRetentionRules/);
 assert.match(app,/isHR&&page==='dataquality'[^\n]*<AdvisoryHoldRequests/);
 assert.doesNotMatch(app,/mode="(?:holds|retention)"/);
 const rules=render('AdvisoryRetentionRules'),holds=render('AdvisoryHoldRequests');
 for(const text of ['Existing hold flags cannot be removed','No deletion or hold enforcement occurs.','Personal rule settings','Add advisory rule']) assert.ok(rules.includes(text),text);
 for(const text of ['These requests do not enforce deletion holds.','Awaiting my review','Personal hold review settings','Add hold request']) assert.ok(holds.includes(text),text);
 assert.doesNotMatch(rules+holds,/>\s*(?:Delete records|Enforce hold|Remove hold flag)\s*</i);
});
