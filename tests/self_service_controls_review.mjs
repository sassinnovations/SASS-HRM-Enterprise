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
 const {SelfServiceHub}=await vite.ssrLoadModule('/src/SelfServiceHub.tsx');
 const html=renderToStaticMarkup(React.createElement(SelfServiceHub,{navigate(){}}));
 assert.match(html,/Export my CSV/);
 assert.match(html,/<button[^>]+disabled=""[^>]*>[^]*?Export filtered CSV/);
 assert.match(html,/Loading records/);
 assert.doesNotMatch(html,/No matching records/);
 assert.match(html,/My shortcuts/);
 console.log('PASS requests panel, dedicated export controls, and initial loading state');
} finally {await vite.close()}
