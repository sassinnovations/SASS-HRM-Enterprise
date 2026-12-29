import {INBOX_CHANGED_EVENT,isInboxPreferenceSnapshot,isInboxSnapshot} from './inboxRefresh';
import {ActionShortcuts} from './ActionShortcuts';
import {hrmFetch} from './apiTransport';
import {useRefreshData} from './useRefreshData';
import {useModuleSettings,displaySettingNumber,parseSettingNumber} from './useModuleSettings';
import {useCallback, useEffect, useRef, useState} from 'react';
import {Bell, CheckCheck, Archive, RotateCcw, ShieldCheck, SlidersHorizontal, AlertCircle, Save, ArrowRight, Search} from 'lucide-react';
import {InboxReminders,reminderViews,type ReminderView} from './InboxReminders';
import './workspace-control.css';

type Mode='workcenter'|'inbox'|'workflowsettings';
type Alert={id:number;leave_request_id?:number|null;leave_status?:string|null;title:string;body:string;is_read:number;is_archived:number;created_at:string};
type Settings={helpdesk_target_days:number;task_warning_days:number;onboarding_warning_days:number;organization_notice:string;updated_at:string};
type Summary={scope:'organization'|'personal';tasks:{active:number;overdue:number};onboarding:{pending:number;overdue:number};helpdesk:{open:number;high_priority:number};settings:Settings};
type BulkAction='read'|'unread'|'archive'|'restore';
const bulkLabels:Record<BulkAction,string>={read:'Mark read',unread:'Mark unread',archive:'Archive',restore:'Restore'};
const bulkButtons:Record<BulkAction,string>={read:'Mark selected read',unread:'Mark selected unread',archive:'Archive selected',restore:'Restore selected'};
const bulkPast:Record<BulkAction,string>={read:'marked read',unread:'marked unread',archive:'archived',restore:'restored'};
type InboxSettings={unread_only:boolean;compact_view:boolean;notification_order:'newest'|'oldest';notification_page_size:10|25|50;reminder_view:ReminderView};
const inboxDefaults:InboxSettings={unread_only:false,compact_view:false,notification_order:'newest',notification_page_size:25,reminder_view:'open'};
const inboxSettingsPath='/workspace/inbox/settings';
const defaults:Settings={helpdesk_target_days:3,task_warning_days:2,onboarding_warning_days:3,organization_notice:'',updated_at:''};
const API=(import.meta.env.VITE_API_URL||'').replace(/\/$/,'')+'/api';
class WorkspaceApiError extends Error {constructor(message:string,readonly status:number){super(message)}}
async function api<T>(path:string,method='GET',body?:unknown):Promise<T>{
 const token=sessionStorage.getItem('sass_token');
 const response=await hrmFetch(API+path,{method,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`}:{})},...(body===undefined?{}:{body:JSON.stringify(body)})});
 let result:any=null;try{result=await response.json()}catch{}
 if(!response.ok)throw new WorkspaceApiError(typeof result?.detail==='string'?result.detail:`Request failed (${response.status})`,response.status);
 return result as T;
}
const workflowFields=[
 {key:'helpdesk_target_days',label:'Helpdesk response target (days)',min:1},
 {key:'task_warning_days',label:'Task warning window (days)',min:0},
 {key:'onboarding_warning_days',label:'Onboarding warning window (days)',min:0},
] as const;
const {updated_at:_initialTimestamp,...workflowDefaults}=defaults;
type WorkflowValues=typeof workflowDefaults;
async function workflowRequest(method='GET',body?:WorkflowValues){
 const {updated_at,...settings}=await api<Settings>('/workspace/settings',method,body);
 return {settings,updated_at:updated_at||null,source:updated_at?'organization':'defaults'};
}
const dateFmt=(v:string)=>{const d=new Date(v);return Number.isNaN(d.valueOf())?v:d.toLocaleString('en-IN',{day:'2-digit',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'})};
function Metric({label,value,sub}:{label:string;value:number;sub:string}){return <div className="wc-metric"><span>{label}</span><strong>{value}</strong><small>{sub}</small></div>}
export function WorkspaceControl({mode,isHR,navigate,onInboxChanged,leaveActions}:{leaveActions?:(item:Alert,disabled:boolean)=>React.ReactNode;mode:Mode;isHR:boolean;navigate:(page:string)=>void;onInboxChanged?:()=>void}){
 const [summary,setSummary]=useState<Summary|null>(null);
 const workflow=useModuleSettings({
  enabled:mode==='workflowsettings'&&isHR,canSave:isHR,defaults:workflowDefaults,
  read:()=>workflowRequest(),write:body=>workflowRequest('PUT',body),
  validate:form=>workflowFields.every(({key,min})=>Number.isInteger(form[key])&&form[key]>=min&&form[key]<=30)&&form.organization_notice.length<=280,
  success:'Organization workflow settings saved.'
 });
 const workflowDisabled=!workflow.saved||workflow.loading||workflow.saving;
 const [matches,setMatches]=useState<Alert[]>([]);
 const [loadedView,setLoadedView]=useState('');
 const [unreadCount,setUnreadCount]=useState(0);
 const [filter,setFilter]=useState<'all'|'unread'|'archived'>('all');
 const [inboxSettings,setInboxSettings]=useState(inboxDefaults);
 const [inboxDraft,setInboxDraft]=useState(inboxDefaults);
 const [inboxLoad,setInboxLoad]=useState<'loading'|'ready'|'failed'>('loading');
 const [inboxSettingsError,setInboxSettingsError]=useState('');
 const [loadAttempt,setLoadAttempt]=useState(0);
 const [settingsConflict,setSettingsConflict]=useState(false);
 const viewTouched=useRef(false);
 const savingLock=useRef(false);
 const requestInFlight=useRef(0);
 const touchView=()=>{viewTouched.current=true};
 const [searchInput,setSearchInput]=useState('');
 const [search,setSearch]=useState('');
 const [order,setOrder]=useState<'newest'|'oldest'>('newest');
 const [page,setPage]=useState(0);
 const [hasMore,setHasMore]=useState(false);
 const [bulkMode,setBulkMode]=useState(false);
 const [selected,setSelected]=useState<number[]>([]);
 const [pendingBulk,setPendingBulk]=useState<BulkAction|null>(null);
 const [loading,setLoading]=useState(false);const [saving,setSaving]=useState(false);
 const [error,setError]=useState('');const [notice,setNotice]=useState('');
 const requestNumber=useRef(0);
 const clearSelection=()=>{setSelected([]);setPendingBulk(null)};
 const size=inboxSettings.notification_page_size;
 const viewKey=new URLSearchParams({filter,limit:String(size),offset:String(page*size),q:search,order}).toString();
 const viewReady=loadedView===viewKey;
 const alerts=viewReady?matches:[];
 const canAct=viewReady&&!loading&&!error;
 const fetchAll=useCallback(async(background=false)=>{
  if(mode==='workflowsettings'||(background&&(savingLock.current||requestInFlight.current)))return;
  const request=++requestNumber.current;requestInFlight.current=request;
  setLoading(true);setError('');
  try{
   if(mode==='inbox'){
    const inbox=await api<{items:Alert[];unread_count:number;has_more:boolean}>(`/workspace/inbox?${viewKey}`);
    if(request!==requestNumber.current)return;
    if(!isInboxSnapshot(inbox,true))throw new Error('The notification service returned an invalid result. Try again after checking the API connection.');
    if(inbox.items.length===0&&page>0){setSelected([]);setPendingBulk(null);setPage(page-1);return}
    setMatches(inbox.items);setLoadedView(viewKey);setUnreadCount(inbox.unread_count);setHasMore(inbox.has_more);
   }else{
    const data=await api<Summary>('/workspace/overview');if(request===requestNumber.current){setSummary(data)}
   }
  }catch(e){if(request===requestNumber.current)setError((e as Error).message)}finally{if(requestInFlight.current===request)requestInFlight.current=0;if(request===requestNumber.current)setLoading(false)}
 },[mode,page,viewKey]);
 useEffect(()=>{void fetchAll();return()=>{requestNumber.current++}},[fetchAll]);
 useRefreshData(fetchAll);
 useEffect(()=>{
  if(mode!=='inbox')return;
  const refreshInbox=()=>{if(!bulkMode)void fetchAll(true)};
  window.addEventListener(INBOX_CHANGED_EVENT,refreshInbox);
  return()=>window.removeEventListener(INBOX_CHANGED_EVENT,refreshInbox);
 },[mode,bulkMode,fetchAll]);
 const visibleSelection=selected.filter(id=>alerts.some(item=>item.id===id));
 useEffect(()=>{
  if(mode!=='inbox')return;
  let active=true;
  setInboxLoad('loading');setInboxSettingsError('');
  void api<InboxSettings>(inboxSettingsPath).then(saved=>{
   if(!active)return;
   if(!isInboxPreferenceSnapshot(saved))throw new Error('Unexpected inbox settings response');
   const useSavedView=loadAttempt===0&&!viewTouched.current;
   const sizeChanged=inboxSettings.notification_page_size!==saved.notification_page_size;
   setInboxSettings(saved);setInboxDraft(saved);setSettingsConflict(false);
   if(useSavedView){setFilter(saved.unread_only?'unread':'all');setOrder(saved.notification_order)}
   if(useSavedView||sizeChanged){setPage(0);setSelected([]);setPendingBulk(null)}
   setInboxLoad('ready');
  }).catch(()=>{
   if(!active)return;
   setInboxSettingsError('Saved inbox settings could not be loaded. You can still use the inbox.');
   setInboxLoad('failed');
  });
  return()=>{active=false};
 },[mode,loadAttempt]);
 const run=async(callback:()=>Promise<unknown>,message:string|(()=>string),systemNotificationChanged=false)=>{
  if(savingLock.current)return;
  savingLock.current=true;const token=sessionStorage.getItem('sass_token');
  setSaving(true);setError('');setNotice('');
  try{await callback();if(token!==sessionStorage.getItem('sass_token'))return;if(systemNotificationChanged){clearSelection();onInboxChanged?.()}setNotice(typeof message==='string'?message:message());await fetchAll()}
  catch(e){setError((e as Error).message)}finally{savingLock.current=false;setSaving(false)}
 };
 const confirmBulk=()=>{
  if(!pendingBulk||saving||!canAct||!visibleSelection.length||visibleSelection.length!==selected.length)return;
  const action=pendingBulk;
  let updated=0;
  return run(async()=>{
   const result=await api<{selected:number;updated:number}>('/workspace/inbox/bulk','POST',{action,notification_ids:visibleSelection});
   updated=result.updated;
  },()=>`${updated} of ${visibleSelection.length} selected notifications ${bulkPast[action]}.`,true);
 };
 const saveInboxSettings=async(reset=false)=>{
  if(savingLock.current||settingsConflict||inboxLoad!=='ready')return;
  savingLock.current=true;
  setSaving(true);setInboxSettingsError('');setNotice('');
  try{
   const saved=await api<InboxSettings>(inboxSettingsPath,reset?'DELETE':'PUT',reset?{expected:inboxSettings}:{...inboxDraft,expected:inboxSettings});
   if(!isInboxPreferenceSnapshot(saved))throw new Error('The inbox settings response was invalid. Reload settings before applying another change.');
   setInboxSettings(saved);setInboxDraft(saved);
   if(reset||(filter!=='archived'&&saved.unread_only!==inboxSettings.unread_only))setFilter(saved.unread_only?'unread':'all');
   if(reset||saved.notification_order!==inboxSettings.notification_order)setOrder(saved.notification_order);
   if(reset||saved.unread_only!==inboxSettings.unread_only||saved.notification_order!==inboxSettings.notification_order||saved.notification_page_size!==inboxSettings.notification_page_size){setPage(0);clearSelection()}
   setNotice(reset?'Inbox settings reset.':'Inbox settings saved.');
  }catch(e){if(e instanceof WorkspaceApiError&&e.status===409)setSettingsConflict(true);setInboxSettingsError((e as Error).message)}finally{savingLock.current=false;setSaving(false)}
 };
 const inboxDraftChanged=(Object.keys(inboxDefaults) as (keyof InboxSettings)[]).some(key=>inboxSettings[key]!==inboxDraft[key]);
 const heading=mode==='inbox'?'Notification inbox':mode==='workflowsettings'?'Workflow settings':'My action center';
 const subtitle=mode==='inbox'?'Manage important HR updates in your own account.':mode==='workflowsettings'?'Organization-wide guidance and response target settings, restricted to HR administrators.':'A focused summary of HR tasks, onboarding and service cases in your permitted view.';
 return <section className="wc-page" aria-busy={loading}>
  <div className="wc-header"><div><span className="wc-eyebrow">SASS HRM / WORKSPACE OPERATIONS</span><h1>{heading}</h1><p>{subtitle}</p></div></div>
  {error&&<div role="alert" className="wc-error"><AlertCircle size={17}/>{error}{mode==='inbox'&&<button className="wc-outline" type="button" disabled={loading||saving} onClick={()=>void fetchAll()}>Retry notifications</button>}</div>}
  {notice&&<div role="status" className="wc-success"><CheckCheck size={17}/>{notice}</div>}
  {mode==='workcenter'&&<>
   {summary?.settings.organization_notice&&<div className="wc-announcement"><Bell size={19}/><span>{summary.settings.organization_notice}</span></div>}
   <div className="wc-metrics"><Metric label="Active HR tasks" value={summary?.tasks.active??0} sub={`${summary?.tasks.overdue??0} past due`}/><Metric label="Onboarding pending" value={summary?.onboarding.pending??0} sub={`${summary?.onboarding.overdue??0} past due`}/><Metric label="Open helpdesk cases" value={summary?.helpdesk.open??0} sub={`${summary?.helpdesk.high_priority??0} high priority`}/></div>
   <div className="wc-columns"><ActionShortcuts api={api} navigate={navigate}/><div className="wc-panel"><h3>Response guidance</h3><p>Current organizational targets for the workforce.</p><div className="wc-detail"><span>Helpdesk response target</span><strong>{summary?.settings.helpdesk_target_days??3} days</strong></div><div className="wc-detail"><span>Task warning window</span><strong>{summary?.settings.task_warning_days??2} days</strong></div><div className="wc-detail"><span>Onboarding warning window</span><strong>{summary?.settings.onboarding_warning_days??3} days</strong></div><p className="wc-help">These settings guide the Workflow reminders view. They do not automatically send reminders, approve requests or escalate cases.</p>{isHR&&<button className="wc-primary" onClick={()=>navigate('workflowsettings')}><SlidersHorizontal size={15}/> Configure workflow settings</button>}</div></div>
  </>}
  {mode==='inbox'&&<>
    <div className="wc-panel">
     <h3>HR notifications</h3><p>Review in-app updates from HRM. Read, archive, or restore them without altering the original messages.</p>
     <button type="button" className="wc-outline" disabled={saving||loading} onClick={()=>void fetchAll()}>Refresh notifications</button>
     <div className="wc-toolbar"><div className="wc-tabs" aria-label="Notification views">{(['all','unread','archived'] as const).map(kind=><button key={kind} className={filter===kind?'active':''} aria-pressed={filter===kind} disabled={saving} onClick={()=>{touchView();setFilter(kind);setPage(0);clearSelection()}}>{kind==='all'?'All':kind==='unread'?'Unread':'Archived'}</button>)}</div>
     <span className="wc-unread">{unreadCount} unread</span><button className="wc-outline" disabled={!canAct||saving||bulkMode||unreadCount===0} onClick={()=>run(()=>api('/workspace/inbox/read-all','POST'),'All active notifications marked read.',true)}><CheckCheck size={16}/> Mark all read</button></div>
     <details className="wc-inbox-settings"><summary>Inbox settings</summary><p>Choose how your inbox opens. Preferences are saved to your account.</p>
      {inboxSettingsError&&<div className="wc-error" role="alert">{inboxSettingsError}</div>}
      {settingsConflict&&<button type="button" className="wc-outline" disabled={saving} onClick={()=>setLoadAttempt(v=>v+1)}>Discard draft and load saved settings</button>}
      {!settingsConflict&&inboxLoad==='failed'&&<button type="button" className="wc-outline" onClick={()=>setLoadAttempt(v=>v+1)}>Retry loading settings</button>}
      <form className="wc-display-settings" onSubmit={e=>{e.preventDefault();void saveInboxSettings()}}>
       <div className="wc-pref-row"><label><input type="checkbox" checked={inboxDraft.unread_only} onChange={e=>setInboxDraft({...inboxDraft,unread_only:e.target.checked})} disabled={saving||settingsConflict||inboxLoad!=='ready'}/> Default to unread-only inbox</label><label><input type="checkbox" checked={inboxDraft.compact_view} onChange={e=>setInboxDraft({...inboxDraft,compact_view:e.target.checked})} disabled={saving||settingsConflict||inboxLoad!=='ready'}/> Compact inbox view</label></div>
       <div className="wc-inbox-search">
        <label className="wc-field">Default notification sort<select disabled={saving||settingsConflict||inboxLoad!=='ready'} value={inboxDraft.notification_order} onChange={e=>setInboxDraft({...inboxDraft,notification_order:e.target.value==='oldest'?'oldest':'newest'})}><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></label>
        <label className="wc-field">Notifications per page<select disabled={saving||settingsConflict||inboxLoad!=='ready'} value={inboxDraft.notification_page_size} onChange={e=>setInboxDraft({...inboxDraft,notification_page_size:Number(e.target.value) as InboxSettings['notification_page_size']})}>{[10,25,50].map(size=><option key={size} value={size}>{size}</option>)}</select></label>
        <label className="wc-field">Default reminder view<select disabled={saving||settingsConflict||inboxLoad!=='ready'} value={inboxDraft.reminder_view} onChange={e=>setInboxDraft({...inboxDraft,reminder_view:e.target.value as ReminderView})}>{Object.entries(reminderViews).map(([id,label])=><option key={id} value={id}>{label}</option>)}</select></label>
       </div>
       <div className="wc-alert-actions"><button type="submit" className="wc-primary" disabled={saving||settingsConflict||inboxLoad!=='ready'||!inboxDraftChanged}><Save size={15}/> Save inbox settings</button><button type="button" className="wc-outline" disabled={saving||settingsConflict||inboxLoad!=='ready'} onClick={()=>void saveInboxSettings(true)}>Reset inbox settings</button></div>
      </form>
     </details>
     <form className="wc-inbox-search" onSubmit={e=>{e.preventDefault();touchView();setSearch(searchInput.trim());setPage(0);clearSelection()}}>
      <label className="wc-field">Find a notification<input type="search" maxLength={100} placeholder="Search title or message" value={searchInput} disabled={saving} onChange={e=>setSearchInput(e.target.value)}/></label>
      <button className="wc-outline" type="submit" disabled={saving}><Search size={15}/> Search</button>
      {(search||searchInput)&&<button className="wc-outline" type="button" disabled={saving} onClick={()=>{touchView();setSearch('');setSearchInput('');setPage(0);clearSelection()}}>Clear search</button>}
      <label className="wc-field">Sort by<select aria-label="Sort by" value={order} disabled={saving} onChange={e=>{touchView();setOrder(e.target.value==='oldest'?'oldest':'newest');setPage(0);clearSelection()}}><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></label>
     </form>
     <div className="wc-toolbar wc-bulk-bar">
      <button type="button" className="wc-outline" aria-pressed={bulkMode} disabled={saving||(!alerts.length&&!bulkMode)} onClick={()=>{setBulkMode(!bulkMode);clearSelection()}}>{bulkMode?'Exit selection':'Select notifications'}</button>
      {bulkMode&&<>
       <span role="status">{visibleSelection.length} selected on this page</span>
       {!pendingBulk&&<>
        <button type="button" className="wc-outline" disabled={saving||!canAct||!alerts.length||visibleSelection.length===alerts.length} onClick={()=>setSelected(alerts.map(item=>item.id))}>Select this page</button>
        <button type="button" className="wc-outline" disabled={saving||!selected.length} onClick={clearSelection}>Clear selection</button>
        {(filter==='archived'?['restore'] as const:['read','unread','archive'] as const).map(action=><button key={action} type="button" className="wc-outline" disabled={saving||!canAct||!visibleSelection.length} onClick={()=>{setSelected(visibleSelection);setPendingBulk(action)}}>{bulkButtons[action]}</button>)}
       </>}
       {pendingBulk&&<div className="wc-bulk-confirm" role="group" aria-label="Confirm bulk notification action">
        <strong>{pendingBulk==='read'||pendingBulk==='unread'?'Mark':bulkLabels[pendingBulk]} {selected.length} selected {selected.length===1?'notification':'notifications'}{pendingBulk==='read'||pendingBulk==='unread'?' as '+pendingBulk:''}?</strong>
        {visibleSelection.length!==selected.length&&<span>The page changed. Cancel and select again.</span>}
        <button type="button" className="wc-primary" disabled={saving||!canAct||!visibleSelection.length||visibleSelection.length!==selected.length} onClick={()=>void confirmBulk()}>Confirm {bulkLabels[pendingBulk].toLowerCase()}</button>
        <button type="button" className="wc-outline" disabled={saving} onClick={()=>setPendingBulk(null)}>Cancel bulk action</button>
       </div>}
      </>}
     </div>
     <div className={`wc-alerts ${inboxSettings.compact_view?'compact':''}`}>{alerts.length?alerts.map(item=><article key={item.id} className={`wc-alert ${item.is_read?'read':''} ${selected.includes(item.id)?'wc-alert-selected':''}`}><span className="wc-alert-icon">{bulkMode?<input className="wc-alert-checkbox" type="checkbox" aria-label={`Select notification: ${item.title}`} checked={selected.includes(item.id)} disabled={saving||!canAct||!!pendingBulk} onChange={e=>setSelected(e.target.checked?[...visibleSelection,item.id]:visibleSelection.filter(id=>id!==item.id))}/>:<Bell size={17} aria-hidden/>}</span><div><strong>{item.title}</strong><p>{item.body}</p><small>{item.is_read?'Read':'Unread'} · {dateFmt(item.created_at)}</small></div>
      {!bulkMode&&<div className="wc-alert-actions">{leaveActions?.(item,saving||!canAct)}{!item.is_archived&&<button className="wc-outline" disabled={saving||!canAct} onClick={()=>run(()=>item.is_read?api(`/workspace/inbox/${item.id}/unread`,'POST'):api(`/notifications/${item.id}/read`,'PATCH'),item.is_read?'Notification marked as unread.':'Notification marked as read.',true)}>{item.is_read?'Mark unread':'Mark read'}</button>}
      <button className="wc-outline" disabled={saving||!canAct} onClick={()=>run(()=>api(`/workspace/inbox/${item.id}/${item.is_archived?'restore':'archive'}`,'POST'),item.is_archived?'Notification restored.':'Notification archived.',true)}>{item.is_archived?<RotateCcw size={15}/>:<Archive size={15}/>} {item.is_archived?'Restore':'Archive'}</button></div>}</article>):<div className="wc-empty">{error?'Notifications could not be loaded.':loading||!viewReady?'Loading notifications…':search?'No notifications match your search.':'No notifications in this view.'}</div>}</div>
     {(page>0||(viewReady&&hasMore))&&<div className="wc-alert-actions wc-pagination"><button className="wc-outline" disabled={saving||!canAct||page===0} onClick={()=>{touchView();setPage(page-1);clearSelection()}}>Previous notifications</button><small>Page {page+1}</small><button className="wc-outline" disabled={saving||!canAct||!hasMore} onClick={()=>{touchView();setPage(page+1);clearSelection()}}>Next notifications</button></div>}
    </div>
    <InboxReminders api={api} initialView={inboxSettings.reminder_view}/>
  </>}
  {mode==='workflowsettings'&&isHR&&<div className="wc-columns settings">
   <form className="wc-panel" onSubmit={e=>{e.preventDefault();void workflow.submit()}}>
    <h3>Operational configuration</h3><p>Set which deadlines appear as upcoming in Workflow reminders. Reminders are sent only when an administrator confirms sending.</p>
    {workflow.loading&&<p role="status">Loading saved settings…</p>}
    {workflow.error&&<p role="alert" className="wc-error">{workflow.error}</p>}
    {workflow.notice&&<p role="status" className="wc-success">{workflow.notice}</p>}
    {workflow.conflicts.length>0&&<p role="alert" className="wc-error">These settings changed while you were editing. Discard your draft to load the latest values, then apply your changes again.</p>}
    {workflowFields.map(({key,label,min})=><label className="wc-field" key={key}>{label}<input disabled={workflowDisabled} type="number" min={min} max={30} step={1} required value={displaySettingNumber(workflow.form[key])} onChange={e=>workflow.setField(key,parseSettingNumber(e.target.value))}/></label>)}
    <label className="wc-field">Organization notice (optional, up to 280 characters)<textarea rows={3} maxLength={280} disabled={workflowDisabled} value={workflow.form.organization_notice} onChange={e=>workflow.setField('organization_notice',e.target.value)} placeholder="Operational notice shown in the Action Center"/></label>
    <div className="wc-alert-actions"><button type="button" className="wc-outline" disabled={workflowDisabled||!workflow.dirty} onClick={workflow.discard}>Discard changes</button><button type="submit" className="wc-primary" disabled={workflowDisabled||!workflow.dirty||workflow.invalid||workflow.blocked||!!workflow.conflicts.length}><Save size={15}/>{workflow.saving?'Saving…':'Save settings'}</button></div>
   </form><div className="wc-panel"><h3>Administrative safeguards</h3><div className="wc-safety"><ShieldCheck size={20}/><span>Only active HR administrators can save workspace settings. Edits appear in the audit trail.</span></div><div className="wc-detail"><span>Last updated</span><strong>{workflow.saved?.updated_at?dateFmt(workflow.saved.updated_at):'Not configured yet'}</strong></div><p className="wc-help">For changes to JWT accounts, payroll, employee access, organization identity or leave policy, continue using their dedicated administration screens.</p><div className="wc-actions"><button type="button" onClick={()=>navigate('accounts')}>Account administration <ArrowRight size={16}/></button><button type="button" onClick={()=>navigate('orgsettings')}>Organization settings <ArrowRight size={16}/></button><button type="button" onClick={()=>navigate('audit')}>Audit trail <ArrowRight size={16}/></button></div></div></div>}
  {mode==='workflowsettings'&&!isHR&&<div className="wc-error">Administrator access required.</div>}
 </section>
}
