import {useCallback, useEffect, useRef, useState} from 'react';
import {useRefreshData} from './useRefreshData';

type Balance = {type:string; entitled:number; used:number; remaining:number};
type Load = {year:number; rows?:Balance[]; error?:string};
type Api = <T>(path:string)=>Promise<T>;

export function leaveDateInZone(timeZone:string, now=new Date()):string {
  const parts = new Intl.DateTimeFormat('en-CA',{timeZone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now);
  return ['year','month','day'].map(key=>parts.find(part=>part.type===key)?.value).join('-');
}

export function leaveOverlaps(row:{start_date:string;end_date:string}, from:string, to:string) {
  return (!from||row.end_date>=from)&&(!to||row.start_date<=to);
}

export function LeaveBalances({zone,active,requestYears=[],api,refreshKey}:{refreshKey?:string;zone:string;active:string[];requestYears?:number[];api:Api}) {
  const current = Number(leaveDateInZone(zone).slice(0,4));
  const [selected,setSelected]=useState<number|null>(null);
  const year=selected??current;
  const [load,setLoad]=useState<Load>();
  const seq=useRef(0);
  const refresh=useCallback(async()=>{
    const id=++seq.current;
    setLoad({year});
    try {
      const rows=await api<Balance[]>(`/leave/balances/me?year=${year}`);
      if(id===seq.current)setLoad({year,rows});
    } catch {
      if(id===seq.current)setLoad({year,error:'Could not load your leave balances.'});
    }
  },[api,year,refreshKey]);
  useEffect(()=>{void refresh();return ()=>{seq.current++}},[refresh]);
  useRefreshData(refresh);
  const result=load?.year===year?load:undefined;
  const rows=result?.rows?.filter(row=>row.used>0||active.includes(row.type));
  return <section className="section-card" aria-label="My leave balances">
    <div className="section-heading"><h3>My leave balances</h3></div>
    <div className="section-body leave-balances-body"><label className="field">Calendar year
      <select value={year} onChange={e=>setSelected(Number(e.target.value)===current?null:Number(e.target.value))}>
        {[...new Set([current-1,current,current+1,year,...requestYears])].filter(y=>Number.isInteger(y)&&y>=1900&&y<=9999).sort((a,b)=>a-b).map(y=><option key={y} value={y}>{y}{y===current?' (current year)':''}</option>)}
      </select>
    </label>
    <p className="helper-note">Uses the current allowance for every year. Only approved days are deducted. These estimates do not include accrual or carryover.</p>
    {result?.error?<p role="alert">{result.error} <button className="btn outline" type="button" onClick={()=>void refresh()}>Retry</button></p>
      :!rows?<p role="status">Loading balances…</p>
      :rows.length===0?<p>No balance or approved days for this year.</p>
      :<div className="metric-line">{rows.map(row=><div key={row.type}><span>{row.type}{active.includes(row.type)?'':' (archived)'}</span><b>{row.remaining} <small>days left</small></b><span>{row.used} approved / {row.entitled} allowed</span></div>)}</div>}
    </div>
  </section>
}
