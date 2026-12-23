import {useEffect,useRef,useState,type FormEvent} from 'react';
import {useRefreshData} from './useRefreshData';
type Api=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
const ROOT='/personnel-reviews', CATEGORIES=['Contact details','Employment details','Identity details','Other'] as const;
type Category=typeof CATEGORIES[number];
type Status='Submitted'|'Resolved'|'Rejected'|'Cancelled';
type Person={id:number;name:string;code:string};
type Row={id:number;data_category:Category;request_reason:string;request_status:Status;correction_reference:string|null;assigned_to:number|null;recorder_name:string|null;reviewer_name:string|null;created_at:string};
type Event={id:number;action:string;outcome:string;actor:string|null;created_at:string};
type View={status:Status|null;category:Category|null;queue:'all'|'mine'|'review';sort:'newest'|'oldest';page_size:10|25|50};
const DEFAULT:View={status:null,category:null,queue:'all',sort:'newest',page_size:25};
const snapshot=(r:Row)=>({data_category:r.data_category,request_reason:r.request_reason});
const message=(e:unknown)=>e instanceof Error?e.message:'The request could not be completed.';

export function EmployeeCorrectionReviews({api,employeeId}:{api:Api;employeeId:number}){
 const [people,PP]=useState<Person[]>([]),[query,Q]=useState(''),[peoplePage,PG]=useState(0),[peopleLoading,PL]=useState(false),[peopleError,PE]=useState(''),[person,S]=useState<Person|null>(null);
 const [rows,R]=useState<Row[]>([]),[loading,L]=useState(false),[listError,LE]=useState(''),[revision,F]=useState(0),[page,P]=useState(0);
 const [view,V]=useState(DEFAULT),[saved,SV]=useState<View|null>(null),[viewError,VE]=useState(''),[viewRev,VR]=useState(0);
 const [action,A]=useState<{row:Row;type:'edit'|'review'}|null>(null),[category,C]=useState<Category>(CATEGORIES[0]),[summary,U]=useState('');
 const [decision,D]=useState<'Resolved'|'Rejected'|'Cancelled'|''>(''),[confirmed,CF]=useState(false),[reference,RF]=useState('');
 const [historyRow,HR]=useState<Row|null>(null),[history,H]=useState<Event[]|null>(null),[historyError,HE]=useState('');
 const [busy,B]=useState(false),[error,E]=useState(''),[notice,N]=useState('');
 const lock=useRef(false),useSaved=useRef(true),formTitle=useRef<HTMLHeadingElement>(null);
 const path=person?`${ROOT}/privacy-corrections/${person.id}`:'';
 function change(next:View){useSaved.current=false;V(next);P(0)}
 useRefreshData(()=>{F(n=>n+1);if(!lock.current)VR(n=>n+1)});
 useEffect(()=>{
  let live=true;PL(true);PE('');
  const timer=window.setTimeout(()=>api<Person[]>(`${ROOT}/parents/employees?search=${encodeURIComponent(query)}&offset=${peoplePage*100}`).then(r=>{if(live)PP(r)})
   .catch(e=>{if(live){PP([]);PE(message(e))}}).finally(()=>{if(live)PL(false)}),200);
  return()=>{live=false;window.clearTimeout(timer)};
 },[api,query,peoplePage,revision]);
 useEffect(()=>{let live=true;SV(null);VE('');api<View>(ROOT+'/correction-view').then(r=>{if(live){SV(r);if(useSaved.current){V(r);P(0);useSaved.current=false}}}).catch(e=>{if(live)VE(message(e))});return()=>{live=false}},[api,viewRev]);
 useEffect(()=>{
  if(!path)return;
  let live=true;L(true);LE('');R([]);
  const params=new URLSearchParams({offset:String(page*view.page_size),limit:String(view.page_size),queue:view.queue,sort:view.sort});
  if(view.status)params.set('status',view.status);
  if(view.category)params.set('category',view.category);
  api<Row[]>(`${path}?${params}`).then(r=>{if(live)R(r)}).catch(e=>{if(live)LE(message(e))}).finally(()=>{if(live)L(false)});
  return()=>{live=false};
 },[api,path,view,page,revision]);
 useEffect(()=>{
  let live=true;H(null);HE('');
  if(path&&historyRow)api<Event[]>(`${path}/${historyRow.id}/history`).then(r=>{if(live)H(r)}).catch(e=>{if(live)HE(message(e))});
  return()=>{live=false};
 },[api,path,historyRow,revision]);
 useEffect(()=>{if(action)formTitle.current?.focus()},[action]);

 function reset(){A(null);C(CATEGORIES[0]);U('');D('');CF(false);RF('')}
 const options=people.slice(0,100);
 function select(id:string){
  if(lock.current||String(person?.id)===id)return;
  if((action||summary)&&!window.confirm('Discard the unsaved correction form?'))return;
  S(options.find(p=>String(p.id)===id)??null);P(0);R([]);HR(null);reset();E('');N('');LE('');
 }
 function start(row:Row,type:'edit'|'review'){
  if(lock.current||loading||((action||summary)&&!window.confirm('Discard the unsaved correction form?')))return;
  A({row,type});U(type==='edit'?row.request_reason:'');D(row.assigned_to===employeeId?'Cancelled':'');CF(false);RF('');E('');N('');
 }
 async function submit(e:FormEvent){
  e.preventDefault();
  if(!path||lock.current||loading||listError)return;
  const review=action?.type==='review',resolved=decision==='Resolved';
  if(review?(!decision||(resolved&&(!confirmed||!/^[A-Za-z][A-Za-z0-9_-]{0,190}$/.test(reference)))):!summary.trim())return;
  if(review&&!window.confirm(resolved?'Record the resolution? Confirm the actual correction was already completed in the source system.':'Record this decision in the review register?'))return;
  const payload=review?{request_status:decision,expected:snapshot(action.row),source_corrected:resolved&&confirmed,correction_reference:resolved?reference:''}:
   action?{request_reason:summary.trim(),expected:snapshot(action.row)}:{data_category:category,request_reason:summary.trim()};
  lock.current=true;B(true);E('');N('');
  try{
   await api(path+(action?'/'+action.row.id:''),review?'PUT':action?'PATCH':'POST',payload);
   N(review?'Decision recorded. No employee profile was changed.':action?'Pending summary updated.':'Correction request recorded.');
   if(!action)P(0);
   reset();F(n=>n+1);
  }catch(e){E(message(e));F(n=>n+1)}finally{lock.current=false;B(false)}
 }
 async function saveView(clear=false){
  if(!saved||lock.current)return;
  lock.current=true;B(true);VE('');N('');
  try{const value=await api<View>(ROOT+'/correction-view','PUT',{expected:saved,settings:clear?DEFAULT:view});SV(value);change(value);N(clear?'Saved view reset.':'Personal correction view saved.')}
  catch(e){VE(message(e));SV(null)}finally{lock.current=false;B(false)}
 }

 return <section className="cw cw-card" aria-label="Employee data correction requests" style={{marginTop:16}}>
  <h2>Employee data correction requests</h2>
  <p>HR-only register. Use a non-sensitive summary and opaque evidence reference, not raw identity information or links. <strong>Correct the source separately before recording resolution.</strong> A different HR administrator must review.</p>
  <div className="cw-actions"><label>Find employee <input type="search" maxLength={191} value={query} onChange={e=>{Q(e.target.value);PG(0)}} placeholder="Name or employee code"/></label>
   <label>Employee <select disabled={busy||peopleLoading} value={person?.id??''} onChange={e=>select(e.target.value)}><option value="">Select an employee</option>
    {person&&!options.some(p=>p.id===person.id)&&<option value={person.id}>{person.name} ({person.code})</option>}
    {options.map(p=><option key={p.id} value={p.id}>{p.name} ({p.code})</option>)}</select></label>
   <button type="button" disabled={busy||peopleLoading||peoplePage===0} onClick={()=>PG(n=>n-1)}>Previous employees</button>
   <button type="button" disabled={busy||peopleLoading||people.length<=100} onClick={()=>PG(n=>n+1)}>Next employees</button>
  </div>
  {peopleError&&<p role="alert">{peopleError}</p>}
  <div className="cw-actions">
   <label>Correction queue <select value={view.queue} onChange={e=>{const queue=e.target.value as View['queue'];change({...view,queue,status:queue==='review'?'Submitted':view.status})}}><option value="all">All requests</option><option value="mine">Recorded by me</option><option value="review">Awaiting my independent review</option></select></label>
   <label>Correction status <select value={view.status??''} disabled={view.queue==='review'} onChange={e=>change({...view,status:(e.target.value||null) as View['status']})}><option value="">All statuses</option>{['Submitted','Resolved','Rejected','Cancelled'].map(v=><option key={v}>{v}</option>)}</select></label>
   <label>Category filter <select value={view.category??''} onChange={e=>change({...view,category:(e.target.value||null) as View['category']})}><option value="">All categories</option>{CATEGORIES.map(v=><option key={v}>{v}</option>)}</select></label>
   <label>Sort requests <select value={view.sort} onChange={e=>change({...view,sort:e.target.value as View['sort']})}><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></label>
   <label>Rows per page <select value={view.page_size} onChange={e=>change({...view,page_size:Number(e.target.value) as View['page_size']})}><option value={10}>10</option><option value={25}>25</option><option value={50}>50</option></select></label>
  </div>
  <details><summary>Personal correction settings</summary><p>Save only queue and display settings for your HR account. Employee selections and summaries are not saved as preferences.</p>
   <button type="button" disabled={busy||!saved} onClick={()=>void saveView()}>Save current view</button>{' '}
   <button type="button" disabled={busy||!saved} onClick={()=>void saveView(true)}>Reset saved defaults</button>{' '}
   <button type="button" disabled={busy} onClick={()=>{useSaved.current=true;VR(v=>v+1)}}>Load saved view</button>
   {viewError&&<p role="alert">{viewError}</p>}
  </details>
  {notice&&<p role="status">{notice}</p>}{error&&<p role="alert">{error}</p>}
  {person&&<>
   <form onSubmit={submit}><h3 ref={formTitle} tabIndex={-1}>{action?`${action.type==='edit'?'Edit summary for':'Review'} request #${action.row.id}`:'Record a correction request'}</h3>
    <fieldset disabled={busy||loading||!!listError}>
     {action?.type==='review'?<>
      <p><strong>{action.row.data_category}</strong> · {action.row.request_reason}</p>
      <label>Review decision <select required value={decision} onChange={e=>D(e.target.value as typeof decision)}>{action.row.assigned_to===employeeId?<option value="Cancelled">Cancel my record</option>:<><option value="">Choose a decision</option><option value="Resolved">Record resolution</option><option value="Rejected">Reject request</option></>}</select></label>
      {decision==='Resolved'&&<><label><input type="checkbox" checked={confirmed} required onChange={e=>CF(e.target.checked)}/> I verified the source record was corrected separately.</label>
       <label>Opaque correction evidence reference <input value={reference} required maxLength={191} pattern="[A-Za-z][A-Za-z0-9_\-]*" placeholder="HR-CASE-123" onChange={e=>RF(e.target.value)}/></label></>}
     </>:<>
      {!action&&<label>Category <select value={category} onChange={e=>C(e.target.value as Category)}>{CATEGORIES.map(v=><option key={v}>{v}</option>)}</select></label>}
      <label>Non-sensitive request summary <textarea required maxLength={1000} value={summary} onChange={e=>U(e.target.value)}/></label>
     </>}
     <button type="submit">{action?.type==='review'?'Record decision':action?'Save summary':'Add correction request'}</button>{' '}
     {action&&<button type="button" onClick={()=>{reset();E('')}}>Discard changes</button>}
    </fieldset>
   </form>
   <div className="cw-table-scroll"><table><thead><tr><th>Request</th><th>Category and summary</th><th>Status</th><th>Recorded by</th><th>Review and reference</th><th>Actions</th></tr></thead><tbody>{rows.slice(0,view.page_size).map(r=><tr key={r.id}>
    <td>#{r.id}</td><td><strong>{r.data_category}</strong><br/>{r.request_reason}</td><td>{r.request_status}</td><td>{r.recorder_name??'—'}</td>
    <td>{r.reviewer_name??'—'}{r.correction_reference&&<><br/>{r.correction_reference}</>}</td><td>{r.request_status==='Submitted'&&(r.assigned_to===employeeId?
     <><button type="button" disabled={busy} onClick={()=>start(r,'edit')}>Edit summary</button>{' '}<button type="button" disabled={busy} onClick={()=>start(r,'review')}>Cancel request</button>{' '}</>:person.id!==employeeId&&<><button type="button" disabled={busy} onClick={()=>start(r,'review')}>Review request</button>{' '}</>)}
     <button type="button" aria-pressed={historyRow?.id===r.id} onClick={()=>HR(historyRow?.id===r.id?null:r)}>History</button></td>
   </tr>)}</tbody></table></div>
   {loading?<p role="status">Loading correction requests…</p>:listError?<p role="alert">{listError}</p>:!rows.length?<p>No requests match this view.</p>:null}
   <div className="cw-actions"><button type="button" disabled={busy||loading||page===0} onClick={()=>P(n=>n-1)}>Previous requests</button><span>Page {page+1}</span>
    <button type="button" disabled={busy||loading||rows.length<=view.page_size} onClick={()=>P(n=>n+1)}>Next requests</button> <button type="button" disabled={busy} onClick={()=>F(n=>n+1)}>Reload requests</button></div>
   {historyRow&&<section aria-label="Correction request history"><h3>History for request #{historyRow.id}</h3><button type="button" onClick={()=>HR(null)}>Close history</button>
    {historyError?<p role="alert">{historyError}</p>:history===null?<p role="status">Loading history…</p>:history.length?<ul>{history.map(h=><li key={h.id}>{h.action.endsWith('.created')?'Recorded':h.action.endsWith('.edited')?'Summary edited':h.outcome} · {h.actor??'HR account'} · {h.created_at}</li>)}</ul>:<p>No audit history recorded.</p>}</section>}
  </>}
 </section>;
}
