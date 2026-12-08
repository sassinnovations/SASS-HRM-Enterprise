import {useEffect,useRef,useState} from 'react';
import {ArrowRight,ListTodo,ClipboardCheck,Headset} from 'lucide-react';
import {useRefreshData} from './useRefreshData';
type Api=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
type Snooze={action_key:string;snoozed_until:string};
const actions=[{key:'tasks',label:'HR tasks',sub:'Assignments, due dates and comments',Icon:ListTodo},{key:'onboarding',label:'Onboarding',sub:'New-joiner checklists and templates',Icon:ClipboardCheck},{key:'helpdesk',label:'HR helpdesk',sub:'Support tickets and conversations',Icon:Headset}];
function utcMillis(s:string){return Date.parse(s.replace(' ','T')+(s.endsWith('Z')?'':'Z'));}
export function ActionShortcuts({api,navigate}:{api:Api;navigate:(page:string)=>void}){
 const [rows,setRows]=useState<Snooze[]>([]),[loading,setLoading]=useState(true),[error,setError]=useState(''),[busy,setBusy]=useState(false),[version,setVersion]=useState(0),[hours,setHours]=useState(24),[clock,setClock]=useState(Date.now());
 const locked=useRef(false);
 const refresh=()=>{if(!locked.current){setLoading(true);setVersion(v=>v+1)}};
 useRefreshData(refresh);
 useEffect(()=>{const timer=window.setInterval(()=>setClock(Date.now()),15000);return()=>window.clearInterval(timer)},[]);
 useEffect(()=>{let active=true;setLoading(true);setError('');api<Snooze[]>('/workspace/action-snoozes').then(data=>{if(active)setRows(data)}).catch(e=>{if(active){setRows([]);setError(String(e))}}).finally(()=>{if(active)setLoading(false)});return()=>{active=false}},[api,version]);
 async function change(key:string,restore:boolean){if(locked.current||loading||error)return;locked.current=true;setBusy(true);try{await api('/workspace/action-snoozes/'+key,restore?'DELETE':'PUT',restore?undefined:{hours});setLoading(true);setVersion(v=>v+1)}catch(e){setError(String(e)+' — refresh before retrying.')}finally{locked.current=false;setBusy(false)}}
 const active=new Map(rows.filter(r=>utcMillis(r.snoozed_until)>clock).map(r=>[r.action_key,r.snoozed_until]));
 return <div className="wc-panel"><h3>Open a workflow</h3><p>Temporarily hide a shortcut from your personal Action Center. Tasks, deadlines and notifications are unchanged.</p><label>Snooze duration <select disabled={busy||loading} value={hours} onChange={e=>setHours(Number(e.target.value))}><option value={1}>1 hour</option><option value={24}>1 day</option><option value={168}>7 days</option></select></label> <button className="wc-outline" disabled={busy||loading} onClick={refresh}>Refresh shortcuts</button>{error&&<p role="alert" className="wc-error">{error}</p>}{loading&&<p role="status">Loading shortcut settings…</p>}
 <div className="wc-actions">{actions.filter(a=>!active.has(a.key)).map(a=><div key={a.key}><button onClick={()=>navigate(a.key)}><a.Icon/><span><strong>{a.label}</strong><small>{a.sub}</small></span><ArrowRight/></button><button className="wc-outline" disabled={busy||loading||!!error} onClick={()=>void change(a.key,false)}>Snooze {a.label}</button></div>)}</div>
 {!!active.size&&<details open><summary>Snoozed shortcuts ({active.size})</summary>{actions.filter(a=>active.has(a.key)).map(a=><div className="wc-detail" key={a.key}><span>{a.label} · until {new Date(utcMillis(active.get(a.key)!)).toLocaleString()}</span><button className="wc-outline" disabled={busy||loading||!!error} onClick={()=>void change(a.key,true)}>Restore</button></div>)}</details>}</div>
}
