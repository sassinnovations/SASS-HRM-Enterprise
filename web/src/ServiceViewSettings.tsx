import {useCallback,useEffect,useRef,useState,type FormEvent,type ReactNode} from 'react';
import {Settings2} from 'lucide-react';
import {defaultServiceView,fieldsFor,sameView,type ServiceModule,type ViewSettings} from './serviceViewOptions';
import './service-view-settings.css';

type API=<T>(path:string,method?:string,body?:unknown)=>Promise<T>;
const message=(error:unknown)=>error instanceof Error?error.message:'Could not load or save settings.';
export function useServiceView(module:ServiceModule,api:API){
 const path='/services/view-settings/'+module;
 const [saved,setSaved]=useState<ViewSettings|null>(null),[draft,setDraft]=useState<ViewSettings|null>(null);
 const [loading,setLoading]=useState(true),[saving,setSaving]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState('');
 const seq=useRef(0),locked=useRef(false);
 const reload=useCallback(async()=>{
  if(locked.current)return;
  const id=++seq.current;setLoading(true);setError('');setNotice('');
  try{const result=await api<ViewSettings>(path);if(seq.current===id){setSaved(result);setDraft(result)}}
  catch(e){if(seq.current===id){setSaved(null);setDraft(null);setError(message(e))}}
  finally{if(seq.current===id)setLoading(false)}
 },[api,path]);
 useEffect(()=>{void reload();return()=>{seq.current++}},[reload]);
 const apply=async(value:ViewSettings)=>{
  if(!saved||loading||locked.current)return false;
  if(sameView(value,saved)){setDraft(saved);setError('');return true}
  locked.current=true;const id=++seq.current;setSaving(true);setError('');setNotice('');
  try{
   const result=await api<ViewSettings>(path,'PUT',{settings:value,expected:saved});
   if(seq.current!==id)return false;
   setSaved(result);setDraft(result);setNotice('Your default view was saved.');
   return true;
  }catch(e){if(seq.current===id)setError(message(e));return false}
  finally{locked.current=false;if(seq.current===id)setSaving(false)}
 };
 return {module,view:saved??defaultServiceView(module),saved,draft,setDraft,loading,saving,error,notice,reload,apply};
}
export function ServiceViewSettings({title,state,isHR,onApply}:{title:string;state:ReturnType<typeof useServiceView>;isHR:boolean;onApply:()=>void}){
 const {module,draft,setDraft,loading,saving,error,notice,reload,apply,saved}=state;
 const defaults=defaultServiceView(module);
 const submit=async(e:FormEvent)=>{e.preventDefault();if(draft&&await apply(draft))onApply()};
 const reset=async()=>{if(await apply(defaults))onApply()};
 return <details className="service-view-settings"><summary><Settings2 size={17} aria-hidden="true"/> {title} view settings</summary>
  <p>Set the view that opens for your account. These settings don’t change records, permissions, or company policy.</p>
  {error&&<div role="alert"><p>{error}</p><button className="btn outline" type="button" disabled={loading||saving} onClick={()=>void reload()}>Reload settings</button></div>}
  {loading&&<p role="status">Loading saved view…</p>}
  {notice&&<p role="status">{notice}</p>}
  {draft&&saved&&!loading&&<form onSubmit={submit}>
   <div className="service-view-fields">{fieldsFor(module,isHR).map(field=><label key={field.key}>{field.label}
    <select disabled={saving} value={draft[field.key]} onChange={e=>{const value=e.target.value;setDraft(prev=>prev?{...prev,[field.key]:value}:prev)}}>
     {field.choices.map(([value,label])=><option key={value} value={value}>{label}</option>)}
    </select></label>)}</div>
   <div className="button-pair"><button type="submit" className="btn primary" disabled={saving||sameView(draft,saved)}>{saving?'Saving…':'Save my defaults'}</button>
    <button type="button" className="btn outline" disabled={saving||sameView(draft,saved)} onClick={()=>setDraft(saved)}>Discard edits</button>
    <button type="button" className="btn outline" disabled={saving||sameView(saved,defaults)&&sameView(draft,saved)} onClick={()=>void reset()}>Restore defaults</button></div>
  </form>}
 </details>
}

export function ServiceViewScope({module,api,children}:{module:ServiceModule;api:API;children:(state:ReturnType<typeof useServiceView>)=>ReactNode}){
 const state=useServiceView(module,api);
 return <>{children(state)}</>;
}
