import {useEffect,useState} from 'react';
import {useRefreshData} from './useRefreshData';
import './catalog-workspace.css';
type Row=Record<string,any>;
type Api=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
export function PolicyRevisionHistory({records,api}:{records:Row[];api:Api}){
 const [selected,setSelected]=useState('');const [history,setHistory]=useState<Row[]>([]);const [loading,setLoading]=useState(false);const [error,setError]=useState('');const [refresh,setRefresh]=useState(0);
 const item=records.find(r=>String(r.id)===selected);const id=item?.id;const revision=item?.revision;
 useRefreshData(()=>setRefresh(x=>x+1));
 useEffect(()=>{let current=true;setHistory([]);setError('');setLoading(Boolean(id));if(id)api<Row[]>(`/policies/${id}/revisions`).then(x=>{if(current)setHistory(x)}).catch(e=>{if(current)setError(e instanceof Error?e.message:String(e))}).finally(()=>{if(current)setLoading(false)});return()=>{current=false}},[id,revision,refresh,api]);
 return <section className="cw cw-card"><h2>Policy revision fingerprints</h2><p>Recorded SHA-256 fingerprints of policy text; not archived copies or proof of legal approval. Legacy revisions may not have recorded publication dates.</p><div className="cw-actions"><label>Policy <select value={item?selected:''} onChange={e=>{setHistory([]);setLoading(Boolean(e.target.value));setSelected(e.target.value)}}><option value="">Choose a policy</option>{records.map(r=><option key={r.id} value={r.id}>{r.title}</option>)}</select></label><button className="cw-button" type="button" disabled={!id||loading} onClick={()=>setRefresh(x=>x+1)}>Refresh</button></div>{error&&<p role="alert" className="cw-error">{error}</p>}{loading&&<p role="status">Loading history…</p>}{id&&!loading&&!error&&(history.length?<div className="cw-table-scroll"><table><thead><tr><th>Revision</th><th>Text fingerprint</th><th>Published (UTC)</th><th>Recorded</th></tr></thead><tbody>{history.map(r=><tr key={r.revision_number}><td>{r.revision_number}</td><td style={{overflowWrap:'anywhere'}}>{r.content_sha256}</td><td>{r.published_at??'Unknown (legacy)'}</td><td>{r.created_at}</td></tr>)}</tbody></table></div>:<p>No fingerprints recorded yet.</p>)}</section>
}
