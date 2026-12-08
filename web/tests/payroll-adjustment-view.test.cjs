const assert=require('node:assert/strict');
const fs=require('node:fs');const path=require('node:path');
let ts;try{ts=require('typescript')}catch{ts=require(require('node:child_process').execSync('npm root -g',{encoding:'utf8'}).trim()+'/typescript')}
const file=path.join(__dirname,'../src/payrollAdjustmentView.ts');const m={exports:{}};
new Function('module','exports',ts.transpileModule(fs.readFileSync(file,'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText)(m,m.exports);
const {adjustmentFor,payrollMonthDays}=m.exports;
const records=[{employee_id:1,month:'2026-10',bonus:5000,reimbursements:300,extra_deductions:100,days_worked:19,payable_days:22,tds_override:0,notes:'October adjustment',updated_at:'v1'},{employee_id:2,month:'2026-10',bonus:100,updated_at:'v2'},{employee_id:1,month:'2026-11',bonus:300,updated_at:'v3'}];
assert.equal(adjustmentFor(records,1,'2026-10').bonus,5000);
assert.equal(adjustmentFor(records,1,'2026-10').tds_override,0);
assert.equal(adjustmentFor(records,2,'2026-10').bonus,100);
assert.equal(adjustmentFor(records,2,'2026-10').notes,'');
assert.equal(adjustmentFor(records,1,'2026-11').expected_updated_at,'v3');
const blank=adjustmentFor(records,3,'2026-11');assert.equal(blank.bonus,0);assert.equal(blank.extra_deductions,0);assert.equal(blank.reimbursements,0);assert.equal(blank.notes,'');assert.equal(blank.expected_updated_at,'');assert.equal(blank.payable_days,30);
assert.equal(adjustmentFor(records,1,'2027-02').days_worked,28);
assert.equal(payrollMonthDays('2028-02'),29);assert.equal(payrollMonthDays('2026-10'),31);assert.equal(payrollMonthDays(''),0);assert.equal(payrollMonthDays('2026-13'),0);
console.log('PASS employee/month isolation, saved adjustment reload, version token, zero values, calendar days and leap years');
