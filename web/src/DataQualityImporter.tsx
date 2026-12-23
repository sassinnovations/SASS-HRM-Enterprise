import webPackage from '../package.json';
import {useCallback,useEffect,useRef,useState} from 'react';
import {CheckCircle2,Download,FileSpreadsheet,Settings2,ShieldCheck,UploadCloud} from 'lucide-react';
import {hrmFetch} from './apiTransport';
import {useRefreshData} from './useRefreshData';

const API=(import.meta.env.VITE_API_URL||'').replace(/\/$/,'')+'/api/admin/data-quality/import';
const MAX_FILE_BYTES=10*1024*1024;
const ROOT_API=(import.meta.env.VITE_API_URL||'').replace(/\/$/,'')+'/api';
const FRONTEND_RELEASE=webPackage.version;
const FIELDS=['code','name','email','designation','department','location','join_date','role','work_mode'] as const;
type FieldName=typeof FIELDS[number];
type ImportSettings={mapping:Record<FieldName,string>;duplicate_mode:'reject'|'skip';date_format:'YYYY-MM-DD'|'DD/MM/YYYY'|'MM/DD/YYYY';sheet_name:string;default_role:'employee'|'manager';default_work_mode:'On-site'|'Hybrid'|'Remote';trim_values:boolean;skip_blank_rows:boolean;max_rows:number};
type Preview={columns:string[];total:number;valid:number;skipped:number;errors:{row:number;issues:string[]}[];error_count:number;skipped_rows?:number[];sample:{row:number;code:string;name:string;department:string}[];preview_token:string};
type History={id:number;filename:string;source_rows:number;created_rows:number;duplicate_rows:number;actor_id:number;actor_name?:string;created_at:string};
type HistorySummary={batches:number;source_rows:number;created_rows:number;skipped_rows:number};
type HistoryFilter={search:string;outcome:'all'|'with_skips'|'without_skips'};
const EMPTY_FILTER:HistoryFilter={search:'',outcome:'all'};
const INITIAL:ImportSettings={mapping:Object.fromEntries(FIELDS.map(f=>[f,f])) as Record<FieldName,string>,duplicate_mode:'reject',date_format:'YYYY-MM-DD',sheet_name:'',default_role:'employee',default_work_mode:'On-site',trim_values:true,skip_blank_rows:true,max_rows:1000};
const ALIASES:Partial<Record<FieldName,string[]>>={code:['employee_code','staff_code','employee id','emp_code'],name:['employee_name','official_name','full_name','full name'],email:['work_email','email_address','official_email'],designation:['job_title','position'],department:['team','business_unit'],location:['office','office_location'],join_date:['date_of_joining','joining_date','doj'],role:['access_role'],work_mode:['working_mode']};
const NAMES:Record<FieldName,string>={code:'Employee code',name:'Official name',email:'Work email',designation:'Designation',department:'Department',location:'Office / location',join_date:'Joining date',role:'Account role',work_mode:'Work mode'};
function token(){return sessionStorage.getItem('sass_token')||''}
async function get<T>(path:string):Promise<T>{
 const res=await hrmFetch(API+path,{headers:{Authorization:`Bearer ${token()}`},cache:'no-store'});
 const body=await res.json().catch(()=>null);
 if(!res.ok)throw Error(typeof body?.detail==='string'?body.detail:`Request failed (${res.status})`);
 return body as T;
}
async function sendJson<T>(path:string,body:unknown):Promise<T>{
 const res=await hrmFetch(API+path,{method:'PUT',headers:{Authorization:`Bearer ${token()}`,'Content-Type':'application/json'},body:JSON.stringify(body)});
 const output=await res.json().catch(()=>null);
 if(!res.ok)throw Error(typeof output?.detail==='string'?output.detail:`Request failed (${res.status})`);
 return output as T;
}
async function sendFile<T>(path:string,file:File,headers:Record<string,string>={}):Promise<T>{
 let res:Response;
 try{
  res=await hrmFetch(API+path,{method:'POST',headers:{Authorization:`Bearer ${token()}`,'x-filename':encodeURIComponent(file.name),...headers},body:file,cache:'no-store'},path==='/commit'?900_000:120_000);
 }catch(e){
  if(path==='/commit')throw Error('Import outcome could not be confirmed. Refresh import history and review the employee directory before retrying.');
  throw e;
 }
 const output=await res.json().catch(()=>null);
 if(!res.ok)throw Error(typeof output?.detail==='string'?output.detail:res.status===413?'The API or hosting service rejected the file size. Try a smaller file.':`Request failed (${res.status})`);
 return output as T;
}
export function DataQualityImporter({onImported}:{onImported?:()=>Promise<void>}={}){
 const [expanded,setExpanded]=useState(false);
 const [settings,setSettings]=useState<ImportSettings>(INITIAL);
 const [file,setFile]=useState<File|null>(null);
 const fileRef=useRef<HTMLInputElement|null>(null);
 const [columns,setColumns]=useState<string[]>([]);
 const [preview,setPreview]=useState<Preview|null>(null);
 const [history,setHistory]=useState<History[]>([]);
 const [worksheets,setWorksheets]=useState<string[]>([]);
 const [historyFilter,setHistoryFilter]=useState<HistoryFilter>(EMPTY_FILTER);
 const [activeFilter,setActiveFilter]=useState<HistoryFilter>(EMPTY_FILTER);
 const [historySummary,setHistorySummary]=useState<HistorySummary|null>(null);
 const historyQuery=(filter:HistoryFilter)=>new URLSearchParams(filter).toString();
 const fetchHistory=async(filter:HistoryFilter)=>{
  const query=historyQuery(filter);
  const [rows,summary]=await Promise.all([get<History[]>('/history?'+query),get<HistorySummary>('/history/summary?'+query)]);
  setHistory(rows);setHasOlder(rows.length===50);setHistorySummary(summary);setActiveFilter(filter);
 };
 const [confirm,setConfirm]=useState('');
 const [busy,setBusy]=useState(false);
 const busyRef=useRef(false);
 const [hasOlder,setHasOlder]=useState(false);
 const [error,setError]=useState('');
 const [message,setMessage]=useState('');
 const [safeConnection,setSafeConnection]=useState(false);
 const [connectionChecked,setConnectionChecked]=useState(false);
 const replacePreview=(p:Preview|null)=>{setPreview(p);if(!p)setConfirm('')};
 const validation=preview?{can_import:!preview.error_count&&Boolean(preview.preview_token)&&preview.valid>0&&confirm==='IMPORT'}:null;
 const refresh=useCallback(async()=>{
  if(busyRef.current)return;
  busyRef.current=true;setBusy(true);setSafeConnection(false);setError('');replacePreview(null);
  try{
   const saved=await get<ImportSettings>('/settings');
   await fetchHistory(EMPTY_FILTER);setHistoryFilter(EMPTY_FILTER);
   setSettings(saved);replacePreview(null);setColumns([]);setWorksheets([]);
   const overviewRes=await hrmFetch(ROOT_API+'/admin/setup/overview',{headers:{Authorization:`Bearer ${token()}`},cache:'no-store'});
   const overview=await overviewRes.json().catch(()=>null);
   setSafeConnection(overviewRes.ok&&overview?.database_engine==='mysql'&&overview?.backend_version===FRONTEND_RELEASE);
  }catch(e){setError((e as Error).message);setSafeConnection(false)}
  finally{setConnectionChecked(true);busyRef.current=false;setBusy(false)}
 },[]);
 useEffect(()=>{void refresh()},[refresh]);useRefreshData(refresh);
 const run=async(job:()=>Promise<void>)=>{if(busyRef.current)return;busyRef.current=true;setError('');setMessage('');setBusy(true);try{await job()}catch(e){setError((e as Error).message)}finally{busyRef.current=false;setBusy(false)}};
 const edit=(patch:Partial<ImportSettings>)=>{if(busy)return;setSettings(s=>({...s,...patch}));replacePreview(null);if('sheet_name' in patch||'max_rows' in patch)setColumns([])};
 function chooseFile(next:File|null){
  setError('');setMessage('');replacePreview(null);setColumns([]);setWorksheets([]);
  if(next&&(!/\.(csv|xlsx)$/i.test(next.name)||next.size===0||next.size>MAX_FILE_BYTES||next.name.length>180)){
   setError('Choose a non-empty CSV or XLSX file up to 10 MiB with a filename no longer than 180 characters.');
   if(fileRef.current)fileRef.current.value='';
   setFile(null);return;
  }
  setFile(next);
 }
 const discoverSheets=()=>void run(async()=>{
  if(!safeConnection||!file||!file.name.toLowerCase().endsWith('.xlsx'))throw Error('Choose an Excel workbook on the verified MySQL backend.');
  const result=await sendFile<{worksheets:string[]}>('/worksheets',file);setWorksheets(result.worksheets);
  setMessage(`${result.worksheets.length} worksheets found. Select the correct worksheet, then inspect columns.`);
 });
 const inspect=()=>void run(async()=>{
  if(!file)throw Error('Choose a CSV or XLSX file first.');
  if(!safeConnection)throw Error(`MySQL backend and release v${FRONTEND_RELEASE} must be verified before importing. Run DIAGNOSE_CONNECTION.bat.`);
  if(!Number.isInteger(settings.max_rows)||settings.max_rows<1||settings.max_rows>5000)throw Error('Set the row limit between 1 and 5,000.');
  const query=new URLSearchParams({sheet_name:settings.sheet_name,max_rows:String(settings.max_rows)});
  const result=await sendFile<{columns:string[];file_rows:number}>('/columns?'+query,file);
  setColumns(result.columns);setSettings(current=>{const next={...current.mapping};for(const field of FIELDS){if(!next[field]&&['role','work_mode'].includes(field))continue;if(result.columns.some(h=>h.toLowerCase()===next[field].toLowerCase()))continue;const match=result.columns.find(h=>[field,...(ALIASES[field]||[])].some(alias=>alias.toLowerCase()===h.toLowerCase()));if(match)next[field]=match}return {...current,mapping:next}});replacePreview(null);setConfirm('');setMessage(`${result.columns.length} columns found; ${result.file_rows} worksheet rows. Check your column mapping and preview.`);
 });
 const save=()=>void run(async()=>{
  if(!safeConnection)throw Error(`MySQL backend and release v${FRONTEND_RELEASE} must be verified before importing. Run DIAGNOSE_CONNECTION.bat.`);
  await sendJson('/settings',settings);replacePreview(null);setConfirm('');setMessage('Import settings saved and audited. Preview your file with these settings.');
 });
 const preflight=()=>void run(async()=>{
  if(!file)throw Error('Choose a CSV or XLSX file first.');
  if(!safeConnection)throw Error(`MySQL backend and release v${FRONTEND_RELEASE} must be verified before importing. Run DIAGNOSE_CONNECTION.bat.`);
  replacePreview(null);
  // Save first so the backend preview and confirmation use exactly these choices.
  await sendJson('/settings',settings);
  const p=await sendFile<Preview>('/preview',file);
  replacePreview(p);setConfirm('');setMessage(p.error_count?`${p.error_count} validation issues. Nothing was imported.`:`Preview ready: ${p.valid} new records, ${p.skipped} duplicates skipped.`);
 });
 const commit=()=>void run(async()=>{
  if(!safeConnection||!validation?.can_import||!file||!preview?.preview_token||preview.error_count||confirm!=='IMPORT')throw Error('Preview successfully and type IMPORT before continuing.');
  const signedPreview=preview.preview_token;replacePreview(null);
  const result=await sendFile<{created:number;skipped:number;message:string}>('/commit',file,{'x-import-preview-token':signedPreview,'x-import-confirm':'IMPORT'});
  setMessage(`${result.created} inactive employee accounts created; ${result.skipped} duplicates skipped. Invite employees separately in Account Provisioning.`);
  replacePreview(null);setFile(null);setColumns([]);setWorksheets([]);if(fileRef.current)fileRef.current.value='';
  try{await fetchHistory(activeFilter);if(onImported)await onImported()}
  catch{setError('Import was saved, but the page could not refresh. Use Refresh data; do not import it again.');}
 });
 const downloadBlob=(blob:Blob,name:string)=>{
  const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();window.setTimeout(()=>URL.revokeObjectURL(url),1000);
 };
 const downloadTemplate=(format:'csv'|'xlsx')=>void run(async()=>{
  const resp=await hrmFetch(API+'/template.'+format,{headers:{Authorization:`Bearer ${token()}`},cache:'no-store'});
  if(!resp.ok)throw Error('Could not download the import template. Check saved settings.');
  downloadBlob(await resp.blob(),'sass-hrm-employee-import-template.'+format);
 });
 const downloadIssues=()=>{
  if(!preview)return;
  const cell=(value:unknown)=>{let v=String(value??'');if(/^[\s]*[=+@-]/.test(v)||/^[\t\r\n]/.test(v))v="'"+v;return '"'+v.replace(/"/g,'""')+'"'};
  const rows=[['Spreadsheet row','Result','Details'],...preview.errors.map(e=>[e.row,'Error',e.issues.join('; ')]),...(preview.skipped_rows||[]).map(row=>[row,'Skipped','Duplicate employee code or email'])];
  downloadBlob(new Blob(['\uFEFF'+rows.map(row=>row.map(cell).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}),'sass-hris-validation-report.csv');
 };
 const loadOlder=()=>void run(async()=>{
  const before=history[history.length-1]?.id;if(!before)return;
  const older=await get<History[]>('/history?'+historyQuery(activeFilter)+'&before_id='+encodeURIComponent(before));
  setHistory(current=>[...current,...older.filter(row=>!current.some(r=>r.id===row.id))]);setHasOlder(older.length===50);
 });
 const exportHistory=()=>void run(async()=>{
  const resp=await hrmFetch(API+'/history/export.csv?'+historyQuery(activeFilter),{headers:{Authorization:`Bearer ${token()}`},cache:'no-store'});
  if(!resp.ok){const body=await resp.json().catch(()=>null);throw Error(typeof body?.detail==='string'?body.detail:'Could not export import history.');}
  downloadBlob(await resp.blob(),'sass-hris-import-history.csv');
 });
 return <section className="dq-panel dq-import" aria-label="Employee HRIS import settings">
  <div className="dq-import-heading"><div><h2>Employee HRIS import & settings</h2><p>Import employee master data from CSV or Excel. All uploads are previewed first; existing employees are never overwritten and new accounts remain inactive.</p></div><button type="button" aria-expanded={expanded} onClick={()=>setExpanded(s=>!s)}><UploadCloud size={16}/>{expanded?'Close importer':'Open importer'}</button></div>
  {connectionChecked&&!safeConnection&&<div role="alert" className="dq-alert error">MySQL backend not verified — import is paused. Expected MySQL and API {FRONTEND_RELEASE}. Run DIAGNOSE_CONNECTION.bat before uploading employee records.</div>}
  {expanded&&<div className="dq-import-content">
   <div className="dq-import-toolbar"><button type="button" disabled={busy} onClick={()=>downloadTemplate('csv')}><Download size={16}/> Download saved CSV template</button><button type="button" disabled={busy} onClick={()=>downloadTemplate('xlsx')}><Download size={16}/> Download saved Excel template</button><span>Administrator only · Max file size 10 MiB · CSV/XLSX</span></div>
   <div className="dq-import-settings"><h3><Settings2 size={17}/> Import validation & defaults</h3><div className="dq-policy-grid">
    <label>Duplicate employees<select value={settings.duplicate_mode} onChange={e=>edit({duplicate_mode:e.target.value as ImportSettings['duplicate_mode']})}><option value="reject">Reject entire import</option><option value="skip">Skip existing or repeated records</option></select></label>
    <label>Joining date format<select value={settings.date_format} onChange={e=>edit({date_format:e.target.value as ImportSettings['date_format']})}><option>YYYY-MM-DD</option><option>DD/MM/YYYY</option><option>MM/DD/YYYY</option></select></label>
    <label>Default access role<select value={settings.default_role} onChange={e=>edit({default_role:e.target.value as ImportSettings['default_role']})}><option value="employee">Employee</option><option value="manager">Manager</option></select></label>
    <label>Default work mode<select value={settings.default_work_mode} onChange={e=>edit({default_work_mode:e.target.value as ImportSettings['default_work_mode']})}>{(['On-site','Hybrid','Remote'] as const).map(v=><option key={v}>{v}</option>)}</select></label>
    <label>Excel worksheet name <small>(blank = first sheet)</small>{worksheets.length?<select disabled={busy} value={settings.sheet_name} onChange={e=>edit({sheet_name:e.target.value})}><option value="">First worksheet</option>{worksheets.map(name=><option key={name}>{name}</option>)}{settings.sheet_name&&!worksheets.includes(settings.sheet_name)&&<option value={settings.sheet_name}>{settings.sheet_name} (not found)</option>}</select>:<input value={settings.sheet_name} maxLength={31} onChange={e=>edit({sheet_name:e.target.value})} placeholder="First worksheet"/>}</label>
    <label>Max imported rows (1–5000)<input type="number" value={settings.max_rows} min={1} max={5000} onChange={e=>edit({max_rows:Number(e.target.value)})}/></label>
   </div><div className="dq-import-toggles"><label><input type="checkbox" checked={settings.trim_values} onChange={e=>edit({trim_values:e.target.checked})}/> Trim whitespace</label><label><input type="checkbox" checked={settings.skip_blank_rows} onChange={e=>edit({skip_blank_rows:e.target.checked})}/> Ignore blank rows</label></div>
   <h3>Excel / CSV column mapping</h3><p>Choose the worksheet column corresponding to each employee field. Fields marked * are required; role and work mode can use the defaults above.</p>
   <div className="dq-policy-grid">{FIELDS.map(key=><label key={key}>{NAMES[key]}{!['role','work_mode'].includes(key)?' *':''}{columns.length?<select value={settings.mapping[key]} onChange={e=>edit({mapping:{...settings.mapping,[key]:e.target.value}})}><option value="">{!['role','work_mode'].includes(key)?'Select required column':'Use default'}</option>{columns.filter(Boolean).map(name=><option key={name} value={name}>{name}</option>)}{settings.mapping[key]&&!columns.includes(settings.mapping[key])&&<option value={settings.mapping[key]}>{settings.mapping[key]} (not found)</option>}</select>:<input value={settings.mapping[key]} maxLength={100} onChange={e=>edit({mapping:{...settings.mapping,[key]:e.target.value}})} placeholder={key}/>}</label>)}</div>
   <button type="button" disabled={busy||!safeConnection||!Number.isInteger(settings.max_rows)||settings.max_rows<1||settings.max_rows>5000} onClick={save}>Save import settings</button>
   </div>
   <div className="dq-import-upload"><h3><FileSpreadsheet size={17}/> Upload & preview</h3><label>Select employee workbook <input ref={fileRef} type="file" accept=".csv,.xlsx" disabled={busy||!safeConnection} onChange={e=>chooseFile(e.currentTarget.files?.[0]||null)}/></label><div className="dq-actions">{file?.name.toLowerCase().endsWith('.xlsx')&&<button type="button" disabled={busy||!safeConnection} onClick={discoverSheets}>Find worksheets</button>}<button disabled={!file||busy||!safeConnection} onClick={inspect}>Inspect columns</button><button className="dq-primary" disabled={!file||busy||!safeConnection} onClick={preflight}>Preview & validate</button></div>
   {preview&&<div className="dq-import-preview"><h3>Import preview</h3><div className="dq-import-summary"><span>Total: <strong>{preview.total}</strong></span><span>Ready: <strong>{preview.valid}</strong></span><span>Skipped: <strong>{preview.skipped}</strong></span><span>Errors: <strong>{preview.error_count}</strong></span></div>{preview.error_count>0&&<div role="alert" className="dq-alert error">No rows can be imported until errors are corrected. Showing up to 20 validation issues. {preview.errors.slice(0,20).map((e,i)=><p key={`${e.row}-${i}`}>Row {e.row}: {e.issues.join('; ')}</p>)}</div>}
   {(preview.error_count>0||preview.skipped>0)&&<div className="dq-actions"><button type="button" disabled={busy} onClick={downloadIssues}><Download size={16}/> Download validation report (CSV)</button></div>}
   {preview.sample.length>0&&<div className="dq-import-table"><table><thead><tr><th>Excel row</th><th>Code</th><th>Employee</th><th>Department</th></tr></thead><tbody>{preview.sample.map(r=><tr key={r.row}><td>{r.row}</td><td>{r.code}</td><td>{r.name}</td><td>{r.department}</td></tr>)}</tbody></table></div>}
   {!preview.error_count&&preview.preview_token&&<div className="dq-import-confirm"><p><ShieldCheck size={16}/> This creates inactive HRIS accounts. Existing employees are not updated. Confirm after reviewing the data.</p><label>Type IMPORT to confirm<input value={confirm} onChange={e=>setConfirm(e.target.value)} placeholder="IMPORT" autoComplete="off"/></label><button className="dq-primary" disabled={busy||!safeConnection||!validation?.can_import} onClick={commit}>Import {preview.valid} employee records</button></div>}
   </div>}</div>
   <div className="dq-import-history"><h3><CheckCircle2 size={17}/> Import history & reports</h3><div className="dq-policy-grid"><label>Search file or administrator<input disabled={busy} maxLength={180} value={historyFilter.search} onChange={e=>setHistoryFilter(f=>({...f,search:e.target.value}))}/></label><label>Import outcome<select disabled={busy} value={historyFilter.outcome} onChange={e=>setHistoryFilter(f=>({...f,outcome:e.target.value as HistoryFilter['outcome']}))}><option value="all">All batches</option><option value="with_skips">With skipped duplicates</option><option value="without_skips">Without skipped duplicates</option></select></label></div><div className="dq-actions"><button disabled={busy} onClick={()=>void run(()=>fetchHistory(historyFilter))}>Apply history filters</button><button disabled={busy} onClick={()=>void run(async()=>{setHistoryFilter(EMPTY_FILTER);await fetchHistory(EMPTY_FILTER)})}>Clear filters</button><button disabled={busy} onClick={exportHistory}><Download size={16}/> Export matching history (CSV)</button></div><p>Reports use the applied filters: {activeFilter.search||'all files and administrators'} · {activeFilter.outcome.replaceAll('_',' ')}.</p>{historySummary&&<div className="dq-import-summary"><span>Batches: <strong>{historySummary.batches}</strong></span><span>Source rows: <strong>{historySummary.source_rows}</strong></span><span>Created: <strong>{historySummary.created_rows}</strong></span><span>Skipped: <strong>{historySummary.skipped_rows}</strong></span></div>}{history.length?<div className="dq-import-table"><table><thead><tr><th>File</th><th>Rows</th><th>Created</th><th>Skipped</th><th>Administrator</th><th>Imported at (UTC)</th></tr></thead><tbody>{history.map(r=><tr key={r.id}><td>{r.filename}</td><td>{r.source_rows}</td><td>{r.created_rows}</td><td>{r.duplicate_rows}</td><td>{r.actor_name||`#${r.actor_id}`} {r.actor_name&&<small> (#{r.actor_id})</small>}</td><td>{r.created_at.slice(0,19).replace('T',' ')}</td></tr>)}</tbody></table></div>:<p>No matching import history.</p>}{hasOlder&&<button type="button" disabled={busy} onClick={loadOlder}>Load older imports</button>}</div>
  </div>}
  {error&&<div role="alert" className="dq-alert error">{error}</div>}{message&&<div role="status" className="dq-alert success">{message}</div>}
 </section>;
}
