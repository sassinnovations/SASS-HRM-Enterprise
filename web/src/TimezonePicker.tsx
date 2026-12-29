import {useId, useMemo, useRef, useState} from 'react';
import {Search, X} from 'lucide-react';
import type {CSSProperties} from 'react';
import catalog from './iana-timezones.json';
import './timezone-picker.css';

const normalize = (text: string) => text.toLowerCase().replace(/[_/]/g, ' ').trim();
const entries = catalog.zones.map(id => {
 const index = id.indexOf('/');
 return {id, group: id === 'UTC' || id.startsWith('Etc/') ? 'UTC and fixed offsets'
  : index < 0 ? 'Other identifiers' : id.slice(0, index), text: normalize(id)};
});
const known = new Set(catalog.zones);

export function TimezonePicker({label='Timezone (IANA)', value, onChange, controlStyle, className='', includeBrowserTime=false,disabled=false,compact=false}: {
 label?:string; value:string; onChange:(value:string)=>void; controlStyle?:CSSProperties; className?:string; includeBrowserTime?:boolean; disabled?:boolean; compact?:boolean;
}) {
 const id = useId();
 const [query, setQuery] = useState('');
 const [searchOpen,setSearchOpen]=useState(false);
 const trigger=useRef<HTMLButtonElement>(null);
 const showSearch=!compact||searchOpen;
 function closeSearch(){
  setQuery('');
  setSearchOpen(false);
  trigger.current?.focus();
 }
 const words = normalize(query).split(/\s+/).filter(Boolean);
 const groups = useMemo(() => {
  const parts = normalize(query).split(/\s+/).filter(Boolean);
  const buckets = new Map<string, string[]>();
  for(const entry of entries) {
   if(!parts.every(word => entry.text.includes(word))) continue;
   const group = buckets.get(entry.group) ?? [];
   group.push(entry.id);
   buckets.set(entry.group, group);
  }
  return buckets;
 }, [query]);
 const matches = [...groups.values()].reduce((count, ids)=>count+ids.length,0);
 const extra = value && !(includeBrowserTime && value==='local') && (!known.has(value) || !words.every(word => normalize(value).includes(word)));
 const search=showSearch&&<input disabled={disabled} type="search" aria-label={`Search ${label.toLowerCase()}`} placeholder="Search by region or city"
   value={query} onChange={e=>setQuery(e.target.value)} onKeyDown={e=>{
    if(compact&&e.key==='Escape'){e.preventDefault();closeSearch()}
    if(e.key==='Enter'){
     e.preventDefault();
     if(compact&&matches===1){onChange([...groups.values()][0][0]);closeSearch()}
    }
   }} aria-describedby={`${id}-matches`} autoFocus={compact} autoComplete="off" style={controlStyle}/>;
 return <div className={`timezone-picker ${compact?'timezone-compact':''} ${className}`.trim()}>
  <label htmlFor={id} className="timezone-picker-label">{label}</label>
  {!compact&&search}
  <select disabled={disabled} id={id} value={value} required aria-describedby={showSearch?`${id}-matches`:undefined} style={controlStyle}
   onChange={e=>{onChange(e.target.value);setQuery('');setSearchOpen(false)}}>
   <option value="" disabled>Select a time zone</option>
   {includeBrowserTime&&<option value="local">Browser time zone</option>}
   {extra&&<option value={value}>{value} (current)</option>}
   {[...groups].map(([group,zones])=><optgroup label={group} key={group}>
    {zones.map(zone=><option value={zone} key={zone}>{zone}</option>)}
   </optgroup>)}
  </select>
  {compact&&<button type="button" className="icon-button" ref={trigger} aria-expanded={searchOpen} disabled={disabled}
   aria-label={searchOpen?'Close time zone search':'Search time zones'} title={searchOpen?'Close time zone search':'Search time zones'}
   onClick={()=>searchOpen?closeSearch():setSearchOpen(true)}>{searchOpen?<X size={16}/>:<Search size={16}/>}</button>}
  {compact&&search}
  {showSearch&&<small id={`${id}-matches`} role="status">{!matches?'No time zones match your search.':compact&&matches===1?'Press Enter to select '+[...groups.values()][0][0]:`${matches} time zones available`}</small>}
 </div>;
}
