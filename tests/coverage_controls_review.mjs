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
 const {LeaveCoveragePlanner,coverageToday,coverageDayReviews}=await vite.ssrLoadModule('/src/WorkforcePlanning.tsx');
 const edge=new Date('2026-12-31T20:00:00Z');
 assert.equal(coverageToday('Asia/Kolkata',edge),'2027-01-01');
 assert.equal(coverageToday('America/Los_Angeles',edge),'2026-12-31');
 const days=['01','02','03','04'].map((d,i)=>({day:'2026-12-'+d,coverage_warning:i===0||i===2}));
 const plan={starts_on:'2026-12-01',ends_on:'2026-12-03',parallel_backup_days:['2026-12-02'],backup_leave_days:['2026-12-03']};
 const reviews=coverageDayReviews(days,[plan]);
 assert.deepEqual(reviews.map(r=>r.warning),[true,true,true,false]);
 assert.deepEqual(reviews.map(r=>r.backupConflict),[false,true,true,false]);
 assert.equal(coverageDayReviews(days,[]).filter(r=>r.warning).length,2);
 const markup=renderToStaticMarkup(React.createElement(LeaveCoveragePlanner,{isHR:true,zone:'Asia/Kolkata'}));
 assert.match(markup,/aria-label="Jump to month"[^>]+min="2000-01"[^>]+max="2100-12"/);
 assert.match(markup,/Current month/);
 console.log('PASS coverage time zone, month controls and exact-day warning totals');
} finally {await vite.close()}
