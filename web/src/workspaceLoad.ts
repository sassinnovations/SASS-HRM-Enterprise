export class WorkspaceRequestError extends Error{
 constructor(message:string,readonly status:number){super(message);this.name='WorkspaceRequestError'}
}
const adminOnly=new Set(['audit','accounts','policyComplianceSummary']);
const managementOnly=new Set(['candidates','jobs','reports','approvals','interviews','trends']);
const objectSources=new Set(['reports','privateProfile','notifications']);
export function selectWorkspaceSources(entities:Record<string,string>,role:string,retry?:readonly string[]){
 const selection=retry?new Set(retry):null;
 return Object.entries(entities).filter(([key])=>(!selection||selection.has(key))&&
  (!adminOnly.has(key)||role==='admin')&&(!managementOnly.has(key)||role==='admin'||role==='manager'));
}
export function shouldDiscardWorkspaceSource(error:unknown){
 return error instanceof WorkspaceRequestError&&[401,403,404,410].includes(error.status);
}
export function isExpectedWorkspacePayload(key:string,value:unknown){
 const isRows=(v:unknown)=>Array.isArray(v)&&v.every(x=>!!x&&typeof x==='object'&&!Array.isArray(x));
 if(!objectSources.has(key))return isRows(value);
 if(!value||typeof value!=='object'||Array.isArray(value))return false;
 if(key!=='notifications')return true;
 const list=value as {items?:unknown;unread_count?:number};
 return isRows(list.items)&&typeof list.unread_count==='number'&&Number.isSafeInteger(list.unread_count)&&list.unread_count>=0;
}
export function collectWorkspaceFailures(previous:string[],checked:string[],failed:string[],selective:boolean){
 return selective?[...new Set([...previous.filter(key=>!checked.includes(key)),...failed])]:failed;
}
export function goalOwnerInScope(role:string,self:number,employee:{id:unknown;manager_id?:unknown;account_active?:unknown}){
 return Number(employee.id)===self||(employee.account_active!==false&&employee.account_active!==0&&
  (role==='admin'||role==='manager'&&Number(employee.manager_id)===self));
}
