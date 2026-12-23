import {useEffect,useRef,useState,type FormEvent} from 'react';
import {useRefreshData} from './useRefreshData';

type Api=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
const BASE='/report-quality';
const names={missing_work_details:'Missing department, designation or location',missing_work_email:'Missing work email',missing_join_date:'Missing joining date'} as const;
type Rule=keyof typeof names;
type View={run_rule:Rule|'all';history_rule:Rule|null;result:'all'|'findings'|'clear'|'empty';page_size:10|25|50};
type Count={id:number;rule_code:Rule;checked_count:number;failed_count:number;finished_at?:string|null};
const DEFAULT:View={run_rule:'all',history_rule:null,result:'all',page_size:25};
const msg=(e:unknown)=>e instanceof Error?e.message:'The request could not be completed.';
export function DatabaseQualityChecks({api}:{api:Api}){
 const [view,V]=useState(DEFAULT),[saved,S]=useState<View|null>(null),[viewVersion,VV]=useState(0),[viewError,VE]=useState('');
 const [history,H]=useState<Count[]>([]),[latest,R]=useState<Count[]>([]),[page,P]=useState(0),[revision,F]=useState(0);
 const [loading,L]=useState(true),[listError,LE]=useState(''),[busy,B]=useState(false),[error,E]=useState('');
 const lock=useRef(false),initial=useRef(true);
 function change(next:View){initial.current=false;V(next);P(0)}
 useRefreshData(()=>{F(v=>v+1);if(!lock.current)VV(v=>v+1)});
 useEffect(()=>{let live=true;S(null);VE('');api<View>(BASE+'/check-view').then(r=>{if(live){S(r);if(initial.current){V(r);P(0);initial.current=false}}}).catch(e=>{if(live)VE(msg(e))});return()=>{live=false}},[api,viewVersion]);
 useEffect(()=>{
  let live=true;L(true);LE('');H([]);
  const params=new URLSearchParams({offset:String(page*view.page_size),limit:String(view.page_size),result:view.result});
  if(view.history_rule)params.set('rule',view.history_rule);
  api<Count[]>(BASE+'/checks?'+params).then(r=>{if(live)H(r)}).catch(e=>{if(live)LE(msg(e))}).finally(()=>{if(live)L(false)});
  return()=>{live=false};
 },[api,page,view.history_rule,view.result,view.page_size,revision]);
 async function run(e:FormEvent){
  e.preventDefault();if(lock.current)return;
  lock.current=true;B(true);E('');R([]);
  try{
   const result=view.run_rule==='all'?await api<Count[]>(BASE+'/checks-batch','POST'):[await api<Count>(BASE+'/checks','POST',{rule_code:view.run_rule})];
   R(result);P(0);F(n=>n+1);
  }catch(e){E(msg(e));F(n=>n+1)}finally{lock.current=false;B(false)}
 }
 async function persist(reset=false){
  if(!saved||lock.current)return;
  lock.current=true;B(true);VE('');
  try{const next=await api<View>(BASE+'/check-view','PUT',{expected:saved,settings:reset?DEFAULT:view});S(next);change(next)}
  catch(e){VE(msg(e));S(null)}finally{lock.current=false;B(false)}
 }
 const outcome=(r:Count)=>r.checked_count===0?'No eligible accounts':r.failed_count>0?'Findings recorded':'No findings';
 return <section className="cw cw-card" aria-label="Data quality checks" style={{marginTop:16}}>
  <h2>Run database data-quality checks</h2><p>Check active, non-deleted employee accounts. Results are counts only and do not modify profiles. One account can appear in more than one check.</p>
  <form onSubmit={run}><fieldset disabled={busy}><label>Check to run <select value={view.run_rule} onChange={e=>change({...view,run_rule:e.target.value as View['run_rule']})}>
   <option value="all">All checks</option>{Object.entries(names).map(([key,name])=><option key={key} value={key}>{name}</option>)}
  </select></label> <button type="submit">{view.run_rule==='all'?'Run all checks':'Run check'}</button></fieldset></form>
  {error&&<p role="alert">{error}</p>}
  {latest.length>0&&<div role="status"><h3>Latest result</h3><ul>{latest.map(r=><li key={r.id}>{names[r.rule_code]}: {r.failed_count} flagged of {r.checked_count} checked · {outcome(r)}</li>)}</ul></div>}
  <div className="cw-actions">
   <label>History check <select value={view.history_rule??''} onChange={e=>change({...view,history_rule:(e.target.value||null) as View['history_rule']})}><option value="">All checks</option>{Object.entries(names).map(([key,name])=><option key={key} value={key}>{name}</option>)}</select></label>
   <label>History result <select value={view.result} onChange={e=>change({...view,result:e.target.value as View['result']})}><option value="all">All results</option><option value="findings">With findings</option><option value="clear">No findings</option><option value="empty">No eligible accounts</option></select></label>
   <label>Rows per page <select value={view.page_size} onChange={e=>change({...view,page_size:Number(e.target.value) as View['page_size']})}><option value={10}>10</option><option value={25}>25</option><option value={50}>50</option></select></label>
  </div>
  <details><summary>Personal check settings</summary><p>Save the default check, history filters and page size for your own HR account. No employee data is saved in your settings.</p>
   <button type="button" disabled={busy||!saved} onClick={()=>void persist()}>Save current view</button>{' '}
   <button type="button" disabled={busy||!saved} onClick={()=>void persist(true)}>Reset saved defaults</button>{' '}
   <button type="button" disabled={busy} onClick={()=>{initial.current=true;VV(n=>n+1)}}>Load saved view</button>
   {viewError&&<p role="alert">{viewError}</p>}
  </details>
  <div className="cw-table-scroll"><table><thead><tr><th>Check</th><th>Checked</th><th>Flagged</th><th>Result</th><th>Finished</th></tr></thead>
   <tbody>{history.slice(0,view.page_size).map(r=><tr key={r.id}><td>{names[r.rule_code]??r.rule_code}</td><td>{r.checked_count}</td><td>{r.failed_count}</td><td>{outcome(r)}</td><td>{r.finished_at??'—'}</td></tr>)}</tbody>
  </table></div>
  {loading?<p role="status">Loading check history…</p>:listError?<p role="alert">{listError}</p>:!history.length?<p>No runs match the filters.</p>:null}
  <div className="cw-actions"><button type="button" disabled={loading||busy||page===0} onClick={()=>P(n=>n-1)}>Previous runs</button><span>History page {page+1}</span>
   <button type="button" disabled={loading||busy||history.length<=view.page_size} onClick={()=>P(n=>n+1)}>Next runs</button>
   <button type="button" disabled={busy} onClick={()=>F(v=>v+1)}>Reload history</button></div>
 </section>;
}
