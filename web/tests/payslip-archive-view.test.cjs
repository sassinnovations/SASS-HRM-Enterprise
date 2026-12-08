// Run: node web/tests/payslip-archive-view.test.cjs (TypeScript dependency installed)
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
let ts;try{ts=require('typescript')}catch{ts=require(require('node:child_process').execSync('npm root -g',{encoding:'utf8'}).trim()+'/typescript')}
const file=path.join(__dirname,'../src/payslipArchiveView.ts');
const m={exports:{}};new Function('module','exports',ts.transpileModule(fs.readFileSync(file,'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText)(m,m.exports);
const {archiveYears,archiveYear,yearCalendar,matchingEmployees}=m.exports;
assert.equal(archiveYear([],'',2026),'2026');
assert(archiveYears([],2026).includes('2025'));
assert(archiveYears([{month:'2010-01'}],2026).includes('2010'));
assert.equal(archiveYear([{month:'2025-12'},{month:'2026-01'}],'',2026),'2026');
assert.equal(archiveYear([{month:'2026-01'}],'2024',2026),'2024');
const records=[{month:'2026-01',net:100.11},{month:'2026-03',net:200.22},{month:'2025-12',net:500}];
const filled=yearCalendar(records,'2026');assert.equal(filled.calendar.length,12);assert.equal(filled.selected.length,2);assert.equal(filled.sum('net'),300.33);assert.equal(filled.calendar[1].item,undefined);assert.equal(filled.calendar[2].item.net,200.22);
const empty=yearCalendar(records,'2024');assert.equal(empty.calendar.length,12);assert(empty.calendar.every(x=>!x.item));assert.equal(empty.selected.length,0);
const employees=[{id:1,code:'SASS01',name:'Sample One'},{id:2,code:'SASS02',name:'Sample Two'}];
assert.deepEqual(matchingEmployees(employees,'two sass02','').map(x=>x.id),[2]);
assert.deepEqual(matchingEmployees(employees,'not found','1').map(x=>x.id),[1]);
assert.equal(matchingEmployees(employees,'','').length,2);
console.log('PASS archive year defaults, empty years, historical years, 12-month display, cent-accurate totals, name/code search and selected employee retention in search results');

const {filterRoster,monthArchiveStatus}=m.exports;
const roster=[{id:1,name:'One',department:'HR',active:1},{id:2,name:'Two',department:'IT',active:0}];
assert.deepEqual(filterRoster(roster,'','','IT','inactive').map(x=>x.id),[2]);
assert.deepEqual(filterRoster(roster,'','1','IT','inactive').map(x=>x.id),[1,2]);
assert.equal(monthArchiveStatus(false,undefined,true),'No payroll run');
assert.equal(monthArchiveStatus(false,{month:'2026-01',status:'Draft',included:1},true),'Draft');
assert.equal(monthArchiveStatus(false,{month:'2026-01',status:'Reviewed',included:0},true),'Not included (Reviewed)');
assert.equal(monthArchiveStatus(false,{month:'2026-01',status:'Published',included:1},true),'Published — refresh required');
assert.equal(monthArchiveStatus(true,undefined,false),'Published');
assert.equal(monthArchiveStatus(false,undefined,false),'Not published');
console.log('PASS department/status filters, retained selected employee, and HR monthly lifecycle labels');

const {archiveStatusCounts}=m.exports;
const draft2028={month:'2028-02',status:'Draft',included:1};
assert.equal(archiveYear([], '',2026,[draft2028]),'2028');
assert.equal(archiveYear([{month:'2026-10'}], '',2026,[draft2028]),'2028');
assert.equal(archiveYear([{month:'2026-10'}], '2026',2026,[draft2028]),'2026');
assert.equal(archiveYear([], '',2026,[{...draft2028,included:0}]),'2026');
assert.deepEqual(archiveStatusCounts(yearCalendar([],'2028').calendar,[draft2028],true),{'No payroll run':11,Draft:1});
console.log('PASS draft-only historical year selection and annual status counts');

const {annualPreview}=m.exports;
const preview=annualPreview([{month:'2026-01',total_earnings:100.11,deductions:10.11,net:90}], [
 {month:'2026-01',status:'Draft',included:1,preview:{total_earnings:999,deductions:0,net:999}},
 {month:'2026-02',status:'Draft',included:1,preview:{total_earnings:200.22,deductions:20.22,net:180,manual_entry_required:true}},
 {month:'2026-03',status:'Reviewed',included:0,preview:{total_earnings:300,deductions:0,net:300}},
 {month:'2025-01',status:'Reviewed',included:1,preview:{total_earnings:1000,deductions:0,net:1000}}
],'2026');
assert.equal(preview.selected.length,2);assert.equal(preview.sum('total_earnings'),300.33);assert.equal(preview.sum('deductions'),30.33);assert.equal(preview.sum('net'),270);assert.equal(preview.pending,1);assert.equal(preview.unpublished,1);
console.log('PASS HR annual preview totals, duplicate prevention, excluded employee/year and placeholder count');
