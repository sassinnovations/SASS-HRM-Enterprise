import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const web=fileURLToPath(new URL('../web',import.meta.url));
const req=createRequire(web+'/package.json');
const React=req('react');
const {renderToStaticMarkup}=req('react-dom/server');
const {createServer}=await import(web+'/node_modules/vite/dist/node/index.js');
const vite=await createServer({root:web,server:{middlewareMode:true,hmr:false},appType:'custom'});
try {
 const {EmployeeDirectoryTable}=await vite.ssrLoadModule('/src/App.tsx');
 const make=(n,id)=>({id,code:'SASS'+n,name:'Employee '+id,designation:'Analyst',department:'QA',location:'Hyderabad',work_mode:'Hybrid',join_date:''});
 const roster=[10,2,1,12,8,5,3,11,9,7,6,4].map((n,i)=>make(n,i+1));
 const render=(rows,onEdit)=>renderToStaticMarkup(React.createElement(EmployeeDirectoryTable,{rows,allCount:roster.length,onClearSearch(){},onEdit}));
 const employeeCodes=html=>Array.from(html.matchAll(/<td><span>(SASS\d+)<\/span><\/td>/g),m=>m[1]);
 const full=render(roster,()=>{});
 assert.match(full,/<tr><th aria-sort="ascending"><button[^>]*title="Sort by Employee code"[^>]*>Employee code/);
 assert.deepEqual(employeeCodes(full),Array.from({length:10},(_,i)=>'SASS'+(i+1)));
 for(const label of ['Name','Designation','Department','Location','Work mode','Joined'])assert.ok(full.includes('title="Sort by '+label+'"'));
 assert.match(full,/<th>Actions<\/th>/);
 assert.match(full,/of 12/);
 assert.equal(roster[0].code,'SASS10','sorting does not mutate API records');
 const filtered=render(roster.filter(r=>['SASS10','SASS2'].includes(r.code)));
 assert.deepEqual(employeeCodes(filtered),['SASS2','SASS10']);
 assert.match(filtered,/filtered from 12/);
 assert.doesNotMatch(filtered,/<th>Actions<\/th>/);
 console.log('PASS: Employee HRIS first column, ascending natural order before pagination, filtered order and existing edit permissions');
} finally {await vite.close()}
