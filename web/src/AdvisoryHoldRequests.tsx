import {useEffect,useRef,useState,type FormEvent} from 'react';
import {useRefreshData} from './useRefreshData';

type Api=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
const BASE='/import-privacy-controls';
const CONFIG={
 holds:{title:'Advisory retention-hold requests',kind:'hold',warning:'These requests do not enforce deletion holds.',
        categories:{employee_records:'Employee records',candidate_records:'Candidate records'},category:'resource',targetLabel:'Record ID',text:'Reason',limit:1000,
        requested:'phase38.hold.requested',edited:'phase57.hold.edited',approved:'phase38.hold.approved',rejected:'phase38.hold.rejected',cancelled:'phase38.hold.cancelled'},
 exports:{title:'Employee data-export reviews',kind:'export review',warning:'No files are generated, permissions changed or employee data released.',
          categories:{profile:'Profile',attendance:'Attendance',leave:'Leave',payroll:'Payroll',documents:'Documents'},category:'scope',targetLabel:'Employee ID',text:'Purpose',limit:500,
          requested:'phase38.export.requested',edited:'phase58.export.edited',approved:'phase38.export.approved',rejected:'phase38.export.rejected',cancelled:'phase38.export.cancelled'},
} as const;
type Mode=keyof typeof CONFIG;
type Status='Pending'|'Approved'|'Rejected'|'Cancelled';
type View={category:string|null;queue:'all'|'mine'|'review';status:Status|'All';sort:'newest'|'oldest';page_size:10|25|50;date_from:string|null;date_to:string|null};
type WireView=Omit<View,'category'>&{resource?:string|null;scope?:string|null};
type Core={id:number;status:Status;requested_by:number;requester_name:string|null;reviewer_name:string|null;reviewed_at:string|null;created_at:string};
type Wire=Core&({resource_type:string;resource_id:number;reason:string}|{employee_id:number;export_scope:string;purpose:string});
type Row=Core&{category:string;target:number;text:string};
type Event={id:number;action:string;actor:string|null;created_at:string;decision_note:string};
type Totals={total:number;pending:number;ready_for_review:number;my_pending:number;approved:number;rejected:number;cancelled:number};
type Action={type:'edit'|'review';row:Row};
const DEFAULT:View={category:null,queue:'all',status:'All',sort:'newest',page_size:25,date_from:null,date_to:null};
const message=(e:unknown)=>e instanceof Error?e.message:'The request could not be completed.';
const timestamp=(v?:string|null)=>v?new Date(/(?:Z|[+-]\d\d:\d\d)$/.test(v)?v:v.replace(' ','T')+'Z').toLocaleString():'—';

function pack(row:Pick<Row,'category'|'target'|'text'>,mode:Mode){
 return mode==='holds'?{resource_type:row.category,resource_id:row.target,reason:row.text}:
                      {export_scope:row.category,employee_id:row.target,purpose:row.text};
}
function unpack(wire:Wire):Row{
 return 'resource_type' in wire?{...wire,category:wire.resource_type,target:wire.resource_id,text:wire.reason}:
                                  {...wire,category:wire.export_scope,target:wire.employee_id,text:wire.purpose};
}
function fromWire(v:WireView,mode:Mode):View{
 const {resource,scope,...settings}=v;
 return {...settings,category:(mode==='holds'?resource:scope)??null};
}
function toWire(v:View,mode:Mode):WireView{
 const {category,...settings}=v;
 return {...settings,[CONFIG[mode].category]:category};
}
function ReviewRegister({api,employeeId,mode}:{api:Api;employeeId:number;mode:Mode}){
 const c=CONFIG[mode],path=`${BASE}/${mode}`,categories:Readonly<Record<string,string>>=c.categories;
 const keys=Object.keys(categories),initialCategory=keys[0];
 const [rows,R]=useState<Row[]>([]),[totals,T]=useState<Totals|null>(null),[totalsError,TE]=useState('');
 const [view,V]=useState(DEFAULT),[saved,S]=useState<View|null>(null),[viewError,VE]=useState(''),[loadSaved,LS]=useState(0);
 const [page,P]=useState(0),[input,I]=useState(''),[search,X]=useState(''),[rev,F]=useState(0),[loading,L]=useState(true),[listError,LE]=useState('');
 const [category,C]=useState(initialCategory),[target,N]=useState(''),[text,U]=useState('');
 const [action,A]=useState<Action|null>(null),[decision,D]=useState<'Approved'|'Rejected'|'Cancelled'|''>(''),[note,O]=useState('');
 const [detail,K]=useState<Row|null>(null),[history,H]=useState<Event[]|null>(null),[historyError,HE]=useState('');
 const [busy,B]=useState(false),[error,E]=useState(''),[notice,M]=useState('');
 const lock=useRef(false),initial=useRef(true),focus=useRef<HTMLHeadingElement>(null);
 const datesValid=(!view.date_from||!view.date_to||view.date_from<=view.date_to)&&
  [view.date_from,view.date_to].every(d=>!d||(d>='2000-01-01'&&d<='2100-12-31'));
 useRefreshData(()=>{F(v=>v+1);if(!lock.current)LS(v=>v+1)});
 useEffect(()=>{let live=true;S(null);VE('');api<WireView>(path+'-view').then(r=>{if(live){const v=fromWire(r,mode);S(v);if(initial.current){V(v);P(0);initial.current=false}}}).catch(e=>{if(live)VE(message(e))});return()=>{live=false}},[api,path,mode,loadSaved]);
 useEffect(()=>{let live=true;TE('');api<Totals>(path+'-overview').then(r=>{if(live)T(r)}).catch(e=>{if(live){T(null);TE(message(e))}});return()=>{live=false}},[api,path,rev]);
 useEffect(()=>{
  let live=true;LE('');R([]);
  if(!datesValid){L(false);return}
  L(true);
  const params=new URLSearchParams({offset:String(page*view.page_size),limit:String(view.page_size),queue:view.queue,status:view.status,sort:view.sort,search});
  if(view.category)params.set(c.category,view.category);
  if(view.date_from)params.set('date_from',view.date_from);
  if(view.date_to)params.set('date_to',view.date_to);
  api<Wire[]>(`${path}?${params}`).then(r=>{if(live)R(r.map(unpack))}).catch(e=>{if(live)LE(message(e))}).finally(()=>{if(live)L(false)});
  return()=>{live=false};
 },[api,path,c.category,page,view,search,rev,datesValid]);
 const detailId=detail?.id;
 useEffect(()=>{
  let live=true;H(null);HE('');
  if(detailId!==undefined)Promise.all([api<Wire>(`${path}/${detailId}`),api<Event[]>(`${path}/${detailId}/history`)])
   .then(([r,h])=>{if(live){K(unpack(r));H(h)}}).catch(e=>{if(live)HE(message(e))});
  return()=>{live=false};
 },[api,path,detailId,rev]);
 useEffect(()=>{if(action)focus.current?.focus()},[action]);
 function change(next:View){initial.current=false;V(next);P(0)}
 function reset(){A(null);C(initialCategory);N('');U('');D('');O('')}
 function start(row:Row,type:Action['type']){
  if(lock.current||((action||text||target)&&!window.confirm('Discard the unsaved form?')))return;
  A({row,type});U(type==='edit'?row.text:'');O('');D(row.requested_by===employeeId?'Cancelled':'');E('');M('');
 }
 async function submit(e:FormEvent){
  e.preventDefault();
  if(lock.current||loading||listError)return;
  const reviewing=action?.type==='review';
  if(reviewing?(!decision||note.trim().length<3):text.trim().length<5)return;
  if(!action&&(!Number.isSafeInteger(Number(target))||Number(target)<1))return;
  if(reviewing&&!window.confirm(decision==='Cancelled'?'Cancel this request and retain its history?':`Record this independent decision? ${c.warning}`))return;
  const data=reviewing?{status:decision,note:note.trim(),expected:pack(action.row,mode)}:action?
   {...(mode==='holds'?{reason:text.trim()}:{purpose:text.trim()}),expected:pack(action.row,mode)}:pack({category,target:Number(target),text:text.trim()},mode);
  lock.current=true;B(true);E('');M('');
  try{
   await api(path+(action?'/'+action.row.id:''),reviewing?'PATCH':action?'PUT':'POST',data);
   if(!action)P(0);
   M(reviewing?`Decision recorded. ${c.warning}`:action?`Pending ${c.text.toLowerCase()} updated.`:'Review request recorded.');
   reset();F(v=>v+1);
  }catch(e){E(message(e));F(v=>v+1)}finally{lock.current=false;B(false)}
 }
 async function persist(resetPrefs=false){
  if(!saved||lock.current||(!resetPrefs&&!datesValid))return;
  lock.current=true;B(true);VE('');M('');
  try{const result=fromWire(await api<WireView>(path+'-view','PUT',{settings:toWire(resetPrefs?DEFAULT:view,mode),expected:toWire(saved,mode)}),mode);S(result);change(result);M(resetPrefs?'Saved defaults reset.':'Personal review view saved.')}
  catch(e){VE(message(e));S(null)}finally{lock.current=false;B(false)}
 }
 const titles:Record<string,string>={[c.requested]:'Requested',[c.edited]:`${c.text} edited`,[c.approved]:'Approval recorded',[c.rejected]:'Rejected',[c.cancelled]:'Cancelled'};
 return <section className="cw cw-card" aria-label={c.title} style={{marginTop:16}}>
  <h2>{c.title}</h2>
  <p>Record independent HR decisions only. <strong>{c.warning}</strong> Use record IDs, not personal record contents or credentials.</p>
  {totals&&<p role="status">All {c.kind} requests: {totals.total} total · {totals.pending} pending · {totals.ready_for_review} awaiting your review · {totals.my_pending} of your own pending · {totals.approved} approvals recorded · {totals.rejected} rejected · {totals.cancelled} cancelled</p>}
  {totalsError&&<p role="alert">{totalsError}</p>}
  <form className="cw-actions" onSubmit={e=>{e.preventDefault();X(input.trim());P(0)}}>
   <label>Search {c.kind} requests <input type="search" maxLength={191} value={input} onChange={e=>I(e.target.value)} placeholder={`#Request ID, ${c.targetLabel}, ${c.text.toLowerCase()} or requester`}/></label>
   <button type="submit">Search requests</button><button type="button" onClick={()=>{I('');X('');change(DEFAULT)}}>Clear search and filters</button>
  </form>
  <div className="cw-actions">
   <label>Review queue <select value={view.queue} onChange={e=>{const queue=e.target.value as View['queue'];change({...view,queue,status:queue==='review'?'Pending':view.status})}}><option value="all">All requests</option><option value="mine">My requests</option><option value="review">Awaiting my review</option></select></label>
   <label>Status <select disabled={view.queue==='review'} value={view.status} onChange={e=>change({...view,status:e.target.value as View['status']})}>{['All','Pending','Approved','Rejected','Cancelled'].map(v=><option key={v}>{v}</option>)}</select></label>
   <label>{mode==='holds'?'Resource filter':'Scope filter'} <select value={view.category??''} onChange={e=>change({...view,category:e.target.value||null})}><option value="">All {mode==='holds'?'resources':'scopes'}</option>{Object.entries(categories).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
   <label>Recorded date from <input type="date" min="2000-01-01" max={view.date_to??'2100-12-31'} value={view.date_from??''} onChange={e=>change({...view,date_from:e.target.value||null})}/></label>
   <label>Recorded date to <input type="date" min={view.date_from??'2000-01-01'} max="2100-12-31" value={view.date_to??''} onChange={e=>change({...view,date_to:e.target.value||null})}/></label>
   <label>Sort <select value={view.sort} onChange={e=>change({...view,sort:e.target.value as View['sort']})}><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></label>
   <label>Rows per page <select value={view.page_size} onChange={e=>change({...view,page_size:Number(e.target.value) as View['page_size']})}><option value={10}>10</option><option value={25}>25</option><option value={50}>50</option></select></label>
  </div>
  {!datesValid&&<p role="alert">Choose an ordered date range between 2000 and 2100.</p>}
  <details><summary>Personal {mode==='holds'?'hold review':c.kind} settings</summary><p>Save filters, date range and paging defaults for your account only. Search text is not saved.</p>
   <button type="button" disabled={busy||!saved||!datesValid} onClick={()=>void persist()}>Save current view</button>{' '}<button type="button" disabled={busy||!saved} onClick={()=>void persist(true)}>Reset saved defaults</button>{' '}<button type="button" disabled={busy} onClick={()=>{initial.current=true;LS(v=>v+1)}}>Load saved view</button>{viewError&&<p role="alert">{viewError}</p>}
  </details>
  <form onSubmit={submit}><h3 tabIndex={-1} ref={focus}>{action?`${action.type==='edit'?'Edit '+c.text.toLowerCase()+' for':'Review'} ${c.kind} #${action.row.id}`:`Record a ${c.kind} request`}</h3>
   <fieldset disabled={busy||loading||!!listError}>
    {action&&<p>{categories[action.row.category]} · {c.targetLabel} #{action.row.target} · Requested by {action.row.requester_name??`#${action.row.requested_by}`}</p>}
    {action?.type==='review'?<>
     <p><strong>Request {c.text.toLowerCase()}:</strong> {action.row.text}</p>
     <label>Review decision <select required value={decision} onChange={e=>D(e.target.value as typeof decision)}>{action.row.requested_by===employeeId?<option value="Cancelled">Cancel my request</option>:<><option value="">Choose a decision</option><option value="Approved">Record approval</option><option value="Rejected">Reject request</option></>}</select></label>
     <label>Decision reason <textarea required minLength={3} maxLength={600} value={note} onChange={e=>O(e.target.value)}/></label>
    </>:<>
     {!action&&<><label>{mode==='holds'?'Hold resource':'Export scope'} <select value={category} onChange={e=>C(e.target.value)}>{Object.entries(categories).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label><label>{c.targetLabel} <input required type="number" min={1} step={1} value={target} onChange={e=>N(e.target.value)}/></label></>}
     <label>{mode==='holds'?'Advisory hold reason':'Review purpose'} <textarea required minLength={5} maxLength={c.limit} value={text} onChange={e=>U(e.target.value)}/></label>
    </>}
    <button type="submit">{action?.type==='review'?'Record review decision':action?`Save ${c.text.toLowerCase()}`:`Add ${c.kind} request`}</button>{' '}
    {action&&<button type="button" onClick={()=>{reset();E('')}}>Discard changes</button>}
   </fieldset>
  </form>
  {error&&<p role="alert">{error}</p>}{notice&&<p role="status">{notice}</p>}
  <div className="cw-table-scroll"><table><thead><tr><th>Request</th><th>Record and {c.text.toLowerCase()}</th><th>Requester</th><th>Status</th><th>Action by</th><th>Actions</th></tr></thead><tbody>{rows.slice(0,view.page_size).map(r=><tr key={r.id}>
   <td>#{r.id}<br/><time dateTime={r.created_at}>{r.created_at.slice(0,10)}</time></td><td>{categories[r.category]} · #{r.target}<br/>{r.text}</td><td>{r.requester_name??`#${r.requested_by}`}</td><td>{r.status}</td><td>{r.reviewer_name??'—'}</td>
   <td>{r.status==='Pending'&&(r.requested_by===employeeId?<><button type="button" disabled={busy} onClick={()=>start(r,'edit')}>Edit {c.text.toLowerCase()}</button>{' '}<button type="button" disabled={busy} onClick={()=>start(r,'review')}>Cancel request</button>{' '}</>:<><button type="button" disabled={busy} onClick={()=>start(r,'review')}>Review request</button>{' '}</>)}<button type="button" aria-pressed={detailId===r.id} onClick={()=>K(detailId===r.id?null:r)}>Details &amp; history</button></td>
  </tr>)}</tbody></table></div>
  {loading?<p role="status">Loading requests…</p>:listError?<p role="alert">{listError}</p>:!rows.length&&datesValid?<p>No requests match this view.</p>:null}
  <div className="cw-actions"><button type="button" disabled={busy||loading||page===0} onClick={()=>P(p=>p-1)}>Previous requests</button><span>Page {page+1}</span><button type="button" disabled={busy||loading||rows.length<=view.page_size} onClick={()=>P(p=>p+1)}>Next requests</button><button type="button" disabled={busy} onClick={()=>F(v=>v+1)}>Reload requests</button></div>
  {detail&&<section aria-label="Review request history"><h3>History for {c.kind} #{detail.id}</h3><button type="button" onClick={()=>K(null)}>Close history</button>{historyError?<p role="alert">{historyError}</p>:history===null?<p role="status">Loading history…</p>:history.length?<ul>{history.map(e=><li key={e.id}>{titles[e.action]??'Request updated'} · {e.actor??'HR account'} · {timestamp(e.created_at)}{e.decision_note&&<><br/><strong>Decision reason:</strong> {e.decision_note}</>}</li>)}</ul>:<p>No audit history recorded.</p>}</section>}
 </section>;
}

export function AdvisoryHoldRequests(props:{api:Api;employeeId:number}){return <ReviewRegister {...props} mode="holds"/>}
export function EmployeeExportReviews(props:{api:Api;employeeId:number}){return <ReviewRegister {...props} mode="exports"/>}
