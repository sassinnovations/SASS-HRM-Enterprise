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
 const {WorkspaceControl}=await vite.ssrLoadModule('/src/WorkspaceControl.tsx');
 const html=renderToStaticMarkup(React.createElement(WorkspaceControl,{mode:'inbox',isHR:false,navigate(){}}));
 assert.match(html,/Loading notifications/);
 assert.match(html,/Loading reminders/);
 assert.doesNotMatch(html,/No notifications in this view|No reminders in this view/);
 assert.match(html,/<button class="wc-outline" disabled="">.*?Mark all read/);
 assert.match(html,/disabled=""><[^>]*svg|Save inbox settings/);
 console.log('PASS inbox and reminder loading states and disabled initial mark-all action');
} finally {await vite.close()}
