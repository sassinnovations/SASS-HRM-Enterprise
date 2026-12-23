import {useEffect,useState} from 'react';
import {useRefreshData} from './useRefreshData';
import './catalog-workspace.css';
type Row=Record<string,any>;
type Api=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
export function WorkflowHistory({kind,records,api}:{kind:'timesheets';records:Row[];api:Api}){
 const [selected,setSelected]=useState('');const [history,setHistory]=useState<Row[]>([]);const [error,setError]=useState('');const [loading,setLoading]=useState(false);const [refresh,setRefresh]=useState(0);
 const item=records.find(r=>String(r.id)===selected);const id=item?.id;const signature=item?`${item.status}|${item.hours??''}|${item.enrolled_at??''}`:'';
 useRefreshData(()=>setRefresh(v=>v+1));
 useEffect(()=>{let current=true;setHistory([]);setError('');setLoading(Boolean(id));if(id){const base='/timesheets';api<Row[]>(`${base}/${id}/history`).then(rows=>{if(current)setHistory(rows)}).catch(e=>{if(current)setError(e instanceof Error?e.message:String(e))}).finally(()=>{if(current)setLoading(false)})}return()=>{current=false}},[id,kind,signature,refresh,api]);
 return <section className="cw cw-card" aria-label="Workflow history"><h2>Timesheet revision history</h2><p>Recorded hours and lifecycle changes. Older entries may not have history.</p><div className="cw-actions"><label>Choose record <select value={item?selected:''} onChange={e=>{setHistory([]);setLoading(Boolean(e.target.value));setSelected(e.target.value)}}><option value="">Select a record</option>{records.map(r=><option key={r.id} value={r.id}>{`${r.work_day} — ${r.project} — ${r.employee_name}`}</option>)}</select></label><button className="cw-button" disabled={!id||loading} type="button" onClick={()=>setRefresh(v=>v+1)}>Refresh history</button></div>{error&&<p role="alert" className="cw-error">{error}</p>}{loading&&<p role="status">Loading history…</p>}{id&&!loading&&!error&&(!history.length?<p>No recorded history for this record.</p>:<div className="cw-table-scroll"><table><thead><tr><th>Revision</th><th>Before (h)</th><th>After (h)</th><th>Change</th><th>Recorded</th></tr></thead><tbody>{history.map(r=><tr key={r.revision_no}><td>{r.revision_no}</td><td>{r.hours_before}</td><td>{r.hours_after}</td><td>{r.change_reason}</td><td>{r.created_at}</td></tr>)}</tbody></table></div>)}</section>
}
