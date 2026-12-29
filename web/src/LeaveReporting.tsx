import {useCallback,useEffect,useRef,useState} from 'react';
import {leaveDateInZone} from './LeaveBalances';
import {useRefreshData} from './useRefreshData';
import './leave-reporting.css';

type BalanceRow={employee_id:number;employee_code:string;employee_name:string;department:string;leave_type:string;category_active:number;allowance:number;approved_days:number;pending_days:number;remaining_days:number;projected_days:number};
type Report={items:BalanceRow[];total:number;year:number};
type Api=<T>(path:string)=>Promise<T>;
export function LeaveReporting({api,zone,categories,download,refreshKey,requests}:{requests:Record<string,any>[];api:Api;zone:string;categories:string[];download:(path:string,name:string)=>Promise<void>;refreshKey:string}){
 const current=Number(leaveDateInZone(zone).slice(0,4));
 const [year,setYear]=useState(current),[yearInput,setYearInput]=useState(String(current)),[term,setTerm]=useState(''),[q,setQ]=useState(''),[category,setCategory]=useState(''),[status,setStatus]=useState('all'),[page,setPage]=useState(0);
 const [result,setResult]=useState<{key:string;data:Report}|null>(null),[error,setError]=useState(''),[busy,setBusy]=useState(false),[exporting,setExporting]=useState(false);
 const seq=useRef(0), exportLock=useRef(false), size=25;
 const params=new URLSearchParams({year:String(year),q,category}).toString();
 const key=`${params}&limit=${size}&offset=${page*size}`;
 const load=useCallback(async()=>{const id=++seq.current;setBusy(true);setError('');setResult(null);try{const data=await api<Report>(`/leave/reports/balances?${key}`);if(seq.current===id){setResult({key,data});if(page>0&&!data.items.length)setPage(0)}}catch(e){if(seq.current===id)setError((e as Error).message)}finally{if(seq.current===id)setBusy(false)}},[api,key,page,refreshKey]);
 useEffect(()=>{void load();return()=>{seq.current++}},[load]);useRefreshData(load);
 const data=result?.key===key?result.data:undefined;
 // Keep each decision separate when several requests share a category and year.
 const reviews=new Map<string,typeof requests>();
 for(const leave of requests){
  if(!['Approved','Rejected'].includes(leave.status)||Number(String(leave.start_date).slice(0,4))!==year)continue;
  const group=leave.employee_id+'-'+leave.leave_type;
  if(!reviews.has(group))reviews.set(group,[]);
  reviews.get(group)!.push(leave);
 }
 const history=(row:BalanceRow)=>{
  const entries=reviews.get(row.employee_id+'-'+row.leave_type);
  if(!entries)return '—';
  const items=entries.map(item=><div key={item.id}>{item.status}{item.decided_by_name?' by '+item.decided_by_name:''}
   <small>#{item.id} · {item.start_date}{item.start_date!==item.end_date?' – '+item.end_date:''}</small></div>);
  return items.length===1?items[0]:<details><summary>{items.length} decisions</summary>{items}</details>;
 };
 const exportFile=async(kind:'balances'|'requests')=>{if(exportLock.current)return;exportLock.current=true;setExporting(true);try{await download(`/leave/reports/${kind}/export.csv?${params}${kind==='requests'?'&status='+encodeURIComponent(status):''}`,`sass-leave-${kind}-${year}.csv`)}finally{exportLock.current=false;setExporting(false)}};
 return <section className="section-card leave-reporting" aria-label="Team leave balances and reports"><div className="section-heading"><h3>Team leave balances & reports</h3></div><div className="section-body">
  <p className="helper-note">HR sees current employees; managers see themselves and their direct reports. Historical deleted accounts are excluded from this register, not erased. Current allowances and calendar-day requests are used for every year; no accrual or carryover. Pending days are advisory and do not reduce the official remaining balance.</p>
  <form className="leave-report-filters" onSubmit={e=>{e.preventDefault();const n=Number(yearInput);if(!Number.isInteger(n)||n<1900||n>9999)return;setYear(n);setQ(term.trim());setPage(0)}}>
   <label className="field">Calendar year<input type="number" min={1900} max={9999} required value={yearInput} onChange={e=>setYearInput(e.target.value)}/></label>
   <label className="field">Employee / ID / department<input value={term} maxLength={100} onChange={e=>setTerm(e.target.value)} placeholder="Search employee"/></label>
   <label className="field">Leave category<select value={category} onChange={e=>{setCategory(e.target.value);setPage(0)}}><option value="">All categories</option>{[...new Set(categories)].sort().map(c=><option key={c}>{c}</option>)}</select></label>
   <div className="button-pair"><button className="btn outline" type="submit">Search</button><button className="btn outline" type="button" onClick={()=>{setYear(current);setYearInput(String(current));setTerm('');setQ('');setCategory('');setStatus('all');setPage(0)}}>Clear</button><button className="btn outline" type="button" onClick={()=>void load()} disabled={busy}>Refresh</button></div>
  </form>
  {error&&<p role="alert">{error}</p>}
  <div className="leave-report-table"><table><thead><tr>{['Employee','Department','Category','Allowance','Approved','Pending','Remaining','If pending approved','Decisions'].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{data?.items.map(r=><tr key={`${r.employee_id}-${r.leave_type}`}><td><strong>{r.employee_name}</strong><small>{r.employee_code}</small></td><td>{r.department||'—'}</td><td>{r.leave_type}{!r.category_active?' (archived)':''}</td><td>{r.allowance}</td><td>{r.approved_days}</td><td>{r.pending_days}</td><td>{r.remaining_days}</td><td className={r.projected_days<0?'leave-report-warning':''}>{r.projected_days}{r.projected_days<0?' (over allowance)':''}</td><td className="leave-review-history">{history(r)}</td></tr>)}{!data?.items.length&&<tr><td colSpan={9}>{error?'Report unavailable':busy||!data?'Loading…':'No matching balances'}</td></tr>}</tbody></table></div>
  <div className="button-pair leave-report-actions"><span>{data?`${data.total} matching employee/category rows · Page ${page+1}`:'—'}</span><button className="btn outline" disabled={busy||page===0} onClick={()=>setPage(p=>p-1)}>Previous</button><button className="btn outline" disabled={busy||!data||(page+1)*size>=data.total} onClick={()=>setPage(p=>p+1)}>Next</button></div>
  <div className="leave-report-filters"><label className="field">Request export status<select value={status} onChange={e=>setStatus(e.target.value)}>{['all','Pending','Approved','Rejected','Cancelled'].map(s=><option key={s} value={s}>{s==='all'?'All statuses':s}</option>)}</select></label><div className="button-pair"><button className="btn outline" disabled={exporting||busy||!data} onClick={()=>void exportFile('balances')}>Export balance CSV</button><button className="btn outline" disabled={exporting||busy||!data} onClick={()=>void exportFile('requests')}>Export request CSV</button></div></div>
  <p className="helper-note">Exports use applied employee and category filters across all pages (up to 10,000 rows). Request export omits confidential reasons and uses the request start year.</p>
 </div></section>
}
