const assert=require('node:assert/strict');
const fs=require('node:fs'), path=require('node:path');
const {test}=require('node:test');
const ts=require('typescript');

function fromTs(file,requireModule=require){
 const input=fs.readFileSync(path.join(__dirname,'../src',file),'utf8');
 const js=ts.transpileModule(input,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.ReactJSX}}).outputText;
 const target={exports:{}};
 new Function('module','exports','require',js)(target,target.exports,requireModule);
 return target.exports;
}
test('shared API transport reports verified outage and recovery, not permissions failures',async()=>{
 const events=[];
 global.window={setTimeout,clearTimeout,dispatchEvent(event){events.push(event.type)}};
 global.sessionStorage={getItem(){return 'qa-current-session'}};
 const transport=fromTs('apiTransport.ts');
 let code=503;
 global.fetch=async()=>new Response(null,{status:code});
 const {hrmFetch,reportHrmConnectionLost,HRM_CONNECTION_LOST,HRM_CONNECTION_RESTORED,HRM_SESSION_EXPIRED}=transport;
 reportHrmConnectionLost(); // Browser offline, then the API remains down on retry.
 const auth={headers:{Authorization:'Bearer qa-current-session'}};
 assert.equal((await hrmFetch('/api/auth/me',auth)).status,503);
 await hrmFetch('/api/auth/me',auth);
 code=403;await hrmFetch('/api/auth/me',auth);
 assert.deepEqual(events,[HRM_CONNECTION_LOST]);
 code=200;await hrmFetch('/api/auth/me',auth);
 assert.deepEqual(events,[HRM_CONNECTION_LOST,HRM_CONNECTION_RESTORED]);
 code=401;
 await hrmFetch('/api/auth/me',{headers:{Authorization:'Bearer qa-previous-session'}});
 await hrmFetch('/api/auth/me',auth);
 await hrmFetch('/api/auth/me',auth);
 assert.deepEqual(events,[HRM_CONNECTION_LOST,HRM_CONNECTION_RESTORED,HRM_SESSION_EXPIRED]);
});
test('an inherited Request cancellation is not an API outage',async()=>{
 const events=[];
 global.window={setTimeout,clearTimeout,dispatchEvent(event){events.push(event.type)}};
 const controller=new AbortController();
 const request=new Request('http://sass-hrm-test.invalid/api/auth/me',{signal:controller.signal});
 global.fetch=async(_request,{signal})=>{if(signal.aborted)throw new DOMException('Aborted','AbortError');return new Response()};
 controller.abort();
 const {hrmFetch}=fromTs('apiTransport.ts');
 await assert.rejects(hrmFetch(request),{name:'AbortError'});
 assert.deepEqual(events,[]);
});
test('retired personal page settings no longer mount or write',()=>{
 assert.equal(fs.existsSync(path.join(__dirname,'../src/PageDisplaySettings.tsx')),false);
 assert.ok(!fs.readFileSync(path.join(__dirname,'../src/App.tsx'),'utf8').includes('PageDisplaySettings'));
});
