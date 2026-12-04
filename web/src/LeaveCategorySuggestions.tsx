import {useState} from 'react';
import {availableLeaveCategories} from './leaveCategories';
import './leave-category-suggestions.css';

export function LeaveCategorySuggestions({configured, onAdd}:{configured:string[];onAdd:(name:string)=>void}) {
 const [selected,setSelected]=useState('');
 const groups=availableLeaveCategories(configured);
 const value=groups.some(group=>group.names.some(name=>name===selected))?selected:'';
 if(!groups.length)return null;
 return <div className="leave-category-suggestions">
  <p>Choose a suggested category or add a custom one. Employees can request it after HR saves the allowance.</p>
  <div className="leave-category-suggestions-controls">
   <label className="field">Suggested leave categories
    <select value={value} onChange={e=>setSelected(e.target.value)}>
     <option value="">Choose a category</option>
     {groups.map(group=><optgroup label={group.label} key={group.label}>
      {group.names.map(name=><option value={name} key={name}>{name}</option>)}
     </optgroup>)}
    </select>
   </label>
   <button type="button" className="btn outline" disabled={!value} onClick={()=>onAdd(value)}>Configure selected category</button>
  </div>
 </div>;
}
