import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
const web=fileURLToPath(new URL('../web',import.meta.url));
const req=createRequire(web+'/package.json'), React=req('react');
const {renderToStaticMarkup}=req('react-dom/server');
const {createServer}=await import(web+'/node_modules/vite/dist/node/index.js');
const vite=await createServer({root:web,server:{middlewareMode:true,hmr:false},optimizeDeps:{noDiscovery:true,include:[]},appType:'custom'});
try{
 const {DocumentRegisterFilters,DocumentRegisterEmpty,documentRegisterState,noDocumentFilters}=await vite.ssrLoadModule('/src/DocumentRegisterFilters.tsx');
 const {EmployeeDirectoryTable}=await vite.ssrLoadModule('/src/App.tsx');
 const render=(Component,props)=>renderToStaticMarkup(React.createElement(Component,props));
 for(const [hasLoaded,failed,total,visible,status] of [
  [false,false,0,0,'loading'],[false,true,0,0,'error'],[true,false,0,0,'empty'],
  [true,false,5,0,'no-matches'],[true,true,5,3,'ready'],[true,false,5,5,'ready']
 ])assert.equal(documentRegisterState({hasLoaded,failed,total,visible}),status);
 const empty=render(DocumentRegisterEmpty,{state:'empty'});
 assert.match(empty,/No documents registered/);
 assert.doesNotMatch(empty,/<table|Retry/);
 assert.match(render(DocumentRegisterEmpty,{state:'error',onRetry:()=>{}}),/role="alert".*Retry documents/);
 assert.match(render(DocumentRegisterEmpty,{state:'no-matches'}),/No matching documents/);
 const toolbar=render(DocumentRegisterFilters,{
  rows:[],filters:noDocumentFilters,onChange:()=>{},settings:React.createElement('details',null,React.createElement('summary',null,'View settings'))
 });
 assert.match(toolbar,/document-register-controls.*View settings.*Search documents.*Review status/);
 assert.doesNotMatch(toolbar,/Showing 0 of 0|<table/);
 const row={title:'QA contract',document_type:'Contract',status:'Verified',employee_name:'QA Person'};
 const filtered=render(DocumentRegisterFilters,{rows:[row],filters:{...noDocumentFilters,status:'Pending'},onChange:()=>{}});
 assert.match(filtered,/Showing 0 of 1/);
 const shared=render(EmployeeDirectoryTable,{rows:[],allCount:0,onClearSearch:()=>{}});
 assert.doesNotMatch(shared,/>0<|Clear search/);
 const src=readFileSync(web+'/src/App.tsx','utf8');
 assert.match(src,/showRecordCount=\{false\}/);
 assert.match(src,/className="button-pair document-register-actions"/);
 assert.match(src,/'projects','documents'\]\.includes\(page\)\&\&<div className="global-search"/);
 const css=readFileSync(web+'/src/document-register-layout.css','utf8');
 assert.match(css,/padding:14px clamp/);
 assert.match(css,/@media\(max-width:1150px\)[\s\S]*repeat\(2,minmax\(0,1fr\)\)/);
 assert.match(css,/@media\(max-width:600px\)[\s\S]*grid-template-columns:minmax\(0,1fr\)/);
 console.log('PASS document register layout, accessible states, empty-count suppression and responsive stylesheet contracts');
}finally{await vite.close()}
