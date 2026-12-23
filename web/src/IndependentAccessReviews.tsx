import {useEffect,useRef,useState,type FormEvent} from 'react';
import {useRefreshData} from './useRefreshData';

type Api=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
const ROOT='/governance-controls';
const RESOURCES={
 employee_records:'Employee records',candidate_records:'Candidate records',payroll_records:'Payroll records',
 attendance_records:'Attendance records',employee_documents:'Employee documents',audit_records:'Audit records',
} as const;
type Resource=keyof typeof RESOURCES;
type Status='Pending'|'Approved'|'Rejected'|'Cancelled';
type Draft={resource_type:Resource;purpose:string};
type Row=Draft&{id:number;requester_id:number;requester_name:string|null;reviewer_id:number|null;reviewer_name:string|null;status:Status;decision_note:string;reviewed_at:string|null;created_at:string};
type View={status:Status|'All';queue:'all'|'mine'|'review';sort:'newest'|'oldest';page_size:10|25|50;resource:Resource|null};
type Summary={total:number;pending:number;ready_for_review:number;my_pending:number;approved:number;rejected:number;cancelled:number};
type Event={id:number;action:string;changed_fields:string;actor:string|null;created_at:string};
type Action={row:Row;type:'edit'|'decision'};
const DEFAULT:View={status:'All',queue:'all',sort:'newest',page_size:25,resource:null};
const EMPTY:Draft={resource_type:'employee_records',purpose:''};
const message=(e:unknown)=>e instanceof Error?e.message:'The request could not be completed.';
const snapshot=(r:Row):Draft=>({resource_type:r.resource_type,purpose:r.purpose});
const stamp=(v?:string|null)=>v?(new Date(v.endsWith('Z')||/[+-]\d\d:\d\d$/.test(v)?v:v.replace(' ','T')+'Z').toLocaleString()):'—';
const eventTitle:Record<string,string>={'phase37.access.created':'Request recorded','phase56.access.edited':'Request edited','phase37.access.approved':'Approved for review purposes','phase37.access.rejected':'Rejected','phase37.access.cancelled':'Cancelled'};

export function IndependentAccessReviews({api,employeeId}:{api:Api;employeeId:number}){
 const [rows,R]=useState<Row[]>([]),[summary,Y]=useState<Summary|null>(null),[summaryError,YE]=useState('');
 const [view,V]=useState<View>(DEFAULT),[saved,S]=useState<View|null>(null),[viewError,SE]=useState('');
 const [page,P]=useState(0),[input,I]=useState(''),[search,X]=useState(''),[refresh,F]=useState(0),[loadView,LV]=useState(0);
 const [loading,L]=useState(true),[busy,B]=useState(false),[loadError,LE]=useState(''),[error,E]=useState(''),[notice,N]=useState('');
 const [draft,D]=useState<Draft>(EMPTY),[action,A]=useState<Action|null>(null),[decision,Q]=useState<'Approved'|'Rejected'|'Cancelled'|''>(''),[note,O]=useState('');
 const [detail,DE]=useState<Row|null>(null),[events,H]=useState<Event[]|null>(null),[historyError,HE]=useState('');
 const lock=useRef(false),useSaved=useRef(true),focus=useRef<HTMLHeadingElement>(null);

 useRefreshData(()=>{F(n=>n+1);if(!lock.current)LV(n=>n+1)});
 useEffect(()=>{
  let active=true;S(null);SE('');
  api<View>(ROOT+'/access-view').then(r=>{if(active){S(r);if(useSaved.current){V(r);P(0);useSaved.current=false}}})
   .catch(e=>{if(active)SE(message(e))});
  return()=>{active=false};
 },[api,loadView]);
 useEffect(()=>{
  let active=true;YE('');
  api<Summary>(ROOT+'/access-overview').then(r=>{if(active)Y(r)}).catch(e=>{if(active){Y(null);YE(message(e))}});
  return()=>{active=false};
 },[api,refresh]);
 useEffect(()=>{
  let active=true;L(true);R([]);LE('');
  const query=new URLSearchParams({offset:String(page*view.page_size),limit:String(view.page_size),status:view.status,queue:view.queue,sort:view.sort,search});
  if(view.resource)query.set('resource',view.resource);
  api<Row[]>(`${ROOT}/access?${query}`).then(r=>{if(active)R(r)})
   .catch(e=>{if(active)LE(message(e))}).finally(()=>{if(active)L(false)});
  return()=>{active=false};
 },[api,page,view,search,refresh]);
 const detailId=detail?.id;
 useEffect(()=>{
  let active=true;H(null);HE('');
  if(detailId!==undefined)Promise.all([api<Row>(`${ROOT}/access/${detailId}`),api<Event[]>(`${ROOT}/access/${detailId}/history`)])
   .then(([row,history])=>{if(active){DE(row);H(history)}})
   .catch(e=>{if(active)HE(message(e))});
  return()=>{active=false};
 },[api,detailId,refresh]);
 useEffect(()=>{if(action)focus.current?.focus()},[action]);

 function changeView(value:View){useSaved.current=false;V(value);P(0)}
 function selectAction(row:Row,type:Action['type']){
  if(lock.current||loading)return;
  if((action||draft.purpose)&&!window.confirm('Discard the unsaved form?'))return;
  A({row,type});D(type==='edit'?snapshot(row):EMPTY);O('');Q(row.requester_id===employeeId?'Cancelled':'');E('');N('');
 }
 function clearAction(){A(null);D(EMPTY);O('');Q('')}
 async function submit(e:FormEvent){
  e.preventDefault();
  if(lock.current||loading||!!loadError)return;
  const deciding=action?.type==='decision';
  if(deciding&&(decision===''||note.trim().length<3))return;
  if(!deciding&&draft.purpose.trim().length<5)return;
  if(deciding&&!window.confirm(decision==='Cancelled'?'Cancel the request and retain its history?':'Record this independent decision? It will not grant access or export any records.'))return;
  const method=deciding?'PATCH':action?'PUT':'POST';
  const payload=deciding?{status:decision,note:note.trim(),expected:snapshot(action.row)}:
   {...draft,purpose:draft.purpose.trim(),...(action?{expected:snapshot(action.row)}:{})};
  lock.current=true;B(true);E('');N('');
  try{
   await api(ROOT+'/access'+(action?'/'+action.row.id:''),method,payload);
   const result=deciding?(decision==='Cancelled'?'Request cancelled.':'Decision recorded. No permissions or exports changed.'):action?'Pending request updated.':'Access review request recorded.';
   clearAction();F(n=>n+1);
   if(!action)P(0);
   N(result);
  }catch(e){E(message(e));F(n=>n+1)}
  finally{lock.current=false;B(false)}
 }
 async function saveView(reset=false){
  if(!saved||lock.current)return;
  lock.current=true;B(true);SE('');N('');
  try{
   const result=await api<View>(ROOT+'/access-view','PUT',{settings:reset?DEFAULT:view,expected:saved});
   S(result);changeView(result);N(reset?'Personal review defaults reset.':'Personal review view saved.');
  }catch(e){SE(message(e));S(null)}
  finally{lock.current=false;B(false)}
 }

 return <section className="cw cw-card" aria-label="Independent data-access reviews" style={{marginTop:16}}>
  <h2>Independent data-access reviews</h2>
  <p>Record an access purpose and a decision from a different HR administrator. <strong>Approval does not grant access or export records.</strong> Do not paste passwords, personal document contents or record data into this register.</p>
  {summary&&<p role="status">{summary.total} total · {summary.pending} pending · {summary.ready_for_review} awaiting your review · {summary.my_pending} of your own pending · {summary.approved} approved · {summary.rejected} rejected · {summary.cancelled} cancelled</p>}
  {summaryError&&<p role="alert">Could not load totals: {summaryError}</p>}
  <form className="cw-actions" onSubmit={e=>{e.preventDefault();X(input.trim());P(0)}}>
   <label>Search access reviews <input type="search" maxLength={191} value={input} onChange={e=>I(e.target.value)} placeholder="Request number, purpose, requester or reviewer"/></label>
   <button type="submit">Search reviews</button>{' '}
   <button type="button" onClick={()=>{I('');X('');changeView(DEFAULT)}}>Clear search and filters</button>
  </form>
  <div className="cw-actions">
   <label>Queue <select value={view.queue} onChange={e=>{const queue=e.target.value as View['queue'];changeView({...view,queue,status:queue==='review'?'Pending':view.status})}}>
    <option value="all">All requests</option><option value="mine">My requests</option><option value="review">Awaiting my review</option></select></label>
   <label>Status <select value={view.status} disabled={view.queue==='review'} onChange={e=>changeView({...view,status:e.target.value as View['status']})}>
    {['All','Pending','Approved','Rejected','Cancelled'].map(value=><option key={value}>{value}</option>)}</select></label>
   <label>Resource filter <select value={view.resource??''} onChange={e=>changeView({...view,resource:(e.target.value||null) as View['resource']})}>
    <option value="">All resource types</option>{Object.entries(RESOURCES).map(([key,label])=><option value={key} key={key}>{label}</option>)}</select></label>
   <label>Sort <select value={view.sort} onChange={e=>changeView({...view,sort:e.target.value as View['sort']})}><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></label>
   <label>Rows per page <select value={view.page_size} onChange={e=>changeView({...view,page_size:Number(e.target.value) as View['page_size']})}><option value={10}>10</option><option value={25}>25</option><option value={50}>50</option></select></label>
  </div>
  <details><summary>Personal review settings</summary>
   <p>Save the current queue, status, resource filter, sort and rows per page for your own HR account. Search text and request data are not saved in these settings.</p>
   <button type="button" disabled={busy||!saved} onClick={()=>void saveView()}>Save current view</button>{' '}
   <button type="button" disabled={busy||!saved} onClick={()=>void saveView(true)}>Reset saved defaults</button>{' '}
   <button type="button" disabled={busy} onClick={()=>{useSaved.current=true;LV(n=>n+1)}}>Load saved view</button>
   {viewError&&<p role="alert">{viewError}</p>}
  </details>
  <form onSubmit={submit}>
   <h3 tabIndex={-1} ref={focus}>{action?.type==='decision'?`Decision on request #${action.row.id}`:action?`Edit request #${action.row.id}`:'Record a review request'}</h3>
   <fieldset disabled={busy||loading||!!loadError}>
    {action?.type==='decision'?<>
     <p><strong>{RESOURCES[action.row.resource_type]}</strong> requested by {action.row.requester_name??`#${action.row.requester_id}`}. Review this purpose before deciding:</p>
     <p>{action.row.purpose}</p>
     <label>Decision <select required value={decision} onChange={e=>Q(e.target.value as typeof decision)}>
      {action.row.requester_id===employeeId?<option value="Cancelled">Cancel my request</option>:<><option value="" disabled>Choose a decision</option><option value="Approved">Approve review record</option><option value="Rejected">Reject request</option></>}</select></label>
     <label>Decision reason <textarea required minLength={3} maxLength={600} value={note} onChange={e=>O(e.target.value)}/></label>
    </>:<>
     <label>Resource <select value={draft.resource_type} onChange={e=>D({...draft,resource_type:e.target.value as Resource})}>{Object.entries(RESOURCES).map(([key,label])=><option value={key} key={key}>{label}</option>)}</select></label>
     <label>Access purpose <textarea required minLength={5} maxLength={500} value={draft.purpose} onChange={e=>D({...draft,purpose:e.target.value})} placeholder="Describe why the review is needed. Do not include record contents."/></label>
    </>}
    <button type="submit">{action?.type==='decision'?'Record decision':action?'Save request changes':'Add review request'}</button>{' '}
    {action&&<button type="button" onClick={()=>{clearAction();E('')}}>Discard changes</button>}
   </fieldset>
  </form>
  {error&&<p role="alert">{error}</p>}{notice&&<p role="status">{notice}</p>}
  <div className="cw-table-scroll"><table>
   <thead><tr><th>Request</th><th>Resource and purpose</th><th>Requester</th><th>Status</th><th>Action by</th><th>Actions</th></tr></thead>
   <tbody>{rows.slice(0,view.page_size).map(r=><tr key={r.id}>
    <td>#{r.id}<br/>{stamp(r.created_at)}</td><td><strong>{RESOURCES[r.resource_type]}</strong><br/>{r.purpose}</td>
    <td>{r.requester_name??`#${r.requester_id}`}{r.requester_id===employeeId?' (you)':''}</td><td>{r.status}</td><td>{r.reviewer_name??'—'}</td>
    <td>{r.status==='Pending'&&(r.requester_id===employeeId?<><button type="button" disabled={busy||loading} onClick={()=>selectAction(r,'edit')}>Edit request</button>{' '}<button type="button" disabled={busy||loading} onClick={()=>selectAction(r,'decision')}>Cancel request</button>{' '}</>:<><button type="button" disabled={busy||loading} onClick={()=>selectAction(r,'decision')}>Review request</button>{' '}</>)}
     <button type="button" aria-pressed={detailId===r.id} onClick={()=>DE(detailId===r.id?null:r)}>Details &amp; history</button></td>
   </tr>)}</tbody></table></div>
  {loading?<p role="status">Loading access reviews…</p>:loadError?<p role="alert">{loadError}</p>:!rows.length?<p>No requests match this view.</p>:null}
  <div className="cw-actions"><button type="button" disabled={busy||loading||page===0} onClick={()=>P(p=>p-1)}>Previous reviews</button><span>Review page {page+1}</span>
   <button type="button" disabled={busy||loading||rows.length<=view.page_size} onClick={()=>P(p=>p+1)}>Next reviews</button>
   <button type="button" disabled={busy} onClick={()=>F(v=>v+1)}>Reload reviews</button></div>
  {detail&&<section aria-label="Access review history">
   <h3>Details and history for request #{detail.id}</h3><button type="button" onClick={()=>DE(null)}>Close history</button>
   {!historyError&&events!==null&&detail.status!=='Pending'&&<p>{detail.status} by {detail.reviewer_name??'HR account'} on {stamp(detail.reviewed_at)}. <strong>Reason:</strong> {detail.decision_note}</p>}
   {historyError?<p role="alert">{historyError}</p>:events===null?<p role="status">Loading history…</p>:events.length?<ul>{events.map(h=><li key={h.id}>{eventTitle[h.action]??'Review updated'}{h.changed_fields?' ('+h.changed_fields+')':''} · {h.actor??'HR account'} · {stamp(h.created_at)}</li>)}</ul>:<p>No audit events recorded.</p>}
  </section>}
 </section>
}
