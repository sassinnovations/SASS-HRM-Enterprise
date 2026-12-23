const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const ts=require('typescript');
const root=path.join(__dirname,'../src');
const source=fs.readFileSync(path.join(root,'inboxRefresh.ts'),'utf8');
const js=ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText;
const target={exports:{}};
new Function('module','exports',js)(target,target.exports);
const {isInboxSnapshot,isInboxPreferenceSnapshot,INBOX_REFRESH_INTERVAL_MS}=target.exports;
test('notification payload validator distinguishes empty from broken or malformed data',()=>{
 const item={id:1,title:'Synthetic notification',body:'Example',created_at:'2026-01-01',is_read:0,is_archived:0};
 assert(isInboxSnapshot({items:[],unread_count:0,has_more:false},true));
 assert(isInboxSnapshot({items:[item],unread_count:1,has_more:true},true));
 for(const payload of [null,[],{items:[],unread_count:-1,has_more:false},{items:[{}],unread_count:0,has_more:false},
  {items:[item],unread_count:1},{items:[{...item,is_read:'0'}],unread_count:1,has_more:false}]){
  assert.equal(isInboxSnapshot(payload,true),false);
 }
 const prefs={unread_only:false,compact_view:false,notification_order:'newest',notification_page_size:25,reminder_view:'open'};
 assert(isInboxPreferenceSnapshot(prefs));
 assert(!isInboxPreferenceSnapshot({unread_only:false,compact_view:false}));
 assert(!isInboxPreferenceSnapshot({...prefs,notification_page_size:0}));
 assert.equal(INBOX_REFRESH_INTERVAL_MS,30000);
});
test('in-app inbox and bell refresh are separate from preferences and publish requires opt-in',()=>{
 const app=fs.readFileSync(path.join(root,'App.tsx'),'utf8');
 const panel=fs.readFileSync(path.join(root,'WorkspaceControl.tsx'),'utf8');
 const org=fs.readFileSync(path.join(root,'OrganizationWorkspace.tsx'),'utf8');
 assert.match(app,/setInterval\(refreshVisible,INBOX_REFRESH_INTERVAL_MS\)/);
 assert.match(app,/visibilityState==='hidden'/);
 assert.match(app,/if\(!notificationsOpen\)void refreshInboxBell\(\)/);
 assert.match(app,/bellState==='failed'/);
 assert.doesNotMatch(panel,/prefsReady/);
 assert.match(panel,/isInboxSnapshot\(inbox,true\)/);
 assert.match(panel,/INBOX_CHANGED_EVENT/);
 assert.match(org,/if\(notify\)payload\.notify_in_app=true/);
 assert.match(org,/checked=\{\!\!edit\.notifyInApp\}/);
});
