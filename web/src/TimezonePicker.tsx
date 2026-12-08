import {useId, useMemo, useState} from 'react';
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

export function TimezonePicker({label='Timezone (IANA)', value, onChange, controlStyle, className='', includeBrowserTime=false,disabled=false}: {
 label?:string; value:string; onChange:(value:string)=>void; controlStyle?:CSSProperties; className?:string; includeBrowserTime?:boolean; disabled?:boolean;
}) {
 const id = useId();
 const [query, setQuery] = useState('');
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
 return <div className={`timezone-picker ${className}`.trim()}>
  <label htmlFor={id} className="timezone-picker-label">{label}</label>
  <input disabled={disabled} type="search" aria-label={`Search ${label.toLowerCase()}`} placeholder="Search by region or city"
   value={query} onChange={e=>setQuery(e.target.value)} onKeyDown={e=>{if(e.key==='Enter')e.preventDefault()}}
   autoComplete="off" style={controlStyle}/>
  <select disabled={disabled} id={id} value={value} required aria-describedby={`${id}-matches`} style={controlStyle}
   onChange={e=>{onChange(e.target.value);setQuery('')}}>
   <option value="" disabled>Select a time zone</option>
   {includeBrowserTime&&<option value="local">Browser time zone</option>}
   {extra&&<option value={value}>{value} (current)</option>}
   {[...groups].map(([group,zones])=><optgroup label={group} key={group}>
    {zones.map(zone=><option value={zone} key={zone}>{zone}</option>)}
   </optgroup>)}
  </select>
  <small id={`${id}-matches`} role="status">{!matches?'No time zones match your search.':`${matches} time zones available`}</small>
 </div>;
}
