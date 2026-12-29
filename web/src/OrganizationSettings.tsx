import {TimezonePicker} from './TimezonePicker';
import webPackage from '../package.json';
import {hrmFetch} from './apiTransport';
import {useRefreshData} from './useRefreshData';
import {useModuleSettings,displaySettingNumber,parseSettingNumber} from './useModuleSettings';
import {useEffect, useRef, useState} from 'react';
import {ArrowRight, Building2, CheckCircle2, ClipboardCheck, MapPin, Plus, Trash2, Save, Settings2, ShieldCheck, UsersRound, X} from 'lucide-react';
import './organization-settings.css';

type Profile={name:string;legal_name:string;country:string;timezone:string;contact_email:string;website:string};
type Preferences={currency:'INR'|'USD'|'GBP'|'EUR'|'AED'|'CAD'|'AUD';date_format:'DD/MM/YYYY'|'MM/DD/YYYY'|'YYYY-MM-DD';week_start:'Monday'|'Sunday'|'Saturday';fiscal_year_start_month:number;hours_per_day:number};
type Office={id?:number;code:string;name:string;city:string;country:string;address:string;timezone:string;is_active:boolean;employee_count?:number;remote_employee_count?:number;unresolved_city_count?:number};
type Check={key:string;label:string;ready:boolean;hint:string};
type Setup={checks:Check[];completed:number;total:number;database_engine:string;backend_version?:string};
const defaultProfile:Profile={name:'',legal_name:'',country:'India',timezone:'Asia/Kolkata',contact_email:'',website:''};
function officeAssignmentLabel(office:Office){
 const count=office.employee_count;
 if(count==null)return 'Assignment count unavailable';
 const remote=office.remote_employee_count;
 return `${count} employee${count===1?'':'s'} assigned${remote?` (${remote} remote)`:''}`;
}
const defaultOffice:Office={code:'',name:'',city:'',country:'India',address:'',timezone:'Asia/Kolkata',is_active:true};
const API=(import.meta.env.VITE_API_URL||'').replace(/\/$/,'')+'/api';
async function request<T>(path:string,method='GET',data?:unknown):Promise<T>{
 const token=sessionStorage.getItem('sass_token');
 const res=await hrmFetch(API+path,{method,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`}:{})},...(data===undefined?{}:{body:JSON.stringify(data)})});
 let body:any;try{body=await res.json()}catch{body={}}
 if(!res.ok)throw new Error(typeof body.detail==='string'?body.detail:body.detail?.message||`API returned ${res.status}`);
 return body as T;
}
type StoredProfile=Profile&{updated_at:string|null};
export function validCompanyProfile(p:Profile){
 return [[p.name,120],[p.legal_name,180],[p.country,80]].every(([value,max])=>typeof value==='string'&&
  value.trim().length>=2&&value.trim().length<=Number(max))&&
  p.contact_email.trim().length>=6&&p.contact_email.trim().length<=180&&/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(p.contact_email.trim())&&
  (!p.website.trim()||(/^https:\/\/[^\s]+\.[^\s]+$/.test(p.website.trim())&&p.website.trim().length<=250))&&
  p.timezone.length>=3&&p.timezone.length<=80;
}
export function officeMatches(o:Office,query:string,status:string){
 const text=[o.code,o.name,o.city,o.country,o.address,o.timezone].join(' ').toLocaleLowerCase();
 return (status==='all'||(status==='active'&&o.is_active)||(status==='inactive'&&!o.is_active))&&
  query.trim().toLocaleLowerCase().split(/\s+/).every(term=>text.includes(term));
}
function profileSnapshot(p:StoredProfile|null){
 if(!p)return {settings:defaultProfile,updated_at:null,source:'defaults'};
 const {updated_at,...settings}=p;
 return {settings,updated_at,source:'organization'};
}
const readProfile=async()=>profileSnapshot(await request<StoredProfile|null>('/admin/organization-profile'));
const defaultPrefs:Preferences={currency:'INR',date_format:'DD/MM/YYYY',week_start:'Monday',fiscal_year_start_month:4,hours_per_day:8};
async function readPreferences(){
 const {updated_at,...settings}=await request<Preferences&{updated_at:string|null}>('/admin/organization/settings');
 return {settings,updated_at,source:updated_at?'organization':'defaults'};
}
async function writePreferences(body:Preferences){
 await request('/admin/organization/settings','PUT',body);
 return readPreferences();
}
export function OrganizationSettings({navigate,onOrganizationSaved}:{navigate:(page:string)=>void;onOrganizationSaved:()=>void}){
 const [overview,setOverview]=useState<Setup|null>(null);
 const [readinessLoading,setReadinessLoading]=useState(true);
 const [readinessError,setReadinessError]=useState('');
 const [officesLoaded,setOfficesLoaded]=useState(false);
 const [officeQuery,setOfficeQuery]=useState('');
 const [officeStatus,setOfficeStatus]=useState('all');
 const officeWrite=useRef(false), officeReads=useRef(0), readinessReads=useRef(0);
 const canSaveIdentity=overview?.database_engine==='mysql'&&overview.backend_version===webPackage.version&&!readinessLoading;
 const identity=useModuleSettings({
  defaults:defaultProfile,read:readProfile,confirmUnchanged:true,canSave:canSaveIdentity,validate:validCompanyProfile,
  write:async values=>{
   const latest=await request<Setup>('/admin/setup/overview');
   if(latest.database_engine!=='mysql'||latest.backend_version!==webPackage.version){
    setOverview(latest);
    throw Error('Company identity is write-protected until the matching MySQL backend is verified.');
   }
   const {profile}=await request<{profile:StoredProfile}>('/admin/organization-profile','PUT',{
    ...values,name:values.name.trim(),legal_name:values.legal_name.trim(),country:values.country.trim(),
    contact_email:values.contact_email.trim(),website:values.website.trim()
   });
   onOrganizationSaved();
   void loadReadiness();
   return profile?profileSnapshot(profile):readProfile();
  },
  success:'Company profile saved.'
 });
 const profile=identity.form;
 const identityUnavailable=!identity.saved||identity.loading||identity.saving;
 const identityFieldDisabled=identityUnavailable||!canSaveIdentity;
 const preferences=useModuleSettings({defaults:defaultPrefs,read:readPreferences,confirmUnchanged:true,persistDefaults:true,
  write:async values=>{
   const stored=await writePreferences(values);
   void loadReadiness();
   return stored;
  },
  validate:p=>Number.isInteger(p.hours_per_day)&&p.hours_per_day>=1&&p.hours_per_day<=16&&
    Number.isInteger(p.fiscal_year_start_month)&&p.fiscal_year_start_month>=1&&p.fiscal_year_start_month<=12,
  success:'Workspace preferences saved and audited.'
 });
 const prefs=preferences.form;
 const prefDisabled=!preferences.saved||preferences.loading||preferences.saving;
 const [offices,setOffices]=useState<Office[]>([]);
 const [editingOffice,setEditingOffice]=useState<Office|null>(null);
 const [deletingOffice,setDeletingOffice]=useState<Office|null>(null);
 const [deleteConfirm,setDeleteConfirm]=useState('');const [deleteReason,setDeleteReason]=useState('');
 const [busy,setBusy]=useState(false);const [loading,setLoading]=useState(true);
 const [error,setError]=useState('');const [success,setSuccess]=useState('');
 async function loadOffices(){
  const seq=++officeReads.current;
  setLoading(true);setError('');
  try {
   const result=await request<Office[]>('/admin/organization/offices');
   if(seq===officeReads.current){setOffices(result);setOfficesLoaded(true)}
  }catch(e){if(seq===officeReads.current){setError((e as Error).message);setOffices([]);setOfficesLoaded(false)}}
  finally{if(seq===officeReads.current)setLoading(false)}
 }
 async function loadReadiness(){
  const seq=++readinessReads.current;
  setReadinessLoading(true);setReadinessError('');
  try{
   const result=await request<Setup>('/admin/setup/overview');
   if(seq===readinessReads.current)setOverview(result);
  }catch(e){
   if(seq===readinessReads.current){setOverview(null);setReadinessError((e as Error).message)}
  }finally{if(seq===readinessReads.current)setReadinessLoading(false)}
 }
 const load=async()=>{await Promise.all([loadOffices(),loadReadiness()])};
 useEffect(()=>{void load();return()=>{officeReads.current++;readinessReads.current++}},[]);
 useRefreshData(load);
 async function run(operation:()=>Promise<unknown>,message:string):Promise<boolean>{
  if(officeWrite.current||!officesLoaded||loading)return false;
  officeWrite.current=true;setBusy(true);setError('');setSuccess('');
  try{await operation();setSuccess(message);await load();return true}
  catch(e){setError((e as Error).message);return false}
  finally{officeWrite.current=false;setBusy(false)}
 }
 const visibleOffices=offices.filter(o=>officeMatches(o,officeQuery,officeStatus));
 const savedProfile=identity.saved?.settings;
 const pending=overview?.checks?.filter(check=>!check.ready)??[];
 function openCheck(key:string){
  const local:Record<string,string>={company:'org-company',preferences:'org-preferences',offices:'org-offices'};
  const destinations:Record<string,string>={departments:'organization',employees:'employees',leave:'leave',policies:'policies'};
  if(local[key]){
   const target=document.getElementById(local[key]);
   target?.scrollIntoView({block:'center'});
   target?.focus({preventScroll:true});
  }else navigate(destinations[key]??'companysetup');
 }
 const links=[
  {title:'Departments & holidays',desc:'Create business units, calendars and announcements.',key:'organization',Icon:Building2},
  {title:'Account administration',desc:'Invite staff, manage administrators, roles and sessions.',key:'accounts',Icon:UsersRound},
  {title:'Leave and attendance',desc:'Set leave categories and review time tracking.',key:'leave',Icon:ClipboardCheck},
  {title:'Policies and handbook',desc:'Publish approved policies and acknowledgement requirements.',key:'policies',Icon:ShieldCheck},
  {title:'HRIS import & readiness',desc:'Validate workforce CSV and check deployment readiness.',key:'companysetup',Icon:Settings2},
  {title:'Audit trail',desc:'Review changes made by administrators.',key:'audit',Icon:ShieldCheck},
 ];
 return <div className="org-settings-page">
  <header className="org-settings-hero"><div><div className="eyebrow">SASS HRM / ORGANIZATION ADMINISTRATION</div><h1>Set up the SASS organization</h1><p>Configure your company identity, office directory and workspace preferences. Keep employee and payroll records intact.</p></div></header>
  {readinessLoading&&<p role="status">Checking setup readiness…</p>}
  {readinessError&&<p role="alert" className="org-alert error">Setup readiness could not load: {readinessError}</p>}
  {error&&<div className="org-alert error" role="alert">{error}</div>}
  {success&&<div className="org-alert success" role="status"><CheckCircle2 size={17}/>{success}</div>}
  <div className="org-overview"><div><strong>{overview?`${overview.completed}/${overview.total}`:'—'}</strong><span>Setup checks completed</span></div><div><strong>{officesLoaded?offices.filter(o=>o.is_active).length:'—'}</strong><span>Active offices</span></div><div><strong>{identity.saved?(savedProfile?.name||'Not configured'):'—'}</strong><span>Organization display name</span></div></div>
  {overview&&pending.length>0&&<details className="org-pending">
   <summary>{pending.length} setup {pending.length===1?'check':'checks'} remaining</summary>
   <ul>{pending.map(check=><li key={check.key}>
    <div><strong>{check.label}</strong><p>{check.hint}</p></div>
    <button type="button" className="btn outline" aria-label={`Open ${check.label}`} onClick={()=>openCheck(check.key)}>Open <ArrowRight size={15}/></button>
   </li>)}</ul>
  </details>}
  <div className="org-settings-grid">
   <section className="section-card org-panel" id="org-company" tabIndex={-1}><div className="section-heading"><div><h3>Company identity</h3><p>Manage company details and the leave time zone.</p></div><Building2 size={19}/></div>
    <form className="org-fields" onSubmit={e=>{e.preventDefault();void identity.submit()}}>
     {identity.loading&&<p role="status">Loading saved company identity…</p>}
     {identity.error&&<p role="alert" className="org-alert error">{identity.error}</p>}
     {identity.notice&&<p role="status" className="org-alert success">{identity.notice}</p>}
     {identity.conflicts.length>0&&<p role="alert" className="org-alert error">Company details changed elsewhere. Discard your draft before applying your changes again.</p>}
     <div className="org-setting-inputs">
     {([['name','Organization display name',120],['legal_name','Registered legal name',180],['contact_email','HR contact email',180],['website','Website (https://)',250],['country','Country',80]] as [keyof Profile,string,number][]).map(([key,label,max])=><label key={key}>{label}<input disabled={identityFieldDisabled} value={profile[key]} onChange={e=>identity.setField(key,e.target.value)} type={key==='contact_email'?'email':key==='website'?'url':'text'} required={key!=='website'} maxLength={max} placeholder={label}/></label>)}
     <TimezonePicker compact key={identity.dirty?'editing':'saved'} label="Organization timezone (IANA)" disabled={identityFieldDisabled} value={profile.timezone} onChange={timezone=>identity.setField('timezone',timezone)}/>
     </div>
     <p className="org-help">The saved time zone sets leave dates, notice periods and the leave year. Existing approved dates stay unchanged.</p>
     {!readinessLoading&&!canSaveIdentity&&<p role="status" className="org-help">{!overview?'Setup verification failed. Use Refresh data to retry.':overview.database_engine!=='mysql'?'Company details are read-only until the API connects to MySQL.':`Company details are read-only. Install matching web and API versions (web ${webPackage.version}, API ${overview.backend_version||'unknown'}).`} <button className="btn outline" type="button" onClick={()=>navigate('companysetup')}>Check connection</button></p>}
     {identity.dirty&&identity.invalid&&<p role="alert" className="org-alert error">Enter at least two characters for each company name and country. Use a valid HR email and an optional HTTPS website.</p>}
     <div className="org-modal-footer"><button className="btn outline" disabled={identityUnavailable||!identity.dirty} type="button" onClick={identity.discard}>Discard changes</button>
      <button className="btn primary org-submit" disabled={identityFieldDisabled||identity.invalid||identity.blocked||!!identity.conflicts.length} type="submit"><Save size={16}/> {identity.saving?'Saving…':'Save company details'}</button></div>
    </form>
   </section>
   <section className="section-card org-panel" id="org-preferences" tabIndex={-1}><div className="section-heading"><div><h3>Workspace preferences</h3><p>Set defaults for reporting and working hours.</p></div><Settings2 size={19}/></div>
    <form className="org-fields" onSubmit={e=>{e.preventDefault();void preferences.submit()}}>
     {preferences.loading&&<p role="status">Loading workspace preferences…</p>}
     {preferences.error&&<p role="alert" className="org-alert error">{preferences.error}</p>}
     {preferences.notice&&<p role="status" className="org-alert success">{preferences.notice}</p>}
     {preferences.conflicts.length>0&&<p role="alert" className="org-alert error">These settings changed elsewhere. Discard your edits before reapplying them.</p>}
     <div className="org-setting-inputs">
     <label>Default reporting currency<select disabled={prefDisabled} value={prefs.currency} onChange={e=>preferences.setField('currency',e.target.value as Preferences['currency'])}>{['INR','USD','GBP','EUR','AED','CAD','AUD'].map(v=><option key={v}>{v}</option>)}</select></label>
     <label>Date display format<select disabled={prefDisabled} value={prefs.date_format} onChange={e=>preferences.setField('date_format',e.target.value as Preferences['date_format'])}>{['DD/MM/YYYY','MM/DD/YYYY','YYYY-MM-DD'].map(v=><option key={v}>{v}</option>)}</select></label>
     <label>Week starts on<select disabled={prefDisabled} value={prefs.week_start} onChange={e=>preferences.setField('week_start',e.target.value as Preferences['week_start'])}>{['Monday','Sunday','Saturday'].map(v=><option key={v}>{v}</option>)}</select></label>
     <label>Financial year starts in<select disabled={prefDisabled} value={prefs.fiscal_year_start_month} onChange={e=>preferences.setField('fiscal_year_start_month',Number(e.target.value))}>{['January','February','March','April','May','June','July','August','September','October','November','December'].map((v,i)=><option key={v} value={i+1}>{v}</option>)}</select></label>
     <label>Standard hours per day<input disabled={prefDisabled} type="number" min={1} max={16} required aria-invalid={preferences.invalid} value={displaySettingNumber(prefs.hours_per_day)} onChange={e=>preferences.setField('hours_per_day',parseSettingNumber(e.target.value))}/></label>
     </div>
     {preferences.invalid&&<p role="alert" className="org-alert error">Enter a whole number of hours from 1 to 16.</p>}
     <p className="org-help">{preferences.saved?.source==='defaults'?'Save these defaults to complete the workspace preferences check. ':''}Reporting preferences leave payroll, attendance and approved leave balances unchanged.</p>
     <div className="org-modal-footer"><button className="btn outline" type="button" disabled={prefDisabled||!preferences.dirty} onClick={preferences.discard}>Discard changes</button><button className="btn primary org-submit" disabled={prefDisabled||preferences.invalid||preferences.blocked||!!preferences.conflicts.length} type="submit"><Save size={16}/> {preferences.saving?'Saving…':'Save workspace preferences'}</button></div>
    </form>
   </section>
  </div>
  <section className="section-card org-panel" id="org-offices" tabIndex={-1}><div className="section-heading"><div><h3>Office locations</h3><p>Counts include remote staff. Employee HRIS matches by office name, office code, or city when only one office is active there.</p></div><button type="button" className="btn primary" disabled={busy||loading||!officesLoaded} onClick={()=>{setError('');setEditingOffice({...defaultOffice,country:savedProfile?.country||defaultOffice.country,timezone:savedProfile?.timezone||defaultOffice.timezone})}}><Plus size={15}/> Add office</button></div>
   <div className="section-body org-office-body-layout">{loading&&<p role="status">Loading office locations…</p>}
   {officesLoaded&&<div className="org-office-filters">
    <label>Search office locations<input type="search" placeholder="Code, city, country or time zone" value={officeQuery} onChange={e=>setOfficeQuery(e.target.value)}/></label>
    <label>Office status<select value={officeStatus} onChange={e=>setOfficeStatus(e.target.value)}><option value="all">All offices</option><option value="active">Active</option><option value="inactive">Inactive</option></select></label>
    <button type="button" className="btn outline" disabled={!officeQuery&&officeStatus==='all'} onClick={()=>{setOfficeQuery('');setOfficeStatus('all')}}>Clear office filters</button>
   </div>}
   {officesLoaded&&offices.length>0&&<p className="org-help" role="status">Showing {visibleOffices.length} of {offices.length} office locations.</p>}
   <div className="org-offices">{visibleOffices.map(o=><div className="org-office" key={o.id}><div className="org-office-icon"><MapPin size={20}/></div><div className="org-office-body"><strong>{o.name} <span className={o.is_active?'org-active':'org-inactive'}>{o.is_active?'Active':'Inactive'}</span></strong><small>{o.code} · {o.city}, {o.country} · {o.timezone}</small><small>{officeAssignmentLabel(o)} · {o.address||'Address not provided'}</small>
      {!!o.unresolved_city_count&&<small>{o.unresolved_city_count} {o.unresolved_city_count===1?'employee has':'employees have'} only “{o.city}” as their location. Enter an office name or code in Employee HRIS to assign them.</small>}</div><div className="org-modal-footer"><button className="btn outline" type="button" disabled={busy||loading||!officesLoaded} onClick={()=>{setError('');setEditingOffice({...o})}}>Edit</button><button className="btn outline" type="button" disabled={busy||loading||!officesLoaded||o.employee_count!==0} title={o.employee_count==null?'Assignment count unavailable':o.employee_count?'Reassign employees before deleting this office':'Delete unused office'} onClick={()=>{setDeletingOffice({...o});setDeleteConfirm('');setDeleteReason('');setError('')}}><Trash2 size={15}/> Delete</button></div></div>)}{officesLoaded&&offices.length>0&&!visibleOffices.length&&<p>No offices match your filters.</p>}{officesLoaded&&!offices.length&&<div className="org-empty"><MapPin size={25}/><strong>No office locations yet</strong><p>Add your first SASS office to start maintaining an official location directory.</p></div>}</div></div>
  </section>
  <section className="section-card org-panel"><div className="section-heading"><div><h3>Related setup workflows</h3><p>See deployment checks in Company setup &amp; HRIS import.</p></div><ClipboardCheck size={19}/></div>
   <div className="org-links">{links.map(({title,desc,key,Icon})=><button key={key} onClick={()=>navigate(key)} type="button"><Icon size={20}/><span><strong>{title}</strong><small>{desc}</small></span><ArrowRight size={17}/></button>)}</div>
  </section>
  {deletingOffice&&<div className="org-modal-backdrop" onMouseDown={e=>{if(e.currentTarget===e.target&&!busy)setDeletingOffice(null)}}><div className="org-office-modal" role="alertdialog" aria-modal="true" aria-labelledby="delete-office-title"><div className="org-modal-head"><h2 id="delete-office-title">Delete office permanently?</h2><button type="button" disabled={busy} aria-label="Cancel deletion" onClick={()=>setDeletingOffice(null)}><X size={20}/></button></div>{error&&<div className="org-alert error" role="alert" style={{margin:"12px 22px 0"}}>{error}</div>}<form className="org-fields" onSubmit={e=>{e.preventDefault();if(deleteConfirm!=='DELETE'||deleteReason.trim().length<5)return;void run(()=>request(`/admin/organization/offices/${deletingOffice.id}`,'DELETE',{confirm:'DELETE',reason:deleteReason.trim()}),'Office deleted and change audited.').then(ok=>{if(ok)setDeletingOffice(null)});}}><p className="org-help"><strong>{deletingOffice.name}</strong> will be permanently removed. Offices referenced by employees, departments, shifts, holidays or job postings cannot be deleted until those records are reassigned.</p><label>Reason (5 characters minimum)<textarea required minLength={5} maxLength={500} rows={3} value={deleteReason} onChange={e=>setDeleteReason(e.target.value)}/></label><label>Type DELETE to confirm<input required value={deleteConfirm} onChange={e=>setDeleteConfirm(e.target.value)} autoComplete="off"/></label><div className="org-modal-footer"><button className="btn outline" type="button" onClick={()=>setDeletingOffice(null)} disabled={busy}>Cancel</button><button className="btn primary" type="submit" disabled={busy||loading||!officesLoaded||deleteConfirm!=='DELETE'||deleteReason.trim().length<5}><Trash2 size={15}/> Delete permanently</button></div></form></div></div>}
  {editingOffice&&<div className="org-modal-backdrop" onMouseDown={e=>{if(e.currentTarget===e.target&&!busy)setEditingOffice(null)}}><div className="org-office-modal" role="dialog" aria-modal="true" aria-labelledby="org-office-title"><div className="org-modal-head"><h2 id="org-office-title">{editingOffice.id?'Edit office location':'Add office location'}</h2><button type="button" disabled={busy} aria-label="Close office editor" onClick={()=>setEditingOffice(null)}><X size={20}/></button></div>{error&&<div role="alert" className="org-alert error" style={{margin:"12px 22px 0"}}>{error}</div>}<form onSubmit={e=>{e.preventDefault();const item=editingOffice;void run(()=>request(item.id?`/admin/organization/offices/${item.id}`:'/admin/organization/offices',item.id?'PUT':'POST',item),item.id?'Office updated.':'Office created.').then(ok=>{if(ok)setEditingOffice(null)});}} className="org-fields">
     {([['code','Office code'],['name','Office name'],['city','City'],['country','Country'],['address','Street address (optional)']] as [keyof Office,string][]).map(([key,label])=><label key={key}>{label}<input required={key!=='address'} maxLength={key==='address'?500:120} value={String(editingOffice[key]??'')} onChange={e=>setEditingOffice(p=>p&&({...p,[key]:e.target.value}))}/></label>)}
     <TimezonePicker disabled={busy} value={editingOffice.timezone} onChange={timezone=>setEditingOffice(p=>p&&({...p,timezone}))}/>
     {savedProfile?.timezone&&editingOffice.timezone!==savedProfile.timezone&&<button type="button" className="btn outline" disabled={busy} onClick={()=>setEditingOffice(p=>p&&({...p,timezone:savedProfile.timezone}))}>Use company time zone ({savedProfile.timezone})</button>}
     <label className="org-toggle"><input type="checkbox" checked={editingOffice.is_active} onChange={e=>setEditingOffice(p=>p&&({...p,is_active:e.target.checked}))}/> Office active</label>
     <p className="org-help">Offices referenced by employee, department, shift, holiday or job records cannot be renamed or deactivated until HR reassigns those records.</p>
     <div className="org-modal-footer"><button className="btn outline" type="button" onClick={()=>setEditingOffice(null)} disabled={busy}>Cancel</button><button className="btn primary" type="submit" disabled={busy||loading||!officesLoaded}>{busy?'Saving…':'Save office'}</button></div>
    </form></div></div>}
 </div>
}
