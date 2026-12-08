import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const web=fileURLToPath(new URL('../web',import.meta.url));
const req=createRequire(web+'/package.json');
const React=req('react');
const {renderToStaticMarkup}=req('react-dom/server');
const {createServer}=await import(web+'/node_modules/vite/dist/node/index.js');
const vite=await createServer({root:web,server:{middlewareMode:true,hmr:false},optimizeDeps:{noDiscovery:true,include:[]},appType:'custom'});
try{
 const {defaultServiceView,fieldsFor,sortServiceRows,sameView,viewOptions}=await vite.ssrLoadModule('/src/serviceViewOptions.ts');
 const {ServiceViewSettings}=await vite.ssrLoadModule('/src/ServiceViewSettings.tsx');
 const render=(props)=>renderToStaticMarkup(React.createElement(ServiceViewSettings,props));
 for(const module of Object.keys(viewOptions)){
  const defaults=defaultServiceView(module);
  assert.equal(defaults.filter,'');
  assert.equal(defaults.category,module==='vault'?'Employment':'');
  assert.ok(sameView(defaults,{...defaults}));
  const edit={...defaults,order:fieldsFor(module,true)[1].choices[1][0]};
  const output=render({title:module,isHR:true,onApply:()=>{},state:{module,saved:defaults,draft:edit}});
  for(const text of ['view settings','Save my defaults','Discard edits','Restore defaults','Default sort order'])assert.ok(output.includes(text),module+': '+text);
 }
 const manager=render({title:'Approval inbox',isHR:false,state:{module:'approvals',saved:defaultServiceView('approvals'),draft:defaultServiceView('approvals')}});
 assert.match(manager,/Attendance/);
 assert.doesNotMatch(manager,/Expense|Offboarding/);
 const unsafe=render({title:'Vault',state:{module:'vault',saved:null,draft:null,error:'Could not load settings.'}});
 assert.match(unsafe,/Reload settings/);
 assert.doesNotMatch(unsafe,/Save my defaults|disable scanning|disable encryption/i);
 const rows=[{name:'Kit 10'},{name:'Kit 2',date:'2027-01-01'},{name:'Kit 3',date:'2026-12-05'}];
 assert.deepEqual(sortServiceRows(rows,'name',{name:x=>x.name}).map(x=>x.name),['Kit 2','Kit 3','Kit 10']);
 assert.deepEqual(sortServiceRows(rows,'warranty',{date:x=>x.date}).map(x=>x.name),['Kit 3','Kit 2','Kit 10']);
 assert.deepEqual(sortServiceRows(rows,'newest',{date:x=>x.date}).map(x=>x.name),['Kit 2','Kit 3','Kit 10']);
 assert.equal(sortServiceRows(rows,'default',{}),rows);
 const sources=['App.tsx','AssetManagement.tsx','CatalogWorkspace.tsx','OperationsExtra.tsx'].map(p=>readFileSync(web+'/src/'+p,'utf8')).join('\n');
 for(const title of ['Asset management','Employee documents','Secure document vault','Approval inbox']){
  assert.ok(sources.includes('<ServiceViewSettings title="'+title+'"'),title);
 }
 assert.match(sources,/useServiceView\(kind,api\)/);
 assert.match(sources,/disabled=\{busy\|\|!file\|\|!enabled\}/);
 console.log('PASS settings form rendering for six pages, role-specific approval options, vault safety gates, filters and sorting');
}finally{await vite.close()}
