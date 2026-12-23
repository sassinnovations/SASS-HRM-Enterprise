import './people-directory-filters.css';

export type EmployeeFilters={query:string;department:string;location:string;mode:string};
export type AccountFilters={query:string;tier:string;status:string;focus:number|null};
export const noEmployeeFilters:EmployeeFilters={query:'',department:'',location:'',mode:''};
export const noAccountFilters:AccountFilters={query:'',tier:'',status:'',focus:null};
type PeopleRow={
 id?:unknown;code?:unknown;name?:unknown;designation?:unknown;department?:unknown;location?:unknown;work_mode?:unknown;
 email?:unknown;work_email?:unknown;account_deleted_at?:unknown;account_active?:unknown;session_version?:unknown;access_tier?:unknown;role?:unknown;pending_invites?:unknown;
};
const normalize=(value:unknown)=>String(value??'').trim().toLocaleLowerCase();
const wordsMatch=(query:string,fields:unknown[])=>{
 const haystack=fields.map(normalize).join(' ');
 return normalize(query).split(/\s+/).every(word=>haystack.includes(word));
};
export function accountStatus(row:PeopleRow){
 if(row.account_deleted_at)return 'Permanently deleted';
 if(row.account_active)return 'Active';
 if(row.session_version!=null&&Number(row.session_version)===0)return Number(row.pending_invites)>0?'Invitation pending':'Not activated';
 return 'Suspended';
}
export function accountTier(row:PeopleRow){
 if(row.account_deleted_at)return 'No access';
 if(row.access_tier==='developer_admin')return 'Developer Admin';
 if(row.access_tier==='hr_subadmin')return 'HR Sub-Admin';
 return row.role==='admin'?'HR Administrator':row.role==='manager'?'Manager':'Employee';
}
export const matchesEmployee=(row:PeopleRow,filter:EmployeeFilters)=>
 !row.account_deleted_at&&(!filter.department||row.department===filter.department)&&(!filter.location||row.location===filter.location)&&
 (!filter.mode||row.work_mode===filter.mode)&&wordsMatch(filter.query,[row.code,row.name,row.designation,row.department,row.location,row.work_mode]);
export const matchesAccount=(row:PeopleRow,filter:AccountFilters)=>
 (!row.account_deleted_at||filter.status==='Permanently deleted')&&(filter.focus===null||Number(row.id)===filter.focus)&&(!filter.status||accountStatus(row)===filter.status)&&
 (!filter.tier||accountTier(row)===filter.tier)&&
 wordsMatch(filter.query,[row.code,row.name,row.location,row.account_deleted_at?null:row.email,row.work_email,accountStatus(row),accountTier(row)]);
const options=(rows:PeopleRow[],get:(row:PeopleRow)=>unknown)=>[...new Set(rows.map(row=>String(get(row)??'')).filter(Boolean))].sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}));
function Choice({label,items,value,onChange}:{label:string;items:string[];value:string;onChange:(next:string)=>void}){
 return <label>{label}<select value={value} onChange={e=>onChange(e.target.value)}><option value="">All</option>{[...new Set([...items,...(value?[value]:[])])].map(item=><option key={item}>{item}</option>)}</select></label>;
}
export function EmployeeDirectoryFilters({rows,value,onChange}:{rows:PeopleRow[];value:EmployeeFilters;onChange:(value:EmployeeFilters)=>void}){
 return <div className="people-directory-filters" role="group" aria-label="Employee directory filters">
  <label>Search employees<input type="search" value={value.query} placeholder="Name, employee code or designation" onChange={e=>onChange({...value,query:e.target.value})}/></label>
  <Choice label="Department" value={value.department} items={options(rows,row=>row.department)} onChange={department=>onChange({...value,department})}/>
  <Choice label="Location" value={value.location} items={options(rows,row=>row.location)} onChange={location=>onChange({...value,location})}/>
  <Choice label="Work mode" value={value.mode} items={options(rows,row=>row.work_mode)} onChange={mode=>onChange({...value,mode})}/>
  <button type="button" className="btn outline" disabled={!value.query&&!value.department&&!value.location&&!value.mode} onClick={()=>onChange(noEmployeeFilters)}>Clear employee filters</button>
 </div>;
}
export function AccountDirectoryFilters({rows,value,onChange}:{rows:PeopleRow[];value:AccountFilters;onChange:(value:AccountFilters)=>void}){
 return <>
  <div className="people-directory-filters" role="group" aria-label="Sign-in account filters">
   <label>Search accounts<input type="search" value={value.query} placeholder="Name, employee code, or email" onChange={e=>onChange({...value,query:e.target.value})}/></label>
   <Choice label="Account status" value={value.status} items={options(rows,accountStatus)} onChange={status=>onChange({...value,status})}/>
   <Choice label="Access tier" value={value.tier} items={options(rows,accountTier)} onChange={tier=>onChange({...value,tier})}/>
   <button type="button" className="btn outline" disabled={!value.query&&!value.status&&!value.tier&&value.focus===null} onClick={()=>onChange(noAccountFilters)}>Clear account filters</button>
  </div>
  {value.focus!==null&&<div className="people-focus" role="status">Showing the employee selected in HRIS. <button type="button" onClick={()=>onChange({...value,focus:null})}>Show all accounts</button></div>}
 </>;
}
