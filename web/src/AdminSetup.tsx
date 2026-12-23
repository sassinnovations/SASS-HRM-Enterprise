import webPackage from '../package.json';
import {hrmFetch} from './apiTransport';
import {useRefreshData} from './useRefreshData';
import {useEffect,useRef,useState} from 'react';
import {AlertCircle,CheckCircle2,Database,UploadCloud,Building2,ShieldCheck,ArrowRight,Settings2,UsersRound,ClipboardCheck,RefreshCw,Mail} from 'lucide-react';
import {DataQualityImporter} from './DataQualityImporter';
import {UploadReadiness} from './UploadReadiness';
import './data-quality-center.css';
import './admin-setup.css';

type Summary={database_engine:string;backend_version?:string;completed:number;total:number;checks:{key:string;label:string;ready:boolean;hint:string}[];counts:Record<string,number>};
type EmailStatus={configured:boolean;host:string|null;port:number|null;sender:string|null;public_app_url:string|null;transport:string;missing:string[];hint:string};
const API=(import.meta.env.VITE_API_URL||'').replace(/\/$/,'')+'/api';
const FRONTEND_RELEASE=webPackage.version;
async function request<T>(path:string,method='GET',body?:unknown):Promise<T>{
 const token=sessionStorage.getItem('sass_token');
 const response=await hrmFetch(API+path,{method,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`}:{})},...(body!==undefined?{body:JSON.stringify(body)}:{})});
 if(!response.ok){let details:any={};try{details=await response.json()}catch{};
  const detail=typeof details.detail==='string'?details.detail:typeof details.detail?.message==='string'?details.detail.message:`HTTP ${response.status}`;
  throw Error(detail);
 }
 return response.json() as Promise<T>;
}
export function AdminSetupCenter({navigate,onChanged}:{navigate:(page:string)=>void;onChanged:()=>Promise<void>}){
 const[summary,setSummary]=useState<Summary|null>(null);
 const[error,setError]=useState('');
 const[loading,setLoading]=useState(false);const loadId=useRef(0);
 const[emailStatus,setEmailStatus]=useState<EmailStatus|null>(null);
 const[emailMessage,setEmailMessage]=useState('');
 const[emailError,setEmailError]=useState('');
 const[emailBusy,setEmailBusy]=useState(false);
 const[emailLoading,setEmailLoading]=useState(true);
 const emailLock=useRef(false);
 async function load(){
  const id=++loadId.current;
  setError('');setLoading(true);setEmailLoading(true);setEmailError('');
  await Promise.allSettled([
   request<Summary>('/admin/setup/overview').then(value=>{if(id===loadId.current)setSummary(value)}).catch((err:Error)=>{if(id===loadId.current){setSummary(null);setError(err.message)}}).finally(()=>{if(id===loadId.current)setLoading(false)}),
   request<EmailStatus>('/admin/email/status').then(value=>{if(id===loadId.current)setEmailStatus(value)}).catch((err:Error)=>{if(id===loadId.current){setEmailStatus(null);setEmailError(err.message)}}).finally(()=>{if(id===loadId.current)setEmailLoading(false)})
  ]);
 }
 useEffect(()=>{void load()},[]);
 useRefreshData(load);
 async function sendTestEmail(){
  if(emailLock.current||!emailStatus?.configured)return;
  emailLock.current=true;setEmailBusy(true);setEmailMessage('');setEmailError('');
  try{
   const result=await request<{message:string;status:EmailStatus}>('/admin/email/test','POST');
   setEmailMessage(result.message);setEmailStatus(result.status);
  }catch(err){setEmailError((err as Error).message)}
  finally{emailLock.current=false;setEmailBusy(false)}
 }
 const safeConnection=summary?.database_engine==='mysql'&&summary?.backend_version===FRONTEND_RELEASE;
 const staleOrTesting=!!summary&&!safeConnection;
 return <div className="setup-page">
  <div className="setup-hero"><div><span className="eyebrow">SASS HRM / ORGANIZATION ADMINISTRATION</span><h1>Company setup & HRIS import</h1><p>Set up your real organization, check service readiness, and onboard employees with a validated, database-backed import. No sample people or credentials are added.</p></div></div>
  {staleOrTesting&&<div role="alert" className="setup-connection-alert"><AlertCircle size={22}/><div><strong>MySQL backend not verified — writes are paused here</strong><p>This page is connected to {summary?.database_engine?.toUpperCase()||'an unknown database'} · API version {summary?.backend_version||'unreported (older backend)'}. Expected MySQL and API {FRONTEND_RELEASE}. Stop old backend/Vite processes, run the current START_HERE.bat, then DIAGNOSE_CONNECTION.bat. Do not import employee details into a testing database.</p></div></div>}
  {error&&<div role="alert" className="setup-message setup-error"><AlertCircle size={17}/>{error}</div>}
  {summary&&<section className="section-card setup-card"><div className="section-heading"><div><h3>Workforce readiness</h3><p>Current accounts exclude permanently deleted employee records.</p></div><UsersRound size={19}/></div><div className="section-body"><div className="setup-config-grid">{([{key:'employees',label:'Current employee records'},{key:'active_accounts',label:'Active accounts'},{key:'inactive_accounts',label:'Inactive accounts'},{key:'deleted_accounts',label:'Deleted accounts (history)'}]).map(item=><button type="button" key={item.key} onClick={()=>navigate(item.key==='employees'?'employees':'accounts')}><strong>{summary.counts[item.key]??'—'}</strong><small>{item.label}</small><ArrowRight size={15}/></button>)}</div></div></section>}
  <div className="setup-grid">
   <section className="section-card setup-card"><div className="section-heading"><div><h3>Deployment readiness</h3><p>Each check reflects stored records or current configuration.</p></div><div className="setup-readiness-actions"><span className="setup-completion">{summary?`${summary.completed}/${summary.total}`:'—'}</span><button type="button" className="btn outline" disabled={loading} onClick={()=>void load()}><RefreshCw size={15}/>{loading?'Checking…':'Refresh readiness'}</button></div></div>
    <div className="setup-checks">{summary?.checks.map(check=><div key={check.key} className="setup-check"><span className={check.ready?'setup-ready':'setup-pending'}>{check.ready?<CheckCircle2 size={18}/>:<AlertCircle size={18}/>}</span><div><strong>{check.label}</strong><small>{check.ready?(check.key==='smtp'?'Configuration present; send a test below to verify delivery':'Configured'):check.hint}</small>{!check.ready&&({departments:'organization',employees:'employees',leave:'leave',policies:'policies'} as Record<string,string>)[check.key]&&<button type="button" className="setup-fix-link" onClick={()=>navigate(({departments:'organization',employees:'employees',leave:'leave',policies:'policies'} as Record<string,string>)[check.key])}>Open {check.label} <ArrowRight size={13}/></button>}</div></div>)}</div>
    <div className="setup-db"> <Database size={18}/> Database engine: <strong>{summary?.database_engine?.toUpperCase()||'Checking…'}</strong><span className="setup-api-version">API {summary?.backend_version||'legacy'} · Web {FRONTEND_RELEASE}</span>{staleOrTesting&&<span className="setup-db-warning">Not ready — use the verified Docker/MySQL stack.</span>}</div>
   </section>
   <section className="section-card setup-card setup-identity-card">
    <div className="section-heading"><div><h3>Company identity</h3><p>Edit legal details, the HR contact and the organization time zone in one place.</p></div><Building2 size={19}/></div>
    <div className="section-body"><button type="button" className="btn outline" onClick={()=>navigate('orgsettings')}>Open Organization settings <ArrowRight size={15}/></button></div>
   </section>
  </div>
  <section className="section-card setup-card" aria-label="Email server">
   <div className="section-heading"><div><h3>Email server (SMTP)</h3><p>Used for employee activation invitations and password-reset messages. Credentials stay in server/.env — never in the browser.</p></div><Mail size={19}/></div>
   <div className="setup-email-body">
    <div className="setup-email-status">
     <span className={emailStatus?.configured?'setup-ready':'setup-pending'}>{emailStatus?.configured?<CheckCircle2 size={18}/>:<AlertCircle size={18}/>}</span>
     <div>
      <strong>{emailLoading?'Checking SMTP…':!emailStatus?'SMTP status unavailable':emailStatus.configured?'SMTP configured':'SMTP not configured'}</strong>
      <small>{emailStatus?.hint||(emailLoading?'Checking the backend configuration.':'Use Refresh readiness to retry.')}</small>
      {emailStatus?.configured&&<ul className="setup-email-facts">
       <li>Host: {emailStatus.host}:{emailStatus.port}</li>
       <li>From: {emailStatus.sender}</li>
       <li>Transport: {emailStatus.transport?.toUpperCase()}</li>
       <li>App URL: {emailStatus.public_app_url}</li>
      </ul>}
      {!emailStatus?.configured&&!!emailStatus?.missing?.length&&<small className="setup-email-missing">Missing: {emailStatus.missing.join(', ')}</small>}
     </div>
    </div>
    <div className="setup-email-actions">
     <button type="button" className="btn outline" disabled={emailLoading||emailBusy||!emailStatus?.configured} onClick={()=>void sendTestEmail()}>{emailBusy?'Sending…':'Send test email to my account'}</button>
     <button type="button" className="setup-fix-link" onClick={()=>navigate('accounts')}>Open account invitations <ArrowRight size={13}/></button>
    </div>
    {emailError&&<p role="alert" className="setup-message setup-error">{emailError}</p>}
    {emailMessage&&<p role="status" className="setup-message setup-success">{emailMessage}</p>}
    <p className="setup-email-note">Set SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM and PUBLIC_APP_URL in server/.env, restart the API, then send a test. The test message goes only to your signed-in administrator email.</p>
   </div>
  </section>
  <section className="section-card setup-card setup-import-hub" aria-label="Company setup configuration">
   <div className="section-heading"><div><h3>Company setup & HRIS settings</h3><p>Configure the organization and review employees before onboarding. Settings are saved to the existing MySQL-backed HRM services.</p></div><Settings2 size={19}/></div>
   <div className="section-body"><div className="setup-config-grid">
    <button type="button" onClick={()=>navigate('employees')}><UsersRound size={19}/><strong>Employee HRIS</strong><small>Review employee master records after import</small><ArrowRight size={15}/></button>
    <button type="button" onClick={()=>navigate('accounts')}><UsersRound size={19}/><strong>Account provisioning</strong><small>Invite, activate and manage employee accounts and access</small><ArrowRight size={15}/></button>
    <button type="button" onClick={()=>navigate('dataquality')}><ClipboardCheck size={19}/><strong>Data quality center</strong><small>Review validation findings, import issues and monitoring rules</small><ArrowRight size={15}/></button>
    <button type="button" onClick={()=>navigate('audit')}><ShieldCheck size={19}/><strong>Audit trail</strong><small>Review administrative changes and onboarding activity</small><ArrowRight size={15}/></button>
   </div></div>
  </section>
  <UploadReadiness navigate={navigate}/>
  {safeConnection&&<DataQualityImporter onImported={async()=>{await Promise.all([load(),onChanged()])}}/>}
  <section className="section-card setup-card"><div className="section-heading"><div><h3>Onboarding steps</h3><p>Complete setup in order before activating imported accounts.</p></div><UploadCloud size={19}/></div>
   <div className="setup-import-nav"><button type="button" onClick={()=>navigate('organization')}>1. Set up departments <ArrowRight size={14}/></button><button type="button" onClick={()=>navigate('employees')}>2. Review employee directory <ArrowRight size={14}/></button><button type="button" onClick={()=>navigate('accounts')}>3. Send account invitations <ArrowRight size={14}/></button><button type="button" onClick={()=>navigate('audit')}>4. Check audit trail <ArrowRight size={14}/></button></div>
  </section>
  <p className="setup-footer-note">Readiness checks are operational indicators—not certifications of security, statutory payroll, or legal compliance. Configure MySQL, SMTP, backups and security controls before using real employee data.</p>
 </div>;
}
