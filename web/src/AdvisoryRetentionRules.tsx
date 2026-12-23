import {useEffect,useRef,useState,type FormEvent} from 'react';
import {useRefreshData} from './useRefreshData';
type Api=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
const root='/governance-controls';
const labels={employee_records:'Employee records',candidate_records:'Candidate records',payroll_records:'Payroll records',attendance_records:'Attendance records',employee_documents:'Employee documents',audit_records:'Audit records'};
type Resource=keyof typeof labels;
type View={resource:Resource|null;state:'all'|'enabled'|'disabled'|'hold';sort:'newest'|'resource'|'days';page_size:10|25|50};
type Draft={resource_type:Resource;retention_days:number;enabled:boolean;legal_hold:boolean;description:string};
type Row=Omit<Draft,'enabled'|'legal_hold'>&{id:number;enabled:boolean|number;legal_hold:boolean|number;updated_at:string;reviewer_name:string|null};
type Event={id:number;action:string;created_at:string;changed_fields:string;actor:string|null};
type Overview={total:number;enabled:number;disabled:number;protected_flags:number;resource:Resource|null};
const defaults:View={resource:null,state:'all',sort:'newest',page_size:25};
const blank:Draft={resource_type:'employee_records',retention_days:365,enabled:false,legal_hold:false,description:''};
const msg=(e:unknown)=>e instanceof Error?e.message:'The request could not be completed.';
export function AdvisoryRetentionRules({api}:{api:Api}){
 const [view,V]=useState(defaults),[saved,S]=useState<View|null>(null),[page,P]=useState(0),[edit,J]=useState<Row|null>(null),[draft,D]=useState(blank);
 const [rows,R]=useState<Row[]>([]),[query,Q]=useState(''),[revision,F]=useState(0),[viewRev,VR]=useState(0),[loading,L]=useState(true),[busy,B]=useState(false);
 const [loadError,LE]=useState(''),[error,E]=useState(''),[notice,N]=useState(''),[historyId,HI]=useState<number|null>(null),[history,H]=useState<Event[]|null>(null),[historyError,HE]=useState('');
 const lock=useRef(false),applySaved=useRef(true);
 const [overview,OV]=useState<Overview|null>(null),[overviewError,OE]=useState('');
 useEffect(()=>{let live=true;OV(null);OE('');const filter=view.resource?'?resource='+encodeURIComponent(view.resource):'';
  api<Overview>(root+'/retention-overview'+filter).then(data=>{if(live)OV(data)}).catch(e=>{if(live)OE(msg(e))});return()=>{live=false};},[api,view.resource,revision]);
 const change=(next:View)=>{applySaved.current=false;V(next);P(0)};
 useRefreshData(()=>{F(x=>x+1);if(!lock.current)VR(x=>x+1)});
 useEffect(()=>{let live=true;L(true);R([]);LE('');const params=new URLSearchParams({offset:String(page*view.page_size),limit:String(view.page_size),state:view.state,sort:view.sort,search:query.trim()});if(view.resource)params.set('resource',view.resource);
  api<Row[]>(root+'/retention?'+params).then(data=>{if(live&&Array.isArray(data))R(data)}).catch(e=>{if(live)LE(msg(e))}).finally(()=>{if(live)L(false)});return()=>{live=false};},[api,page,view,query,revision]);
 useEffect(()=>{let live=true;S(null);api<View>(root+'/retention-view').then(data=>{if(live){S(data);if(applySaved.current){V(data);P(0);applySaved.current=false}}}).catch(e=>{if(live)E(msg(e))});return()=>{live=false};},[api,viewRev]);
 useEffect(()=>{let live=true;H(null);HE('');if(historyId!==null)api<Event[]>(root+'/retention/'+historyId+'/history').then(data=>{if(live)H(data)}).catch(e=>{if(live)HE(msg(e))});return()=>{live=false};},[api,historyId,revision]);
 async function save(e:FormEvent){e.preventDefault();if(lock.current||loading||loadError)return;if(draft.description.trim().length<3)return;lock.current=true;B(true);E('');N('');
  try{const value={...draft,description:draft.description.trim()};await api(root+'/retention'+(edit?'/'+edit.id:''),edit?'PATCH':'POST',edit?{...value,expected_updated_at:edit.updated_at}:value);J(null);D(blank);F(x=>x+1);P(0);N('Advisory record saved. No data was deleted and no hold was enforced.');}catch(e){E(msg(e));F(x=>x+1)}finally{B(false);lock.current=false}}
 async function persist(reset=false){if(!saved||lock.current)return;lock.current=true;B(true);E('');N('');try{const next=await api<View>(root+'/retention-view','PUT',{settings:reset?defaults:view,expected:saved});S(next);change(next);N(reset?'Saved view reset.':'Personal view saved.');}catch(e){E(msg(e));S(null)}finally{B(false);lock.current=false}}
 return <section className="cw cw-card" aria-label="Advisory retention rules" style={{marginTop:16}}>
  <h2>Advisory retention rules</h2><p>Record reviewed retention preferences. <strong>No deletion or hold enforcement occurs.</strong> Existing hold flags cannot be removed through this editor, even when a rule is disabled.</p>
  {overview&&overview.resource===view.resource&&<p role="status"><strong>{overview.resource?labels[overview.resource]:'All resource types'}</strong>: {overview.total} total · {overview.enabled} enabled · {overview.disabled} disabled · {overview.protected_flags} protected hold flags. Counts ignore search, status filters and pagination.</p>}
  {overviewError&&<p role="alert">Could not load rule totals: {overviewError}</p>}
  <div className="cw-actions"><label>Search rules <input type="search" maxLength={191} value={query} onChange={e=>{Q(e.target.value);P(0)}} placeholder="Resource, description or reviewer"/></label>
   <label>Resource filter <select value={view.resource??''} onChange={e=>change({...view,resource:(e.target.value||null) as View['resource']})}><option value="">All resource types</option>{Object.entries(labels).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
   <label>Advisory status <select value={view.state} onChange={e=>change({...view,state:e.target.value as View['state']})}><option value="all">All rules</option><option value="enabled">Advisory enabled</option><option value="disabled">Advisory disabled</option><option value="hold">Hold flag on record</option></select></label>
   <label>Sort <select value={view.sort} onChange={e=>change({...view,sort:e.target.value as View['sort']})}><option value="newest">Recently updated</option><option value="resource">Resource</option><option value="days">Shortest retention first</option></select></label>
   <label>Rows per page <select value={view.page_size} onChange={e=>change({...view,page_size:Number(e.target.value) as View['page_size']})}>{[10,25,50].map(n=><option key={n}>{n}</option>)}</select></label></div>
  <details><summary>Personal rule settings</summary><p>Save filters, sort, and page size for your HR account. Search text is not stored.</p><button type="button" disabled={busy||!saved} onClick={()=>void persist()}>Save current view</button>{' '}<button type="button" disabled={busy||!saved} onClick={()=>void persist(true)}>Reset saved defaults</button>{' '}<button type="button" disabled={busy} onClick={()=>{applySaved.current=true;VR(v=>v+1)}}>Load saved view</button></details>
  <form onSubmit={save}><fieldset disabled={busy||loading||!!loadError}><legend>{edit?'Edit advisory rule':'Add an advisory rule'}</legend>
   <label>Resource <select disabled={!!edit} value={draft.resource_type} onChange={e=>D({...draft,resource_type:e.target.value as Resource})}>{Object.entries(labels).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
   <label>Retention days <input required type="number" min={1} max={36500} value={Number.isNaN(draft.retention_days)?'':draft.retention_days} onChange={e=>D({...draft,retention_days:e.target.valueAsNumber})}/></label>
   <label>Description <textarea required minLength={3} maxLength={500} value={draft.description} onChange={e=>D({...draft,description:e.target.value})}/></label>
   <label><input type="checkbox" checked={draft.enabled} onChange={e=>D({...draft,enabled:e.target.checked})}/> Advisory enabled</label>
   <label><input type="checkbox" disabled={!!edit?.legal_hold} checked={draft.legal_hold} onChange={e=>D({...draft,legal_hold:e.target.checked})}/> Record an advisory hold flag</label>
   <button type="submit">{edit?'Save rule changes':'Add advisory rule'}</button>{edit&&<button type="button" onClick={()=>{J(null);D(blank);E('')}}>Discard edit</button>}
  </fieldset></form>
  {error&&<p role="alert">{error}</p>}{notice&&<p role="status">{notice}</p>}
  <div className="cw-table-scroll"><table><thead><tr><th>Resource</th><th>Days</th><th>Advisory status</th><th>Hold flag</th><th>Description</th><th>Last reviewed</th><th>Reviewer</th><th>Actions</th></tr></thead><tbody>{rows.slice(0,view.page_size).map(r=><tr key={r.id}><td>{labels[r.resource_type]}</td><td>{r.retention_days}</td><td>{r.enabled?'Enabled':'Disabled'}</td><td>{r.legal_hold?'Recorded':'Not recorded'}</td><td>{r.description}</td><td><time dateTime={r.updated_at.replace(' ','T')+'Z'}>{new Date(r.updated_at.replace(' ','T')+'Z').toLocaleString()}</time></td><td>{r.reviewer_name??'—'}</td><td><button type="button" disabled={busy||loading} onClick={()=>{if(draft.description&&!window.confirm('Discard the current form and edit this rule?'))return;J(r);D({resource_type:r.resource_type,retention_days:r.retention_days,enabled:!!r.enabled,legal_hold:!!r.legal_hold,description:r.description});E('')}}>Edit rule</button>{' '}<button type="button" aria-pressed={historyId===r.id} onClick={()=>HI(historyId===r.id?null:r.id)}>History</button></td></tr>)}</tbody></table></div>
  {loading?<p role="status">Loading rules…</p>:loadError?<p role="alert">{loadError}</p>:!rows.length?<p>No rules match these filters.</p>:null}
  <div className="cw-actions"><button type="button" disabled={busy||loading||page===0} onClick={()=>P(i=>i-1)}>Previous rules</button><span>Rule page {page+1}</span><button type="button" disabled={busy||loading||rows.length<=view.page_size} onClick={()=>P(i=>i+1)}>Next rules</button><button type="button" disabled={busy} onClick={()=>F(r=>r+1)}>Reload rules</button></div>
  {historyId!==null&&<section aria-label="Advisory rule history"><h3>Rule history</h3><button type="button" onClick={()=>HI(null)}>Close history</button>{historyError?<p role="alert">{historyError}</p>:history===null?<p role="status">Loading history…</p>:history.length?<ul>{history.map(h=><li key={h.id}>{h.action.endsWith('.created')?'Rule recorded':'Rule reviewed'}{h.changed_fields?' ('+h.changed_fields+')':''} · {h.actor??'HR account'} · <time dateTime={h.created_at}>{h.created_at}</time></li>)}</ul>:<p>No history recorded.</p>}</section>}
 </section>;
}
