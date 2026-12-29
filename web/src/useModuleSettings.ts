import {useEffect,useRef,useState} from 'react';
import {useRefreshData} from './useRefreshData';

export type SettingsSnapshot<T>={settings:T;updated_at:string|null;source:string};
type Scalar=string|number|boolean;
type SettingValue=Scalar|readonly Scalar[];
type Flat<T>={ [K in keyof T]: SettingValue };
function equalSetting(a:SettingValue,b:SettingValue):boolean{
 return Object.is(a,b)||(Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((value,index)=>Object.is(value,b[index])));
}

export function changedSettings<T extends Flat<T>>(base:T, next:T):(keyof T)[]{
 return (Object.keys(base) as (keyof T)[]).filter(key=>!equalSetting(base[key],next[key]));
}
export function mergeSettings<T extends Flat<T>>(base:T,draft:T,latest:T){
 const fields=changedSettings(base,draft);
 const conflicts=fields.filter(key=>!equalSetting(base[key],latest[key])&&!equalSetting(draft[key],latest[key]));
 const settings={...latest};
 for(const key of fields)settings[key]=draft[key];
 return {conflicts,settings};
}
export const parseSettingNumber=(value:string)=>value.trim()===''?NaN:Number(value);
export const displaySettingNumber=(value:number)=>Number.isFinite(value)?value:'';

type Options<T>={defaults:T;read:()=>Promise<SettingsSnapshot<T>>;write:(form:T)=>Promise<SettingsSnapshot<T>>;
 enabled?:boolean;canSave?:boolean;validate:(value:T)=>boolean;success:string;
 confirmUnchanged?:boolean;persistDefaults?:boolean};

export function useModuleSettings<T extends Flat<T>>({defaults,read,write,enabled=true,canSave=true,validate,success,
 confirmUnchanged=false,persistDefaults=false}:Options<T>){
 const [saved,setSaved]=useState<SettingsSnapshot<T>|null>(null);
 const [base,setBase]=useState<T|null>(null);
 const [form,setForm]=useState(defaults);
 const [loading,setLoading]=useState(enabled),[saving,setSaving]=useState(false);
 const [error,setError]=useState(''),[notice,setNotice]=useState('');
 const [blocked,setBlocked]=useState(false);
 const version=useRef(0),writeLock=useRef(false);
 const draftBase=base??saved?.settings??defaults;
 const dirty=changedSettings(draftBase,form).length>0;
 const invalid=!validate(form);
 const conflicts=saved?mergeSettings(draftBase,form,saved.settings).conflicts:[];
 const reload=async()=>{
  if(!enabled||writeLock.current)return;
  const id=++version.current;setLoading(true);setError('');
  try {
   const snapshot=await read();
   if(version.current!==id)return;
   setSaved(snapshot);setBlocked(false);
   if(!dirty){setBase(null);setForm(snapshot.settings)}
  }catch(e){
   if(version.current===id){setError((e as Error).message);setBlocked(true)}
  }finally{if(version.current===id)setLoading(false)}
 };
 useEffect(()=>{void reload();return()=>{version.current++}},[enabled]);
 useRefreshData(reload);
 const setField=<K extends keyof T>(key:K,value:T[K])=>{
  if(!saved||loading||writeLock.current||!canSave)return;
  if(!base)setBase(saved.settings);
  setForm(old=>({...old,[key]:value}));setNotice('');
 };
 const discard=()=>{
  if(!saved||loading||writeLock.current)return;
  setForm(saved.settings);setBase(null);setNotice('');
 };
 const submit=async()=>{
  if(!enabled||!canSave||!saved||(!dirty&&!confirmUnchanged)||invalid||blocked||loading||conflicts.length||writeLock.current)return;
  const id=++version.current;writeLock.current=true;setSaving(true);setError('');setNotice('');
  try {
   const latest=await read(); // Compare with persisted values immediately before writing.
   if(version.current!==id)return;
   setSaved(latest);
   const merged=mergeSettings(draftBase,form,latest.settings);
   if(merged.conflicts.length){setError('Settings changed on the server. Discard or reconcile your draft before saving.');return;}
   if(!validate(merged.settings)){setError('Review the current values before saving.');return;}
   // A displayed default may have no stored row yet. Re-check before the first save.
   const needsWrite=changedSettings(latest.settings,merged.settings).length>0||
    (persistDefaults&&latest.source==='defaults');
   const persisted=needsWrite?await write(merged.settings):latest;
   if(version.current!==id)return;
   setSaved(persisted);setForm(persisted.settings);setBase(null);setBlocked(false);
   if(confirmUnchanged&&!dirty&&!needsWrite){
    setNotice(changedSettings(form,latest.settings).length?'Newer saved values loaded. Review the updated fields.':'All changes are already saved.');
   }else setNotice(success);
  }catch(e){if(version.current===id){setBlocked(true);setError(`${(e as Error).message} Refresh data before retrying; the server may have saved the change.`)}}
  finally{writeLock.current=false;setSaving(false)}
 };
 return {saved,form,loading,saving,error,notice,blocked,dirty,invalid,conflicts,setField,discard,submit};
}
