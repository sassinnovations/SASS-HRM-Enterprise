import {useCallback,useEffect,useState} from 'react';
import {ArrowRight,RefreshCw,UploadCloud} from 'lucide-react';
import {hrmFetch} from './apiTransport';
import {useRefreshData} from './useRefreshData';
type Workflow = {key:string;name:string;page:string;formats:string[];max_bytes:number;max_rows:number|null;status:string;detail:string};
type Readiness = {database_engine:string;backend_version:string;workflows:Workflow[];note:string};
const API=(import.meta.env.VITE_API_URL||'').replace(/\/$/,'')+'/api/admin/uploads/readiness';
function sizeLimit(bytes:number) {
 return bytes < 1024*1024 ? `${(bytes/1000).toLocaleString()} KB` : `${(bytes/(1024*1024)).toLocaleString()} MiB`;
}
export function UploadReadiness({navigate}:{navigate:(page:string)=>void}){
 const [report,setReport]=useState<Readiness|null>(null);
 const [error,setError]=useState('');
 const [busy,setBusy]=useState(false);
 const load=useCallback(async()=>{
  setBusy(true);setError('');
  try{
   const token=sessionStorage.getItem('sass_token');
   const response=await hrmFetch(API,{headers:token?{Authorization:`Bearer ${token}`}:{}});
   if(!response.ok)throw Error(`Could not check upload settings (HTTP ${response.status}).`);
   setReport(await response.json());
  }catch(e){setReport(null);setError((e as Error).message)}
  finally{setBusy(false)}
 },[]);
 useEffect(()=>{void load()},[load]);
 useRefreshData(load);
 return <section className="section-card setup-card setup-import-hub" aria-label="Upload settings and readiness">
  <div className="section-heading"><div><h3>Upload settings & readiness</h3><p>File types, application limits and configuration checks. To change a workflow’s settings, open its module.</p></div><UploadCloud size={19}/></div>
  <div className="section-body"><div className="setup-status-bar"><button type="button" className="btn outline" onClick={()=>void load()} disabled={busy}><RefreshCw size={15}/> {busy?'Checking uploads…':'Refresh upload status'}</button>{report&&<span>{report.database_engine.toUpperCase()} · API {report.backend_version}</span>}</div>
  {error&&<p role="alert">{error}</p>}
  {report&&<><div className="setup-config-grid setup-upload-links">
   {report.workflows.map(w=><button key={w.key} type="button" onClick={()=>navigate(w.page)}>
    <strong>{w.name}</strong><small>{w.status} · {w.formats.join(', ')} · {sizeLimit(w.max_bytes)}{w.max_rows!==null?` · ${w.max_rows.toLocaleString()} rows`:''}</small>
    <small>{w.detail}</small><ArrowRight size={15}/>
   </button>)}</div><p className="setup-layout-note">{report.note}</p></>}
  </div>
 </section>;
}
