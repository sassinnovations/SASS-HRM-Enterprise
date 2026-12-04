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
 const {DialogBox}=await vite.ssrLoadModule('/src/App.tsx');
 const f=await vite.ssrLoadModule('/src/documentAttachment.ts');
 const dialog={title:'Register document',path:'/documents',fields:[{label:'Employee',key:'employee_id',type:'select'}],documentAttachment:true};
 const render=(props)=>renderToStaticMarkup(React.createElement(DialogBox,{dialog,submit:async()=>{},close:()=>{},busy:false,...props}));
 const html=render({});
 assert.match(html,/for="document-attachment">Document file.*type="file".*accept="\.pdf,\.docx,\.xlsx/);
 assert.match(html,/One file up to 5 MB/);
 assert.doesNotMatch(html,/<input[^>]*type="file"[^>]*required/);
 assert.match(render({busy:true}),/<input[^>]*type="file"[^>]*disabled/);
 assert.doesNotMatch(render({dialog:{...dialog,documentAttachment:false}}),/type="file"/);
 assert.equal(f.documentFileError({name:'Support.PDF',size:f.DOCUMENT_FILE_MAX_BYTES}),'');
 assert.match(f.documentFileError({name:'Support.PDF',size:f.DOCUMENT_FILE_MAX_BYTES+1}),/5 MB/);
 assert.match(f.documentFileError({name:'Screen.png',size:0}),/1 byte/);
 assert.match(f.documentFileError({name:'Script.exe',size:40}),/Choose a PDF/);
 const app=readFileSync(web+'/src/App.tsx','utf8');
 assert.match(app,/onClick=\{registerDocument\}/);
 assert.match(app,/if\(pendingFile instanceof File\).*encodeDocumentFile\(pendingFile\).*if\(!current\(\)\)return/s);
 assert.match(app,/\/documents\/\$\{entry\.id\}\/attachment\/download/);
 console.log('PASS: registration file picker renders, size/type hints and validation, protected download wiring');
}finally{
 await vite.close();
}
