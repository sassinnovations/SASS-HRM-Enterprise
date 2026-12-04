export type ViewSettings={filter:string;order:string;category:string};
type Choice=readonly [value:string,label:string];
export type Field={key:keyof ViewSettings;label:string;choices:readonly Choice[]};
export type ServiceModule='assets'|'products'|'projects'|'documents'|'vault'|'approvals';
const choice=(list:readonly string[]):Choice[]=>list.map(s=>[s,s]);
const filter=(label:string,all:string,values:readonly string[]):Field=>({key:'filter',label,choices:[['',all],...choice(values)]});
const order=(...choices:Choice[]):Field=>({key:'order',label:'Default sort order',choices});
const name:Choice=['name','Name A–Z'], latest:Choice=['newest','Newest first'], oldest:Choice=['oldest','Oldest first'], defaultOrder:Choice=['default','Original order'];
const vaultTypes=['Employment','Education','Identity','Payroll','Other'] as const;
const catalog=(statuses:string[])=>[filter('Default status filter','All statuses',statuses),order(latest,name,['code','Code A–Z'])];
export const viewOptions:Record<ServiceModule,Field[]>={
 assets:[filter('Default status filter','All statuses',['Assigned','Maintenance','Returned']),order(defaultOrder,name,['warranty','Warranty ending first'])],
 products:catalog(['Active','Inactive']),
 projects:catalog(['Planned','Active','On Hold','Completed']),
 documents:[filter('Default review status','All statuses',['Pending','Verified','Rejected','Expired']),order(defaultOrder,latest,oldest,name),
  {key:'category',label:'Default document type filter',choices:[['','All types'],...choice(['Contract','HR Form','Compliance','Certificate','Other'])]}],
 vault:[filter('Default stored-file filter','All categories',vaultTypes),order(latest,oldest,['name','Filename A–Z']),
  {key:'category',label:'Default category for new uploads',choices:choice(vaultTypes)}],
 approvals:[filter('Default request type','All request types',['Leave','Expense','Offboarding','Work mode','Attendance']),order(defaultOrder,oldest,latest)],
};
export function fieldsFor(module:ServiceModule,isHR:boolean):Field[]{
 const fields=viewOptions[module];
 return module==='approvals'&&!isHR?fields.map(field=>field.key!=='filter'?field:{...field,choices:field.choices.filter(([value])=>!['Expense','Offboarding'].includes(value))}):fields;
}
export function defaultServiceView(module:ServiceModule):ViewSettings{
 const settings:ViewSettings={filter:'',order:'',category:''};
 for(const field of viewOptions[module])settings[field.key]=field.choices[0][0];
 return settings;
}
export function sameView(a:ViewSettings,b:ViewSettings){
 return a.filter===b.filter&&a.order===b.order&&a.category===b.category;
}
export function sortServiceRows<T>(rows:T[],mode:string,fields:{name?:(r:T)=>unknown;code?:(r:T)=>unknown;date?:(r:T)=>unknown}):T[]{
 const reader=mode==='name'?fields.name:mode==='code'?fields.code:['oldest','newest','warranty'].includes(mode)?fields.date:undefined;
 if(!reader)return rows;
 return [...rows].sort((a,b)=>{
  const aa=String(reader(a)??''),bb=String(reader(b)??'');
  if(!aa||!bb)return aa? -1:bb?1:0;
  const cmp=aa.localeCompare(bb,undefined,{numeric:true,sensitivity:'base'});
  return mode==='newest'?-cmp:cmp;
 });
}
