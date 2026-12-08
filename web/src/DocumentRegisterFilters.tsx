import type {ReactNode} from 'react';
import {FileText} from 'lucide-react';
import './module-settings-navigation.css';
import './document-register-layout.css';

export type DocumentFilters={query:string;type:string;status:string};
type DocumentRow={title?:unknown;employee_name?:unknown;attachment_name?:unknown;document_type?:unknown;status?:unknown};
export const noDocumentFilters:DocumentFilters={query:'',type:'',status:''};
const clean=(value:unknown)=>String(value??'').trim().toLocaleLowerCase();
export function matchesDocument(row:DocumentRow,filters:DocumentFilters){
 const text=[row.title,row.employee_name,row.attachment_name,row.document_type,row.status].map(clean).join(' ');
 return (!filters.type||String(row.document_type)===filters.type)&&
  (!filters.status||String(row.status)===filters.status)&&
  clean(filters.query).split(/\s+/).every(word=>text.includes(word));
}
export function DocumentRegisterFilters({rows,filters,onChange,children,settings,showCount=true}:{rows:DocumentRow[];filters:DocumentFilters;onChange:(next:DocumentFilters)=>void;children?:ReactNode;settings?:ReactNode;showCount?:boolean}){
 const values=(key:'document_type'|'status')=>[...new Set(rows.map(row=>String(row[key]??'')).filter(Boolean))].sort();
 const types=values('document_type'), statuses=values('status');
 const view=rows.filter(row=>matchesDocument(row,filters));
 return <>
  <div className="document-register-controls">{settings}
  <div className="document-register-filters" role="group" aria-label="Document register filters">
   <label>Search documents<input type="search" placeholder="Title, employee or filename" value={filters.query} onChange={e=>onChange({...filters,query:e.target.value})}/></label>
   <label>Document type<select value={filters.type} onChange={e=>onChange({...filters,type:e.target.value})}><option value="">All document types</option>{[...new Set([...types,...(filters.type?[filters.type]:[])])].map(v=><option key={v}>{v}</option>)}</select></label>
   <label>Review status<select value={filters.status} onChange={e=>onChange({...filters,status:e.target.value})}><option value="">All review statuses</option>{[...new Set([...statuses,...(filters.status?[filters.status]:[])])].map(v=><option key={v}>{v}</option>)}</select></label>
   <button className="btn outline" type="button" disabled={!filters.query&&!filters.type&&!filters.status} onClick={()=>onChange(noDocumentFilters)}>Clear document filters</button>
  </div>
  {showCount&&rows.length>0&&<p role="status" className="document-register-count">Showing {view.length} of {rows.length} accessible document records.</p>}
  </div>
  {children}
 </>;
}

export type DocumentRegisterState='loading'|'error'|'empty'|'no-matches'|'ready';
export function documentRegisterState({hasLoaded,failed,total,visible}:{hasLoaded:boolean;failed:boolean;total:number;visible:number}):DocumentRegisterState{
 if(failed&&!total)return 'error';
 if(!hasLoaded)return 'loading';
 if(!total)return 'empty';
 return visible?'ready':'no-matches';
}

const stateCopy={
 loading:['Loading documents','Checking the document register.'],
 error:['Could not load documents','Retry to check the register again.'],
 empty:['No documents registered','Documents will appear here after they’re registered.'],
 'no-matches':['No matching documents','Change the search or clear the filters to see more records.'],
};
export function DocumentRegisterEmpty({state,onRetry}:{state:Exclude<DocumentRegisterState,'ready'>;onRetry?:()=>void}){
 const [title,detail]=stateCopy[state];
 return <div className="document-register-state" role={state==='error'?'alert':'status'}>
  <FileText size={22} aria-hidden="true"/><h4>{title}</h4><p>{detail}</p>
  {state==='error'&&onRetry&&<button type="button" className="btn outline" onClick={onRetry}>Retry documents</button>}
 </div>;
}
