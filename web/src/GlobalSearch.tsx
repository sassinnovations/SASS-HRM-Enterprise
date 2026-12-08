import {hrmFetch} from './apiTransport';
import {FormEvent, useCallback, useEffect, useState, useRef} from 'react';
import {ArrowRight, Bookmark, Search, Trash2} from 'lucide-react';
import {useRefreshData} from './useRefreshData';
import './global-search.css';

type SearchRow={id:number;category:string;title:string;context:string;status:string;page:string};
type Saved={id:number;query:string;category:string;created_at:string};
type Review={saved_search_id:number;frequency:'daily'|'weekly';enabled:boolean;last_checked_at:string|null;next_review_at:string|null;due:boolean};
type SearchPage={items:SearchRow[];total:number;offset:number;limit:number;max_per_category:number};
const API=(import.meta.env.VITE_API_URL||'').replace(/\/$/,'')+'/api';
const CATEGORIES=[
 ['all','All records'],['people','People'],['tasks','HR tasks'],['leave','Leave'],
 ['helpdesk','HR helpdesk'],['expenses','Expenses'],['policies','Policies'],
 ['announcements','Announcements'],['recruitment','Recruitment'],['requests','Request Desk'],
] as const;
async function call<T>(path:string,method='GET',payload?:unknown):Promise<T>{
 const token=sessionStorage.getItem('sass_token');
 const response=await hrmFetch(API+path,{method,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`}:{})},
   ...(payload===undefined?{}:{body:JSON.stringify(payload)}),cache:'no-store'});
 if(!response.ok){const body=await response.json().catch(()=>null);throw Error(typeof body?.detail==='string'?body.detail:`Search request failed (HTTP ${response.status})`)}
 return response.json();
}
export function GlobalSearch({navigate,role}:{navigate:(page:string)=>void;role:string}){
 const [q,setQ]=useState('');const [category,setCategory]=useState('all');
 const [submitted,setSubmitted]=useState('');const [currentCategory,setCurrentCategory]=useState('all');
 const [page,setPage]=useState(0);const [searchRevision,setSearchRevision]=useState(0);const resultsVersion=useRef(0);const [results,setResults]=useState<SearchPage|null>(null);
 const [saved,setSaved]=useState<Saved[]>([]);const [busy,setBusy]=useState(false);
 const [reviews,setReviews]=useState<Review[]>([]);const [reviewReady,setReviewReady]=useState(false);const [reviewBusy,setReviewBusy]=useState(false);const reviewLock=useRef(false);const reviewVersion=useRef(0);
 const [message,setMessage]=useState('');const [error,setError]=useState('');
 const loadSaved=useCallback(async()=>{
  try{setSaved(await call<Saved[]>('/search/saved'))}catch(e){setError((e as Error).message)}
 },[]);
 const loadReviews=useCallback(async()=>{
  const version=++reviewVersion.current;
  try{const items=await call<Review[]>('/search/reviews');if(version===reviewVersion.current){setReviews(items);setReviewReady(true)}}catch(e){if(version===reviewVersion.current){setReviewReady(false);setError((e as Error).message)}}
 },[]);
 async function updateReview(item:Saved,frequency:'daily'|'weekly',enabled:boolean){
  if(reviewLock.current||!reviewReady)return;reviewLock.current=true;setReviewBusy(true);++reviewVersion.current;setError('');setMessage('');
  try{await call('/search/reviews/'+item.id,'PUT',{frequency,enabled});await loadReviews();setMessage('Manual review preference saved')}
  catch(e){setError((e as Error).message);await loadReviews()}finally{reviewLock.current=false;setReviewBusy(false)}
 }
 async function runReview(item:Saved){
  if(reviewLock.current||!reviewReady)return;reviewLock.current=true;setReviewBusy(true);++reviewVersion.current;setError('');setMessage('');
  try{const result=await call<Review & {matching_records:number}>('/search/reviews/'+item.id+'/check','POST');await loadReviews();openSaved(item);setMessage(`Manual review: ${result.matching_records} matching authorized records (capped per category)`)}
  catch(e){setError((e as Error).message);await loadReviews()}finally{reviewLock.current=false;setReviewBusy(false)}
 }
 const loadResults=useCallback(async()=>{
  if(!submitted)return;
  const version=++resultsVersion.current;setBusy(true);setError('');setResults(null);
  try{
   const p=new URLSearchParams({q:submitted,category:currentCategory,offset:String(page*20),limit:'20'});
   const data=await call<SearchPage>('/search/records?'+p.toString());if(version===resultsVersion.current)setResults(data);
  }catch(e){if(version===resultsVersion.current){setError((e as Error).message);setResults(null)}}finally{if(version===resultsVersion.current)setBusy(false)}
 },[submitted,currentCategory,page,searchRevision]);
 useEffect(()=>{void loadSaved();void loadReviews()},[loadSaved,loadReviews]);
 useEffect(()=>{void loadResults();return()=>{++resultsVersion.current}},[loadResults]);
 useRefreshData(()=>Promise.all([loadSaved(),loadResults(),loadReviews()]));
 function onSubmit(e:FormEvent){e.preventDefault();setMessage('');setError('');
  const term=q.trim();if(term.length<2){setError('Enter at least 2 characters to search');return}
  ++resultsVersion.current;setPage(0);setSubmitted(term);setCurrentCategory(category);setSearchRevision(x=>x+1);
 }
 function openSaved(item:Saved){setQ(item.query);setCategory(item.category);
  ++resultsVersion.current;setPage(0);setSubmitted(item.query);setCurrentCategory(item.category);setSearchRevision(x=>x+1);setMessage('');setError('')}
 async function save(){const term=q.trim();if(term.length<2){setError('Enter at least two characters');return}
  try{await call('/search/saved','POST',{query:term,category});await loadSaved();setMessage('Saved to your private searches');setError('')}
  catch(e){setError((e as Error).message)}
 }
 async function remove(id:number){if(reviewLock.current)return;reviewLock.current=true;setReviewBusy(true);++reviewVersion.current;try{await call('/search/saved/'+id,'DELETE');await Promise.all([loadSaved(),loadReviews()]);setMessage('Saved search removed');setError('')}
  catch(e){setError((e as Error).message)}finally{reviewLock.current=false;setReviewBusy(false)}}
 const accessible=role==='employee'?CATEGORIES.filter(([id])=>id!=='recruitment'):CATEGORIES;
 return <section className="hr-search-page">
  <div className="hr-search-intro"><div className="hr-search-icon"><Search size={22}/></div><div>
    <span className="eyebrow">WORKSPACE / RECORD FINDER</span><h1>Global HR search</h1>
    <p>Find authorized HR records across modules, without opening each page separately. Results respect your account permissions.</p>
  </div></div>
  <form className="hr-search-form" onSubmit={onSubmit}>
   <label className="hr-search-field">Search records
    <input type="search" aria-label="Search HR records" autoComplete="off" maxLength={80} placeholder="Employee name, task title, request status…" value={q} onChange={e=>setQ(e.target.value)}/>
   </label>
   <label className="hr-search-filter">Category
    <select aria-label="Search category" value={category} onChange={e=>setCategory(e.target.value)}>{accessible.map(([key,label])=><option key={key} value={key}>{label}</option>)}</select>
   </label>
   <button type="submit" className="hr-search-primary" disabled={busy||q.trim().length<2}><Search size={16}/> Search</button>
   <button type="button" className="hr-search-secondary" disabled={saved.length>=8||q.trim().length<2} onClick={()=>void save()}><Bookmark size={16}/> Save search</button>
  </form>
  <div className="hr-search-saved"><h2>My saved searches <span>{saved.length}/8</span></h2>
   {saved.length?<div className="hr-search-chips">{saved.map(item=><span key={item.id} className="hr-search-chip"><button type="button" onClick={()=>openSaved(item)}>{item.query} <small>· {CATEGORIES.find(([k])=>k===item.category)?.[1]||item.category}</small></button><button type="button" aria-label={'Remove saved search '+item.query} title="Remove saved search" disabled={reviewBusy} onClick={()=>void remove(item.id)}><Trash2 size={13}/></button></span>)}</div>:<p>No saved searches yet. Save frequent searches for faster access next time.</p>}
  </div>
  <section className="hr-search-saved"><h2>My manual search reviews</h2><p>Set daily or weekly review intervals. No automatic searches, emails or alerts are sent. Review status updates on refresh or after checking.</p>
   {!reviewReady&&<p>Review preferences are unavailable. <button type="button" disabled={reviewBusy} onClick={()=>void loadReviews()}>Retry</button></p>}
   {saved.filter(item=>role!=='employee'||item.category!=='recruitment').map(item=>{const r=reviews.find(x=>x.saved_search_id===item.id);return <div key={item.id} className="hr-search-review-row"><strong>{item.query}</strong><label>Review interval <select aria-label={'Review interval for '+item.query} disabled={!reviewReady||reviewBusy} value={r?.enabled?r.frequency:'off'} onChange={e=>{const v=e.target.value;void updateReview(item,v==='weekly'?'weekly':v==='daily'?'daily':r?.frequency||'daily',v!=='off')}}><option value="off">Off</option><option value="daily">Daily</option><option value="weekly">Weekly</option></select></label><span>{r?.enabled?(r.due?'Review due':r.next_review_at?'Next: '+new Date(r.next_review_at).toLocaleString():'Not yet reviewed'):'Disabled'}</span><button type="button" className="hr-search-secondary" disabled={!reviewReady||reviewBusy||!r?.enabled} onClick={()=>void runReview(item)}>Review now</button></div>})}
  </section>
  {error&&<p className="hr-search-error" role="alert">{error}</p>}
  {message&&<p className="hr-search-success" role="status">{message}</p>}
  <div className="hr-search-results"><div className="hr-search-results-header"><div><h2>Search results</h2><p>{busy?'Searching authorized records…':results?`${results.total} matching records${results.max_per_category?' · up to 60 recent matches per category':''}`:'Enter a search to find records you can access.'}</p></div></div>
   {busy&&<p role="status">Loading results…</p>}
   {!busy&&results&&(!results.items.length?<div className="hr-search-empty">No records match this search. Try another phrase or category.</div>:
    <div className="hr-search-list">{results.items.map(row=><button type="button" key={row.category+'-'+row.id} className="hr-search-result" onClick={()=>navigate(row.page)} title={'Open '+row.category+' module'}><span className="hr-search-category">{row.category}</span><span className="hr-search-detail"><strong>{row.title}</strong><small>{row.context}{row.status?' · '+row.status:''}</small><small>Record #{row.id} · Open module to review details</small></span><ArrowRight size={18}/></button>)}</div>)}
   {!busy&&results&&results.total>20&&<div className="hr-search-paging"><button disabled={page===0} onClick={()=>setPage(p=>p-1)}>Previous</button><span>Page {page+1} / {Math.ceil(results.total/20)}</span><button disabled={(page+1)*20>=results.total} onClick={()=>setPage(p=>p+1)}>Next</button></div>}
  </div>
  <p className="hr-search-privacy">Search includes summary fields only. Private messages, leave reasons, passwords, salary data and medical details are not searched or returned. Some modules open at their main list, rather than at a specific record.</p>
 </section>;
}
