const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
let ts;try{ts=require('typescript')}catch{ts=require(require('node:child_process').execSync('npm root -g',{encoding:'utf8'}).trim()+'/typescript')}
const source=fs.readFileSync(path.join(__dirname,'../src/PeopleDirectoryFilters.tsx'),'utf8').replace("import './people-directory-filters.css';",'');
const m={exports:{}};new Function('module','exports',ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020,jsx:ts.JsxEmit.React}}).outputText)(m,m.exports);
const {matchesAccount,matchesEmployee,noAccountFilters,noEmployeeFilters}=m.exports;
const deleted={id:1,name:'Synthetic Former Staff',code:'TEST-FORMER',account_active:0,account_deleted_at:'2026-12-01',role:'employee'};
const suspended={id:2,name:'Synthetic Suspended',account_active:0,session_version:1,role:'employee'};
const pending={id:3,name:'Synthetic Pending',account_active:0,session_version:0,role:'employee'};
const active={id:4,name:'Synthetic Active',account_active:1,role:'employee'};
assert.equal(matchesAccount(deleted,noAccountFilters),false);
assert.equal(matchesAccount(deleted,{...noAccountFilters,query:'Former'}),false);
assert.equal(matchesAccount(deleted,{...noAccountFilters,status:'Permanently deleted',query:'Former'}),true);
assert.equal(matchesAccount(active,{...noAccountFilters,status:'Permanently deleted'}),false);
for(const person of [suspended,pending,active]){assert(matchesAccount(person,noAccountFilters));assert(matchesEmployee(person,noEmployeeFilters))}
assert(!matchesEmployee(deleted,noEmployeeFilters));
console.log('PASS: deleted accounts hidden by default, explicit HR history filter, suspended and pending accounts preserved');
