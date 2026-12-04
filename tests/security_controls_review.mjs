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
 const {AccountSecurityCenter}=await vite.ssrLoadModule('/src/AccountSecurityCenter.tsx');
 const render=mode=>renderToStaticMarkup(React.createElement(AccountSecurityCenter,{mode,navigate(){},onRevoke(){}}));
 const mine=render('me');
 assert.match(mine,/This session expires/);
 assert.match(mine,/Sign out all sessions/);
 assert.match(mine,/Loading sign-ins/);
 assert.doesNotMatch(mine,/No login activity has been recorded yet/);
 const admin=render('admin');
 assert.match(admin,/Loading accounts/);
 assert.doesNotMatch(admin,/This session expires|Sign out all sessions|No matching accounts/);
 console.log('PASS owner-only session information and separate loading states');
} finally {await vite.close()}
