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
 const {LeaveBalances,leaveDateInZone,leaveOverlaps}=await vite.ssrLoadModule('/src/LeaveBalances.tsx');
 const boundary=new Date('2026-12-31T20:00:00Z');
 assert.equal(leaveDateInZone('Asia/Kolkata',boundary),'2027-01-01');
 assert.equal(leaveDateInZone('America/Los_Angeles',boundary),'2026-12-31');
 const row={start_date:'2026-01-03',end_date:'2026-01-08'};
 assert.equal(leaveOverlaps(row,'2026-01-04','2026-01-05'),true);
 assert.equal(leaveOverlaps(row,'2026-01-08','2026-01-08'),true);
 assert.equal(leaveOverlaps(row,'2026-01-09',''),false);
 assert.equal(leaveOverlaps(row,'','2026-01-02'),false);
 const expected=Number(leaveDateInZone('UTC').slice(0,4));
 const markup=renderToStaticMarkup(React.createElement(LeaveBalances,{zone:'UTC',active:[],requestYears:[2019,NaN,190,20000],api:()=>Promise.resolve([])}));
 for (const year of [expected-1,expected,expected+1]) assert.match(markup,new RegExp(`value="${year}"`));
 assert.match(markup,/value="2019"/);
 assert.doesNotMatch(markup,/value="(?:190|20000|NaN)"/);
 assert.match(markup,/My leave balances/);
 assert.match(markup,/Loading balances/);
 assert.match(markup,/current allowance for every year/);
 console.log('PASS calendar boundaries, overlap filters and rendered year selector');
} finally {await vite.close()}
