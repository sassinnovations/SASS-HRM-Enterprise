import {useCallback,useEffect,useRef,useState} from 'react';
import {useRefreshData} from './useRefreshData';

export type DisplayPreferences={date_format:string;density:string;reduce_motion:boolean};
const path='/me/preferences';
function applyDisplay(preferences:DisplayPreferences|null){
 const dataset=document.documentElement.dataset;
 if(!preferences){
  delete dataset.hrDensity;delete dataset.hrReduceMotion;delete dataset.hrDateFormat;
  return;
 }
 dataset.hrDensity=preferences.density.toLowerCase();
 dataset.hrReduceMotion=String(preferences.reduce_motion);
 dataset.hrDateFormat=preferences.date_format;
}
type Request=(path:string,method?:string,body?:unknown)=>Promise<DisplayPreferences>;

// App owns these account-wide values, including before My settings is opened.
export function useWorkspacePreferences(accountId:number|null,request:Request){
 const [saved,setSaved]=useState<DisplayPreferences|null>(null);
 const [loadError,setLoadError]=useState('');
 const sequence=useRef(0);
 const clear=useCallback(()=>{
  sequence.current++;applyDisplay(null);setSaved(null);setLoadError('');
 },[]);
 const reload=useCallback(async()=>{
  const token=sessionStorage.getItem('sass_token');
  if(!accountId||!token)return;
  const id=++sequence.current;
  setLoadError('');
  try{
   const next=await request(path);
   if(id!==sequence.current||token!==sessionStorage.getItem('sass_token'))return;
   applyDisplay(next);setSaved(next);
  }catch(e){
   if(id===sequence.current&&token===sessionStorage.getItem('sass_token'))setLoadError((e as Error).message);
  }
 },[accountId,request]);
 useEffect(()=>{if(accountId)void reload();else clear()},[accountId,reload,clear]);
 useRefreshData(reload);
 const save=useCallback(async(draft:DisplayPreferences)=>{
  const token=sessionStorage.getItem('sass_token');
  if(!accountId||!token)throw Error('Sign in again to save preferences.');
  ++sequence.current; // Ignore a GET already in flight while this write starts.
  const next=await request(path,'PUT',draft);
  if(token!==sessionStorage.getItem('sass_token'))throw Error('The account changed. Open My settings to try again.');
  ++sequence.current; // Ignore a GET that started while this write was in flight.
  applyDisplay(next);setSaved(next);setLoadError('');
  return next;
 },[accountId,request]);
 return {saved,loadError,reload,save,clear};
}
