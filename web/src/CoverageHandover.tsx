import {useEffect,useRef,useState,type FormEvent} from 'react';
import {useRefreshData} from './useRefreshData';

type Api=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
type Filter='all'|'open'|'overdue'|'done'|'cancelled';
type Sort='newest'|'oldest'|'due';
type View={status:Filter;sort:Sort;page_size:10|25|50};
type Plan={id:number;name:string;code:string;ends_on:string;status:string;primary_name:string|null;backup_name:string|null};
type Person={id:number;name:string;code:string;plan_role:'Primary'|'Backup'};
type Task={id:number;assignee_id:number|null;assignee:string|null;task_title:string;due_date:string|null;task_status:'open'|'done'|'cancelled';overdue:0|1};
type Overview={plan:{id:number;label:string;starts_on:string;ends_on:string;status:string};assignees:Person[];counts:{total:number;open_count:number;overdue_count:number;done_count:number;cancelled_count:number}};
type History={id:number;action:string;details:string;created_at:string;actor:string|null};
type Draft={title:string;assignee:string;due:string;original:Task|null};
const ROOT='/coverage-service-controls';
const DEFAULT:View={status:'all',sort:'newest',page_size:25};
const EMPTY:Draft={title:'',assignee:'',due:'',original:null};
const LABEL:Record<string,string>={open:'Open',done:'Completed',cancelled:'Cancelled'};
const err=(e:unknown)=>e instanceof Error?e.message:'The request could not be completed.';
const snapshot=(t:Task)=>({assignee_id:t.assignee_id,task_title:t.task_title,due_date:t.due_date});

export function CoverageHandover({api}:{api:Api}){
 const [lookup,L]=useState(''),[planPage,PP]=useState(0),[plans,PL]=useState<Plan[]>([]),[selected,S]=useState<Plan|null>(null);
 const [planLoading,planBusy]=useState(true),[planError,planFail]=useState('');
 const [overview,O]=useState<Overview|null>(null),[tasks,T]=useState<Task[]>([]),[taskLoading,TL]=useState(false),[taskError,TE]=useState(''),[overviewError,OE]=useState('');
 const [view,V]=useState<View>(DEFAULT),[saved,SV]=useState<View|null>(null),[viewError,VE]=useState('');
 const [taskInput,TI]=useState(''),[query,Q]=useState(''),[assignee,A]=useState(''),[page,P]=useState(0);
 const [draft,D]=useState<Draft>(EMPTY),[historyTask,HT]=useState<Task|null>(null),[history,H]=useState<History[]|null>(null);
 const [historyError,HE]=useState(''),[busy,B]=useState(false),[notice,N]=useState(''),[error,E]=useState('');
 const [reload,R]=useState(0),[viewReload,VR]=useState(0);
 const lock=useRef(false),applyInitialView=useRef(true);
 const path=selected?`${ROOT}/coverage/${selected.id}`:'';
 const current=overview?.plan.id===selected?.id?overview:null;
 const pathId=selected?.id;
 const refresh=()=>R(n=>n+1);
 useRefreshData(()=>{refresh();if(!lock.current)VR(n=>n+1)});
 useEffect(()=>{
  let live=true;planBusy(true);planFail('');
  const timer=window.setTimeout(()=>void api<Plan[]>(`${ROOT}/parents/coverage?search=${encodeURIComponent(lookup)}&offset=${planPage*100}`)
   .then(result=>{if(live)PL(result)}).catch(e=>{if(live){PL([]);planFail(err(e))}}).finally(()=>{if(live)planBusy(false)}),200);
  return()=>{live=false;window.clearTimeout(timer)};
 },[api,lookup,planPage,reload]);
 useEffect(()=>{
  if(lock.current)return;
  let live=true;SV(null);VE('');
  void api<View>(ROOT+'/handover-view').then(result=>{
   if(!live)return;
   SV(result);
   if(applyInitialView.current){V(result);P(0);applyInitialView.current=false}
  }).catch(e=>{if(live)VE(err(e))});
  return()=>{live=false};
 },[api,viewReload]);
 useEffect(()=>{
  if(!path)return;
  let live=true;OE('');
  api<Overview>(path+'/overview').then(r=>{if(live)O(r)}).catch(e=>{if(live){O(null);OE(err(e))}});
  return()=>{live=false};
 },[api,path,reload]);
 useEffect(()=>{
  if(!path)return;
  let live=true;TL(true);TE('');T([]);
  const params=new URLSearchParams({offset:String(page*view.page_size),limit:String(view.page_size),status:view.status,sort:view.sort,search:query});
  if(assignee)params.set('assignee_id',assignee);
  api<Task[]>(`${path}?${params}`).then(r=>{if(live)T(r)}).catch(e=>{if(live)TE(err(e))}).finally(()=>{if(live)TL(false)});
  return()=>{live=false};
 },[api,path,page,view,query,assignee,reload]);
 useEffect(()=>{
  if(!path||!historyTask)return;
  let live=true;H(null);HE('');
  api<History[]>(`${path}/${historyTask.id}/history`).then(r=>{if(live)H(r)}).catch(e=>{if(live)HE(err(e))});
  return()=>{live=false};
 },[api,path,historyTask,reload]);

 const displayed=plans.slice(0,100);
 const selectedOutsidePage=selected&&!displayed.some(plan=>plan.id===selected.id);
 function selectPlan(id:string){
  if(lock.current)return;
  const next=displayed.find(plan=>String(plan.id)===id)??(String(selected?.id)===id?selected:null);
  if(next?.id===pathId)return;
  if((draft.title||draft.original||draft.assignee||draft.due)&&!window.confirm('Discard the unsaved task and change coverage plan?'))return;
  S(next);O(null);T([]);P(0);A('');D(EMPTY);HT(null);TE('');OE('');E('');N('');
 }
 function changeView(next:View){applyInitialView.current=false;V(next);P(0)}
 async function run(method:string,url:string,body:unknown,message:string,clear=false){
  if(lock.current||!path||!current)return;
  lock.current=true;B(true);E('');N('');
  try{
   await api(url,method,body);
   if(clear)D(EMPTY);
   refresh();N(message);
  }catch(e){E(err(e));refresh()}
  finally{lock.current=false;B(false)}
 }
 function submit(e:FormEvent){
  e.preventDefault();
  if(!current||!draft.assignee||!draft.title.trim()||!draft.due)return;
  const payload={task_title:draft.title.trim(),assignee_id:Number(draft.assignee),due_date:draft.due};
  if(draft.original)void run('PATCH',`${path}/${draft.original.id}`,{...payload,expected:snapshot(draft.original)},'Task changes saved.',true);
  else{P(0);void run('POST',path,payload,'Handover task added.',true)}
 }
 function finish(t:Task,status:'done'|'cancelled'){
  if(!window.confirm(status==='done'?'Mark this task completed?':'Cancel this task? It will stay in the history.'))return;
  void run('PUT',`${path}/${t.id}`,{task_status:status,expected:snapshot(t)},status==='done'?'Task completed.':'Task cancelled.',draft.original?.id===t.id);
 }
 async function saveView(reset=false){
  if(!saved||lock.current)return;
  lock.current=true;B(true);VE('');N('');
  const settings=reset?DEFAULT:view;
  try{
   const persisted=await api<View>(ROOT+'/handover-view','PUT',{settings,expected:saved});
   SV(persisted);changeView(persisted);N(reset?'Saved defaults reset.':'Personal view saved.');
  }catch(e){VE(err(e));SV(null)}
  finally{lock.current=false;B(false)}
 }
 return <section className="cw cw-card" aria-label="Coverage handover tasks" style={{marginTop:16}}>
  <h2>Coverage handover tasks</h2>
  <p>HR can assign and reassign tasks to the current primary or backup employee. Completed and cancelled tasks stay in the plan history.</p>
  <div className="cw-actions">
   <label>Search coverage plans <input type="search" value={lookup} maxLength={191} placeholder="Plan name, ID, employee or code" onChange={e=>{L(e.target.value);PP(0)}}/></label>
   <label>Coverage plan <select value={selected?.id??''} onChange={e=>selectPlan(e.target.value)} disabled={busy||planLoading}>
    <option value="">Choose a coverage plan</option>
    {selectedOutsidePage&&<option value={selected.id}>{selected.name} (#{selected.id})</option>}
    {displayed.map(p=><option key={p.id} value={p.id}>{p.name} · {p.code} to {p.ends_on} (#{p.id})</option>)}
   </select></label>
   <button type="button" aria-label="Previous coverage plans" disabled={busy||planLoading||planPage===0} onClick={()=>PP(n=>n-1)}>Previous plans</button>
   <button type="button" aria-label="Next coverage plans" disabled={busy||planLoading||plans.length<=100} onClick={()=>PP(n=>n+1)}>Next plans</button>
  </div>
  {planLoading&&<p role="status">Loading coverage plans…</p>}
  {!planLoading&&!displayed.length&&!planError&&<p>No matching coverage plans.</p>}
  {planError&&<p role="alert">{planError} <button type="button" onClick={refresh}>Retry plan search</button></p>}
  <details>
   <summary>Personal view settings</summary>
   <p>Save the current status filter, sort order and rows per page for your HR account. No plan or organization rules are changed.</p>
   <button type="button" disabled={busy||!saved} onClick={()=>void saveView()}>Save current view</button>{' '}
   <button type="button" disabled={busy||!saved} onClick={()=>void saveView(true)}>Reset saved defaults</button>{' '}
   <button type="button" disabled={busy} onClick={()=>{applyInitialView.current=true;VR(n=>n+1)}}>Load saved view</button>
   {viewError&&<p role="alert">{viewError}</p>}
  </details>
  <div className="cw-actions">
   <label>Task status <select value={view.status} onChange={e=>changeView({...view,status:e.target.value as Filter})}>
    <option value="all">All statuses</option><option value="open">Open</option><option value="overdue">Overdue</option><option value="done">Completed</option><option value="cancelled">Cancelled</option>
   </select></label>
   <label>Task sort <select value={view.sort} onChange={e=>changeView({...view,sort:e.target.value as Sort})}>
    <option value="newest">Newest first</option><option value="oldest">Oldest first</option><option value="due">Earliest due first</option>
   </select></label>
   <label>Rows per page <select value={view.page_size} onChange={e=>changeView({...view,page_size:Number(e.target.value) as View['page_size']})}>
    <option value={10}>10</option><option value={25}>25</option><option value={50}>50</option>
   </select></label>
  </div>
  {selected&&<>
   {overviewError&&<p role="alert">{overviewError}</p>}
   {current&&<p role="status"><strong>{current.plan.label}</strong> · {current.plan.status} · {current.plan.starts_on} to {current.plan.ends_on}<br/>
    {current.counts.total} total · {current.counts.open_count} open · {current.counts.overdue_count} overdue · {current.counts.done_count} completed · {current.counts.cancelled_count} cancelled</p>}
   <form onSubmit={e=>{e.preventDefault();Q(taskInput.trim());P(0)}} className="cw-actions">
    <label>Search handover tasks <input type="search" value={taskInput} maxLength={191} onChange={e=>TI(e.target.value)} placeholder="Task, assignee or employee code"/></label>
    <button type="submit">Search tasks</button>
    <button type="button" onClick={()=>{TI('');Q('');P(0);A('');changeView({...view,status:'all'})}}>Clear task filters</button>
    <label>Filter assignee <select value={assignee} onChange={e=>{A(e.target.value);P(0)}}>
     <option value="">All assignees</option>{current?.assignees.map(p=><option key={p.id} value={p.id}>{p.plan_role}: {p.name}</option>)}
    </select></label>
   </form>
   <form onSubmit={submit}><fieldset disabled={busy||!current||!current.assignees.length}>
    <legend>{draft.original?'Edit open task':'Add a handover task'}</legend>
    <div className="cw-actions">
     <label>Assign to <select required value={draft.assignee} onChange={e=>D({...draft,assignee:e.target.value})}>
      <option value="">Choose assignee</option>{current?.assignees.map(p=><option key={p.id} value={p.id}>{p.plan_role}: {p.name} ({p.code})</option>)}
     </select></label>
     <label>Task title <input required maxLength={191} value={draft.title} onChange={e=>D({...draft,title:e.target.value})}/></label>
     <label>Due date <input type="date" required min={current?.plan.starts_on} max={current?.plan.ends_on} value={draft.due} onChange={e=>D({...draft,due:e.target.value})}/></label>
     <button type="submit">{draft.original?'Save task changes':'Add task'}</button>
     {draft.original&&<button type="button" onClick={()=>D(EMPTY)}>Discard edit</button>}
    </div>
   </fieldset></form>
   {current&&!current.assignees.length&&<p>No active primary or backup assignees are available. Update the coverage plan first.</p>}
   <div className="cw-table-scroll">
    <table><thead><tr><th>Handover task</th><th>Assignee</th><th>Due date</th><th>Status</th><th>Actions</th></tr></thead>
     <tbody>{tasks.slice(0,view.page_size).map(t=><tr key={t.id}>
      <td>{t.task_title}</td><td>{t.assignee??'Assignee unavailable'}</td><td>{t.due_date??'—'}</td><td>{t.overdue?'Open · Overdue':LABEL[t.task_status]}</td>
      <td>{t.task_status==='open'&&<>
       <button type="button" disabled={busy||!current} onClick={()=>D({title:t.task_title,due:t.due_date??'',assignee:current?.assignees.some(p=>p.id===t.assignee_id)?String(t.assignee_id):'',original:t})}>Edit / Reassign</button>{' '}
       <button type="button" disabled={busy||!current} onClick={()=>finish(t,'done')}>Complete</button>{' '}
       <button type="button" disabled={busy||!current} onClick={()=>finish(t,'cancelled')}>Cancel task</button>{' '}
      </>}<button type="button" aria-pressed={historyTask?.id===t.id} onClick={()=>HT(historyTask?.id===t.id?null:t)}>History</button></td>
     </tr>)}</tbody>
    </table>
   </div>
   {taskLoading?<p role="status">Loading tasks…</p>:!taskError&&!tasks.length?<p>No tasks match this view.</p>:null}
   {taskError&&<p role="alert">{taskError}</p>}
   <div className="cw-actions"><button type="button" disabled={busy||taskLoading||page===0} onClick={()=>P(n=>n-1)}>Previous tasks</button>
    <span>Task page {page+1}</span>
    <button type="button" disabled={busy||taskLoading||tasks.length<=view.page_size} onClick={()=>P(n=>n+1)}>Next tasks</button>
    <button type="button" disabled={busy} onClick={refresh}>Reload tasks</button></div>
   {historyTask&&<section aria-label="Handover task history"><h3>History: {historyTask.task_title}</h3>
    <button type="button" onClick={()=>HT(null)}>Close history</button>
    {historyError?<p role="alert">{historyError}</p>:history===null?<p role="status">Loading history…</p>:history.length?<ul>{history.map(h=><li key={h.id}>{h.action.endsWith('created')?'Created':h.action.endsWith('edited')?`Edited${h.details?' ('+h.details+')':''}`:LABEL[h.details]??'Finalized'} · {h.actor??'Former account'} · {new Date(h.created_at).toLocaleString()}</li>)}</ul>:<p>No audit events recorded for this task.</p>}
   </section>}
  </>}
  {error&&<p role="alert">{error}</p>}{notice&&<p role="status">{notice}</p>}
 </section>
}
