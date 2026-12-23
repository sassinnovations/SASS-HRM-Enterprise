const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const ts=require('typescript');
const {createElement}=require('react');
const {renderToStaticMarkup}=require('react-dom/server');
const root=path.join(__dirname,'../src');
function render(file,component,props={}){
 const source=fs.readFileSync(path.join(root,file+'.tsx'),'utf8');
 const {outputText}=ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.ReactJSX}});
 const target={exports:{}};
 new Function('require','module','exports',outputText)(name=>name==='./useRefreshData'?{useRefreshData(){}}:require(name),target,target.exports);
 return renderToStaticMarkup(createElement(target.exports[component],{employeeId:1,api:()=>{throw Error('Initial render must not call API')},...props}));
}
test('HR data quality mounts three protected workflows, with separate views and no destructive operations',()=>{
 const app=fs.readFileSync(path.join(root,'App.tsx'),'utf8');
 assert.match(app,/isHR&&page==='dataquality'&&<DatabaseQualityChecks/);
 assert.match(app,/isHR&&page==='dataquality'&&<EmployeeCorrectionReviews/);
 const checks=render('DatabaseQualityChecks','DatabaseQualityChecks');
 const correction=render('EmployeeCorrectionReviews','EmployeeCorrectionReviews');
 const consent=render('PersonnelReviews','PersonnelReviews',{kind:'consent-evidence'});
 for(const [html,labels] of [
  [checks,['Run all checks','Results are counts only and do not modify profiles.','Personal check settings']],
  [correction,['Correct the source separately before recording resolution.','Awaiting my independent review','Personal correction settings']],
  [consent,['HR case consent evidence register','Append only','Use a non-sensitive opaque reference']],
 ]) for(const label of labels)assert.ok(html.includes(label),label);
 // Consent filters/preferences mount only after HR selects an employee.
 const consentSource=fs.readFileSync(path.join(root,'PersonnelReviews.tsx'),'utf8');
 assert.ok(consentSource.includes('aria-label="Consent evidence filters"'));
 assert.match(consentSource,/Personal consent evidence view/);
 assert.doesNotMatch(checks+correction+consent,/>\s*(?:Download CSV|Modify profiles|Delete evidence|Grant access)\s*</i);
});
