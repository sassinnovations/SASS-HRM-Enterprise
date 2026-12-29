import {INBOX_CHANGED_EVENT,INBOX_REFRESH_INTERVAL_MS} from './inboxRefresh';
import {IntegrationOperations} from "./IntegrationOperations";
import {OfferManagement} from './OfferManagement';
import {WorkforceHiringManagement} from './WorkforceHiringManagement';
import {PayrollComponentManagement} from './PayrollComponentManagement';
import {InterviewManagement} from './InterviewManagement';
import {ScreeningTemplateManagement} from './ScreeningTemplateManagement';
import {DeviceMappingEvidence} from "./DeviceMappingEvidence";
import {ShiftRequestOperations} from "./ShiftRequestOperations";
import {AttendanceDeviceOperations} from "./AttendanceDeviceOperations";
import {AdvisoryHoldRequests,EmployeeExportReviews} from "./AdvisoryHoldRequests";
import {IndependentAccessReviews} from "./IndependentAccessReviews";
import {AdvisoryRetentionRules} from "./AdvisoryRetentionRules";
import {GovernanceControls} from "./GovernanceControls";
import {DatabaseRemediation} from "./ReportScheduleRemediation";
import {DatabaseQualityChecks} from "./DatabaseQualityChecks";
import {EmployeeCorrectionReviews} from "./EmployeeCorrectionReviews";
import {RecruitmentQualityControls} from "./RecruitmentQualityControls";
import {AssetInventoryControls} from "./AssetInventoryControls";
import {CoverageHandover} from "./CoverageHandover";
import {CoverageServiceControls} from "./CoverageServiceControls";
import {PersonnelReviews} from './PersonnelReviews';
import {PayslipArchive} from './PayslipDocuments';
import {FeatureRecords} from './FeatureRecords';
import {DOCUMENT_FILE_ACCEPT,documentFileError,encodeDocumentFile,documentFileSize} from './documentAttachment';
import {ServiceViewScope,ServiceViewSettings} from './ServiceViewSettings';
import {fieldsFor,sortServiceRows} from './serviceViewOptions';
import CatalogWorkspace from './CatalogWorkspace';
import GlassyDashboard from './GlassyDashboard';
import ServiceCenter from './ServiceCenter'
import {LeaveCategorySuggestions} from './LeaveCategorySuggestions';
import {LeaveBalances,leaveDateInZone,leaveOverlaps} from './LeaveBalances';
import {LeaveReporting} from './LeaveReporting';
import {FloatingAIBot} from './FloatingAIBot';
import {SignupApprovalQueue, SignupSettingsPanel} from './SignupRequests';
import './signup-v46.css';
import {AccountSecurityCenter} from './AccountSecurityCenter';
import {hrmFetch,reportHrmConnectionLost,HRM_CONNECTION_LOST,HRM_CONNECTION_RESTORED,HRM_SESSION_EXPIRED} from './apiTransport';
import {PerformanceJournal} from './PerformanceJournal';
import {PerformanceFollowups} from './PerformanceFollowups';
import {PerformanceGrowth} from './PerformanceGrowth';
import {PerformanceSuite} from './PerformanceSuite';
import {GlobalSearch} from './GlobalSearch';
import {DataQualityCenter} from './DataQualityCenter';
import {ExcelDataCenter} from './ExcelDataCenter';
import {REFRESH_DATA_EVENT,useRefreshData} from './useRefreshData';
import {useWorkspacePreferences} from './workspacePreferences';
import {LeaveCoveragePlanner,HRTaskTemplates} from './WorkforcePlanning';
import {WorkflowReminders} from './WorkflowReminders';
import {WorkspaceControl} from './WorkspaceControl';
import {SelfServiceHub} from './SelfServiceHub';
import {PAGE_ROUTES,pageUrl,pageFromPath,canonicalPage} from './pageRoutes';
import {EmployeeServiceOperations,WorkspacePreferences} from './EmployeeServicesV20';
import {AssetManagement} from './AssetManagement';
import React, {useCallback, useEffect, useLayoutEffect, useRef, useState} from 'react';
import webPackage from '../package.json';
import {
  Activity, ArrowDownLeft, ArrowDownRight, ArrowRight, BarChart3, Bell,
  BookOpen, BriefcaseBusiness, CalendarDays, CalendarCheck2, Check, CheckCircle2,
  ChevronDown, ChevronRight, CircleHelp, ClipboardCheck, Clock3,
  Download, Trash2, FileBadge2, FileText, GraduationCap, HandCoins, Home, Inbox, Laptop2,
  LayoutDashboard, LockKeyhole, LogOut, Menu,
  MessageCircle, Plus, Search, Settings2, ShieldCheck, Sparkles, Building2, UploadCloud,
  Target, UserRoundCheck, UsersRound, WalletCards, X, Timer, Award, HeartHandshake, ClipboardList, ListTodo, CalendarRange, BadgeCheck, Video, KeyRound, Lock,
  Network, UserCog,  Fingerprint, UserRoundPlus, BookMarked, ContactRound, NotebookPen, House, FileDown, CalendarClock, FolderLock, Flag, GitBranch, Eye, EyeOff
} from 'lucide-react';
import './style.css';
import './sass-ai-floating-dock.css';
import {PayrollWorkbench, TaxCalculator} from './PayrollExtra';
import {AttendanceCorrections, DocumentVault, ReadinessCenter} from './OperationsExtra';
import {AttendanceModalities} from './AttendanceModalities';
import {CultureModule} from './CultureSuite';
import {AdminSetupCenter} from './AdminSetup';
import {OrganizationSettings} from './OrganizationSettings';
import {OrganizationWorkspace} from './OrganizationWorkspace';
import {PersonalCalendar} from './PersonalCalendar';
import {SetupProgress} from './SetupProgress';
import {TalentTools} from './TalentTools';
import {CandidateLibrary} from './CandidateLibrary';
import {JobDescriptions} from './JobDescriptions';
import {MyProfile,ProfileManagement} from './ProfileCenter';
import {CompensationTools} from './CompensationTools';
import {WorkflowHistory} from './WorkflowHistory';
import {PolicyCampaigns} from './PolicyCampaigns';
import {CompensationSettings} from './CompensationSettings';
import {ExpensesClaims} from './ExpensesClaims';
import {ModuleSettingsLinks,ModuleSettingsDirectory} from './ModuleSettingsNavigation';
import {menuGroups,sidebarSearchText} from './sidebarGroups';
import {WorkspaceRequestError,selectWorkspaceSources,shouldDiscardWorkspaceSource,isExpectedWorkspacePayload,collectWorkspaceFailures,goalOwnerInScope} from './workspaceLoad';
import {AccountDirectoryFilters,EmployeeDirectoryFilters,accountStatus,accountTier,matchesAccount,matchesEmployee,noAccountFilters,noEmployeeFilters} from './PeopleDirectoryFilters';
import {DocumentRegisterFilters,DocumentRegisterEmpty,documentRegisterState,matchesDocument,noDocumentFilters,type DocumentFilters} from './DocumentRegisterFilters';
import {AdminSettingsCenter} from './AdminSettingsCenter';
import {CultureEnhancements} from './CultureEnhancements';

type Rec = Record<string, any>;
type Field={key:string;label:string;type?:'text'|'date'|'datetime-local'|'password'|'number'|'email'|'textarea'|'select';required?:boolean;options?:(string|{value:string;label:string})[];value?:string|number; min?:number|string; max?:number|string;step?:number;minLength?:number;maxLength?:number;pattern?:string};
type Dialog={title:string;description?:string;fields:Field[];path:string;method?:string;success?:string; fixed?:Rec; accountDeleteCode?:string; deleteButtonLabel?:string; submitLabel?:string; documentAttachment?:boolean};
type Column={key:string;label:string;render?:(item:Rec)=>React.ReactNode};
type MenuItem={key:string;label:string;icon:React.ElementType;only?:'admin'|'management'};
// Use Vite's /api proxy for local development. Production can provide VITE_API_URL.
const API=(import.meta.env.VITE_API_URL||'').replace(/\/$/,'')+'/api';
// Calendar dates must be local dates, not UTC or browser-locale dependent strings.
const localDate=(d:Date)=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
const today=()=>localDate(new Date());
const nextMonth=()=>{const d=new Date();d.setMonth(d.getMonth()+1);return localDate(d)};
const currency=(n:number)=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n||0);
const fmt=(s:string)=>{if(!s)return '—';let d=new Date(s.length===10?s+'T12:00:00':s);if(isNaN(d.getTime()))return s;const style=document.documentElement.dataset.hrDateFormat;return style==='YYYY-MM-DD'?d.toLocaleDateString('sv-SE'):style==='MM/DD/YYYY'?d.toLocaleDateString('en-US',{month:'2-digit',day:'2-digit',year:'numeric'}):d.toLocaleDateString('en-IN',{day:'2-digit',month:'short',year:'numeric'})};
const nameCaps=(s?:string|null)=>String(s||'SA').split(' ').map(n=>n[0]||'').slice(0,2).join('').toUpperCase();
const titleCase=(v?:string|null)=>String(v??'').replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase());
const menus:MenuItem[]=[
 {key:'dashboard',label:'Overview',icon:LayoutDashboard},
 {key:'workcenter',label:'Action center',icon:ClipboardCheck},
 {key:'globalsearch',label:'Global HR search',icon:Search},
 {key:'dataquality',label:'HR data quality center',icon:ClipboardCheck,only:'admin'},
 {key:'excelcenter',label:'Excel & module data center',icon:FileDown,only:'admin'},
 {key:'reminders',label:'Workflow reminders',icon:Bell},
 {key:'coverage',label:'Team leave planner',icon:CalendarDays},
 {key:'selfservice',label:'My requests & shortcuts',icon:Inbox},
 {key:'inbox',label:'Notification inbox',icon:Bell},
 {key:'workflowsettings',label:'Workflow settings',icon:Settings2,only:'admin'},
 {key:'employees',label:'Employee HRIS',icon:UsersRound},
 {key:'orgchart',label:'Organization chart',icon:Network},
 {key:'skills',label:'Skills & competencies',icon:BookMarked},
 {key:'privateprofile',label:'Private contact profile',icon:ContactRound},
 {key:'profile',label:'My profile',icon:UserRoundCheck},
 {key:'profilemgmt',label:'Profile management',icon:UserCog,only:'admin'},
 {key:'workmode',label:'Work arrangement requests',icon:House},
 {key:'compliance',label:'Policy acknowledgements',icon:NotebookPen},
 {key:'accounts',label:'Account provisioning',icon:UserCog,only:'admin'},
 {key:'companysetup',label:'Company setup & import',icon:Building2,only:'admin'},
 {key:'orgsettings',label:'Organization settings',icon:Settings2,only:'admin'},
 {key:'settingscenter',label:'Administration settings center',icon:Settings2,only:'admin'},
 {key:'talentsettings',label:'Talent & service settings',icon:Settings2,only:'admin'},
 {key:'attendance',label:'Time & attendance',icon:Clock3},
 {key:'corrections',label:'Attendance corrections',icon:CalendarClock},
 {key:'shifts',label:'Shifts & schedules',icon:CalendarCheck2},
 {key:'timesheets',label:'Project timesheets',icon:Timer},
 {key:'leave',label:'Leave management',icon:CalendarDays},
 {key:'recruitment',label:'Recruitment Workspace',icon:BriefcaseBusiness,only:'management'},
 {key:'candidatesearch',label:'Candidate Search & Database',icon:Search,only:'management'},
 {key:'onboarding',label:'Onboarding',icon:UserRoundCheck},
 {key:'payrollengine',label:'Payroll workbench',icon:WalletCards},
 {key:'compensationsettings',label:'Compensation settings',icon:Settings2,only:'admin'},
 {key:'payroll',label:'Payslip archive',icon:FileText},
 {key:'taxcalculator',label:'Tax calculator · Global',icon:HandCoins},
 {key:'performance',label:'Performance & goals',icon:Target},
 {key:'performancecycles',label:'Performance review cycles',icon:CalendarRange},
 {key:'appraisals',label:'Employee appraisals',icon:ClipboardList},
 {key:'growthplans',label:'Individual development plans',icon:BookMarked},
 {key:'feedbackrequests',label:'Manager feedback requests',icon:MessageCircle},
 {key:'followups',label:'Performance action tracker',icon:ClipboardCheck},
 {key:'reviewprogress',label:'Review cycle progress',icon:BarChart3},
 {key:'evidence',label:'Performance evidence portfolio',icon:BookMarked},
 {key:'goaljournal',label:'Goal check-in journal',icon:NotebookPen},
 {key:'training',label:'Learning & training',icon:GraduationCap},
 {key:'career',label:'Career development',icon:GitBranch},
 {key:'voice',label:'Employee Voice',icon:HeartHandshake},
 {key:'discipline',label:'Discipline & conduct',icon:Flag},
 {key:'requestdesk',label:'HR Service Center',icon:Inbox},
 {key:'helpdesk',label:'HR helpdesk',icon:CircleHelp},
 {key:'expenses',label:'Expenses & claims',icon:HandCoins},
 {key:'assets',label:'Asset management',icon:Laptop2},
 {key:'products',label:'Products',icon:Laptop2,only:'admin'},
 {key:'projects',label:'Projects',icon:BriefcaseBusiness,only:'admin'},
 {key:'documents',label:'Employee documents',icon:FileBadge2},
 {key:'vault',label:'Secure document vault',icon:FolderLock},
 {key:'offboarding',label:'Offboarding',icon:ClipboardCheck},
 {key:'organization',label:'Organization',icon:Home},
 {key:'policies',label:'Policies & handbook',icon:BookOpen},
 {key:'benefits',label:'Benefits & programs',icon:HeartHandshake},
 {key:'recognition',label:'Recognition wall',icon:Award},
 {key:'surveys',label:'Employee pulse',icon:ClipboardList},
 {key:'interviews',label:'Interview scheduling',icon:Video,only:'management'},
 {key:'tasks',label:'HR tasks',icon:ListTodo},
 {key:'tasktemplates',label:'HR task templates',icon:ClipboardList,only:'management'},
 {key:'approvals',label:'Approval inbox',icon:BadgeCheck,only:'management'},
 {key:'calendar',label:'My calendar',icon:CalendarRange},
 {key:'reports',label:'Reports & analytics',icon:BarChart3,only:'management'},
 {key:'audit',label:'Audit trail',icon:ShieldCheck,only:'admin'},
 {key:'readiness',label:'HR operations center',icon:ClipboardCheck,only:'admin'},
 {key:'developer',label:'Developer console',icon:LockKeyhole},
 {key:'settings',label:'My settings',icon:Settings2},
 {key:'mysecurity',label:'My account security',icon:ShieldCheck},
 {key:'securityaudit',label:'Account sign-in review',icon:LockKeyhole,only:'admin'}
];

const entities:Record<string,string>={
 privateProfile:'/private-profile/me', workModeRequests:'/work-mode/requests', policyCompliance:'/policy-compliance/me', policyComplianceSummary:'/policy-compliance/summary', employees:'/employees', orgChart:'/organization/chart', accounts:'/admin/accounts?include_deleted=true', skillsCatalog:'/skills/catalog', skillsAssignments:'/skills/assignments', entitlements:'/leave/entitlements', trends:'/reports/trends', attendance:'/attendance',shifts:'/shifts',schedule:'/schedule',timesheets:'/timesheets',leave:'/leave',payroll:'/payroll',candidates:'/candidates',jobs:'/recruitment/jobs',
 onboarding:'/onboarding',goals:'/performance/goals',reviews:'/performance/reviews',courses:'/training/courses',
 enrollments:'/training/enrollments',tickets:'/helpdesk/tickets',expenses:'/expenses',assets:'/assets',documents:'/documents',
 offboarding:'/offboarding',departments:'/organization/departments',holidays:'/organization/holidays',
 announcements:'/organization/announcements',policies:'/policies',notifications:'/workspace/inbox?limit=50',audit:'/audit',
 reports:'/reports/overview',
 benefitPlans:'/benefits/plans',benefitEnrollments:'/benefits/enrollments',recognitions:'/recognitions',
 surveys:'/surveys',interviews:'/recruitment/interviews',tasks:'/tasks',approvals:'/approvals/inbox',calendar:'/calendar/me'
};
async function req<T=Rec>(path:string,method='GET',body?:unknown):Promise<T>{
 const token=sessionStorage.getItem('sass_token');
 let res:Response;
 try {
  res=await hrmFetch(API+path,{method,headers:{'Content-Type':'application/json',...(token?{'Authorization':`Bearer ${token}`}:{})},...(body!==undefined?{body:JSON.stringify(body)}:{})});
 } catch (error) {
  throw error instanceof Error ? error : new Error('Cannot contact the HRM API. Check Docker and the backend health.');
 }
 let output:Rec|null=null,validJson=false;try{output=await res.json();validJson=true}catch{}
 if(!res.ok){
  if(!output && [500,502,503,504].includes(res.status)){
   throw new WorkspaceRequestError(`The HRM API is unavailable (HTTP ${res.status}). Check the backend terminal or run CHECK_CONNECTION.bat.`,res.status);
  }
  throw new WorkspaceRequestError(typeof output?.detail==='string'?output.detail:`Request failed (${res.status})`,res.status);
 }
 if(!validJson&&res.status!==204&&res.status!==205)throw new WorkspaceRequestError('The server did not return HRM data. Check the API URL and reverse proxy, then retry.',502);
 return output as T;
}
function Badge({value}:{value:string|number|undefined}){
 let text=String(value??'—');const norm=text.toLowerCase();
 const level=['approved','completed','present','resolved','open','hired'].includes(norm)?'success':
 ['rejected','absent','closed'].includes(norm)?'danger':
 ['pending','in progress','requested','under review','screening','interview','applied','enrolled'].includes(norm)?'warning':'neutral';
 return <span className={`badge status-${level}`}><span className="badge-dot"/>{text}</span>;
}
function Avatar({name,color,size}:{name:string;color?:string;size?:string}){
 return <span className={`avatar ${size||''}`} style={{backgroundColor:color||'#5061ad'}}>{nameCaps(name||'SA')}</span>;
}
/** Authenticated, no-store account portrait; never places JWT tokens in image URLs. */
function AccountAvatar({name,color,size}:{name:string;color?:string;size?:string}){
 const [url,setUrl]=useState('');
 useEffect(()=>{
  let current='';let active=true;
  async function loadPhoto(){
   try{
    const token=sessionStorage.getItem('sass_token');
    if(!token){if(active)setUrl('');return}
    const response=await hrmFetch(`${API}/profile/me/photo`,{headers:{Authorization:`Bearer ${token}`}});
    if(!response.ok){if(current){URL.revokeObjectURL(current);current=''}if(active)setUrl('');return}
    const next=URL.createObjectURL(await response.blob());
    if(!active){URL.revokeObjectURL(next);return}
    if(current)URL.revokeObjectURL(current);
    current=next;setUrl(next);
   }catch{if(current){URL.revokeObjectURL(current);current=''}if(active)setUrl('')}
  }
  void loadPhoto();
  window.addEventListener('sass-hrm:profile-photo-changed',loadPhoto);
  window.addEventListener(REFRESH_DATA_EVENT,loadPhoto);
  return ()=>{active=false;window.removeEventListener('sass-hrm:profile-photo-changed',loadPhoto);window.removeEventListener(REFRESH_DATA_EVENT,loadPhoto);if(current)URL.revokeObjectURL(current)};
 },[name]);
 return <span className={`avatar ${size||''}`} style={{backgroundColor:color||'#5061ad',overflow:'hidden'}}>{url?<img src={url} alt="Your profile photo" style={{width:'100%',height:'100%',objectFit:'cover'}}/>:nameCaps(name||'SA')}</span>;
}
function Empty({label='No records yet',icon:Icon=Inbox,description='Records and updates will appear here.'}:{label?:string;icon?:React.ElementType;description?:string}){return <div className="empty"><Icon size={25}/><strong>{label}</strong><span>{description}</span></div>}
// Shared original-demo table styling with reusable operational controls on every HR screen.
// Sorting and paging happen only on already-authorized rows returned by the API.
function Table({rows,cols,actions,emptyLabel,allCount,onClearSearch,initialSortKey,showRecordCount=true}:{rows:Rec[];cols:Column[];actions?:(r:Rec)=>React.ReactNode;emptyLabel?:string;allCount?:number;onClearSearch?:()=>void;initialSortKey?:string;showRecordCount?:boolean}){
 const [order,setOrder]=useState<{key:string;descending:boolean}|null>(()=>initialSortKey?{key:initialSortKey,descending:false}:null);
 const [limit,setLimit]=useState(10);
 const [pageIndex,setPageIndex]=useState(0);
 useEffect(()=>setPageIndex(0),[rows,limit,order]);
 const sorted=React.useMemo(()=>{
  if(!order)return rows;
  const normalize=(item:Rec)=>{
   const v=item[order.key];
   if(v===null||v===undefined)return '';
   if(typeof v==='number')return v;
   const str=String(v);
   if(/^\d{4}-\d{2}-\d{2}/.test(str))return str;
   return str.toLocaleLowerCase();
  };
  return [...rows].sort((a,b)=>{
   const aa=normalize(a),bb=normalize(b);
   const diff=typeof aa==='number'&&typeof bb==='number'?aa-bb:String(aa).localeCompare(String(bb),undefined,{numeric:true,sensitivity:'base'});
   return order.descending?-diff:diff;
  });
 },[rows,order]);
 const pageCount=Math.max(1,Math.ceil(sorted.length/limit));
 const current=Math.min(pageIndex,pageCount-1);
 const slice=sorted.slice(current*limit,(current+1)*limit);
 const filtered=typeof allCount==='number'&&allCount>0;
 if(!rows.length)return <div className="sass-table-empty">
  <Empty label={emptyLabel??(filtered?'No matching records':undefined)} description={filtered?'Try another search term or clear the page filter.':'Records will appear here when available.'}/>
  {filtered&&onClearSearch&&<button className="sass-clear-search" type="button" onClick={onClearSearch}>Clear search</button>}
 </div>;
 return <div className="sass-table-container">
  {rows.length>0&&<div className="sass-table-controls">{showRecordCount?<span>{sorted.length} record{sorted.length===1?'':'s'}{typeof allCount==='number'&&allCount>rows.length?` · filtered from ${allCount}`:''}</span>:<span aria-hidden="true"/>}<label>Rows per page <select aria-label="Rows per page" value={limit} onChange={e=>setLimit(Number(e.target.value))}><option value={10}>10</option><option value={25}>25</option><option value={50}>50</option></select></label></div>}
  <div className="table-scroll" role="region" aria-label="Data table, scroll horizontally if needed" tabIndex={0}><table><thead><tr>{cols.map(c=><th key={c.key} aria-sort={order?.key===c.key?(order.descending?'descending':'ascending'):'none'}><button className="sass-column-sort" type="button" title={`Sort by ${c.label}`} onClick={()=>setOrder(old=>old?.key===c.key?{key:c.key,descending:!old.descending}:{key:c.key,descending:false})}>{c.label}<span aria-hidden="true">{order?.key===c.key?(order.descending?' ↓':' ↑'):' ↕'}</span></button></th>)}{actions&&<th>Actions</th>}</tr></thead><tbody>
  {slice.map((r,i)=><tr key={`${r.id??i}-${current*limit+i}`}>{cols.map(c=><td key={c.key}>{c.render?c.render(r):<span>{r[c.key]??'—'}</span>}</td>)}{actions&&<td className="table-actions">{actions(r)}</td>}</tr>)}
  </tbody></table></div>
  {<div className="sass-table-pagination"><span>Showing {current*limit+1}–{Math.min((current+1)*limit,sorted.length)} of {sorted.length}</span><div><button type="button" disabled={current===0} onClick={()=>setPageIndex(current-1)}>Previous</button><span>Page {current+1} of {pageCount}</span><button type="button" disabled={current>=pageCount-1} onClick={()=>setPageIndex(current+1)}>Next</button></div></div>}
 </div>;
}
export function EmployeeDirectoryTable({rows,allCount,onClearSearch,onEdit,onManageAccess}:{rows:Rec[];allCount:number;onClearSearch:()=>void;onEdit?:(employee:Rec)=>void;onManageAccess?:(employee:Rec)=>void}){
 const columns:Column[]=[
  {key:'code',label:'Employee code'},
  {key:'name',label:'Name',render:r=><div className="table-person"><Avatar name={r.name} color={r.avatar_color}/><strong>{r.name}</strong></div>},
  {key:'designation',label:'Designation'},
  {key:'department',label:'Department'},
  {key:'location',label:'Location'},
  {key:'work_mode',label:'Work mode',render:r=><Badge value={r.work_mode}/>},
  {key:'join_date',label:'Joined',render:r=>fmt(r.join_date)},
 ];
 return <Table rows={rows} cols={columns} allCount={allCount} onClearSearch={onClearSearch} initialSortKey="code"
  actions={onEdit||onManageAccess?r=><div className="button-pair">{onEdit&&<Button variant="subtle" onClick={()=>onEdit(r)}>Edit</Button>}{onManageAccess&&<Button variant="outline" onClick={()=>onManageAccess(r)}>Manage sign-in</Button>}</div>:undefined}/>;
}
function Section({title,subtitle,actions,children,flush=false,className=''}:{title:string;subtitle?:string;actions?:React.ReactNode;children:React.ReactNode;flush?:boolean;className?:string}){
 return <section className={`section-card ${flush?'flush':''} ${className}`}><div className="section-heading"><div><h3>{title}</h3>{subtitle&&<p>{subtitle}</p>}</div>{actions&&<div className="section-actions">{actions}</div>}</div><div className="section-body">{children}</div></section>
}
function Button({children,onClick,variant='primary',disabled=false}:{children:React.ReactNode;onClick?:()=>void;variant?:'primary'|'outline'|'subtle'|'danger';disabled?:boolean}){
 return <button className={`btn ${variant}`} type="button" onClick={onClick} disabled={disabled}>{children}</button>
}
function Header({eyebrow,title,desc,right}:{eyebrow:string;title:string;desc:string;right?:React.ReactNode}){
 return <div className="page-header"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{desc}</p></div>{right&&<div className="header-right">{right}</div>}</div>
}
type PublicSignupPolicy={enabled:boolean;allowed_roles:string[];allowed_email_domain:string};
const availableSignupRoles=[{id:'employee',name:'Employee',description:'Personal workspace and employee services.'},
 {id:'hr_subadmin',name:'HR Sub-Admin',description:'Limited team-management permissions.'},
 {id:'admin',name:'HR Administrator',description:'Full HR administrator access after manual review.'}];
function SignupForm({onCancel}:{onCancel:()=>void}){
 const [info,setInfo]=useState({name:'',email:'',work_email:'',role:'employee',designation:'',department:'',location:'',work_mode:'Hybrid',password:'',confirm_password:''});
 const [policy,setPolicy]=useState<PublicSignupPolicy|null>(null);
 const [policyError,setPolicyError]=useState('');
 useEffect(()=>{let active=true;
  void req<PublicSignupPolicy>('/auth/signup-settings').then(p=>{if(active){setPolicy(p);setPolicyError('');
    if(!p.allowed_roles.includes('employee')&&p.allowed_roles.length)setInfo(v=>({...v,role:p.allowed_roles[0]}));
  }}).catch(e=>{if(active)setPolicyError((e as Error).message)});
  return()=>{active=false};
 },[]);
 const [busy,setBusy]=useState(false);const [error,setError]=useState('');const [success,setSuccess]=useState('');
 const setField=(key:keyof typeof info,value:string)=>setInfo(v=>({...v,[key]:value}));
 const send=async(e:React.FormEvent)=>{e.preventDefault();setError('');setSuccess('');
  if(!policy?.enabled||!policy.allowed_roles.includes(info.role)){setError('This account type is not currently available.');return;}
  if(info.password!==info.confirm_password){setError('Passwords must match.');return;}
  if(info.password.length<12||!/[A-Za-z]/.test(info.password)||!/\d/.test(info.password)){setError('Use a password of at least 12 characters, including letters and numbers.');return;}
  setBusy(true);
  try{const {confirm_password,...payload}=info;const result=await req<{message:string}>('/auth/signup-requests','POST',payload);setSuccess(result.message);setInfo(v=>({...v,password:'',confirm_password:''}));}
  catch(e){setError((e as Error).message)}finally{setBusy(false)}
 };
 return <form className="login-card signup-card" onSubmit={send}>
  <div className="overline">JOIN THE SASS WORKSPACE</div><h2>Create your account</h2>
  <p>Submit your details for HR approval. Your account remains inactive until approved.</p>
  <div className="signup-role-options" role="group" aria-label="Choose account type">
   {availableSignupRoles.map(option=><button type="button" key={option.id}
     className={'signup-role-option'+(info.role===option.id?' selected':'')}
     aria-pressed={info.role===option.id}
     disabled={!policy?.enabled||!policy.allowed_roles.includes(option.id)||busy||Boolean(success)}
     onClick={()=>setField('role',option.id)}>
     <strong>{option.name}</strong><small>{option.description}</small>
   </button>)}
  </div>
  {policy?.allowed_email_domain&&<p className="signup-domain-notice">Company email required: @{policy.allowed_email_domain}</p>}
  {policy&&!policy.enabled&&<p role="alert" className="alert error">Public account registration is currently closed. Contact HR.</p>}
  {policyError&&<p role="alert" className="alert error">Unable to load signup settings: {policyError}</p>}
  <div className="signup-field-grid">
   <label>Full name<input required maxLength={100} autoComplete="name" value={info.name} onChange={e=>setField('name',e.target.value)}/></label>
   <label>Sign-in email<input type="email" required maxLength={191} autoComplete="email" value={info.email} onChange={e=>setField('email',e.target.value)}/></label>
   <label>Work email (optional)<input type="email" maxLength={191} autoComplete="email" placeholder="Same as sign-in email if blank" value={info.work_email} onChange={e=>setField('work_email',e.target.value)}/></label>
   <label>Selected account type<input readOnly value={availableSignupRoles.find(r=>r.id===info.role)?.name||'Employee'} aria-label="Selected account type"/></label>
   <label>Department<input required maxLength={100} value={info.department} onChange={e=>setField('department',e.target.value)}/></label>
   <label>Designation<input required maxLength={120} value={info.designation} onChange={e=>setField('designation',e.target.value)}/></label>
   <label>Office location<input required maxLength={100} value={info.location} onChange={e=>setField('location',e.target.value)}/></label>
   <label>Work mode<select value={info.work_mode} onChange={e=>setField('work_mode',e.target.value)}><option>Hybrid</option><option>On-site</option><option>Remote</option></select></label>
   <label>Create password<input type="password" minLength={12} maxLength={128} required autoComplete="new-password" value={info.password} onChange={e=>setField('password',e.target.value)}/></label>
   <label>Confirm password<input type="password" minLength={12} maxLength={128} required autoComplete="new-password" value={info.confirm_password} onChange={e=>setField('confirm_password',e.target.value)}/></label>
  </div>
  <p className="signup-field-help">Employee ID is issued automatically after approval. HR and administrator roles are requests only—not immediate access. Passwords are saved as salted hashes in MySQL. HR must verify identity before approval.</p>
  {error&&<div role="alert" className="alert error">{error}</div>}{success&&<p role="status" className="signup-success">{success}</p>}
  <button disabled={busy||Boolean(success)||!policy?.enabled||!policy.allowed_roles.includes(info.role)} type="submit" className="btn primary login-submit">{busy?'Submitting…':success?'Request submitted':'Request account'} <ArrowRight size={18}/></button>
  <div className="signup-switch">Already registered? <button type="button" onClick={onCancel}>Back to sign in</button></div>
 </form>
}
function Login({onLogin,notice}:{onLogin:(p:Rec)=>void;notice?:string}){
 const [signupOpen,setSignupOpen]=useState(()=>window.location.pathname==='/sign-up');
 const showSignup=()=>{window.history.pushState(null,'','/sign-up');setSignupOpen(true);setRecovering(false);setActivating(false)};
 const hideSignup=()=>{window.history.pushState(null,'','/sign-in');setSignupOpen(false)};
 useEffect(()=>{const onPop=()=>setSignupOpen(window.location.pathname==='/sign-up');window.addEventListener('popstate',onPop);return()=>window.removeEventListener('popstate',onPop)},[]);
 const [email,setEmail]=useState('');const[password,setPassword]=useState('');
 const [loading,setLoading]=useState(false);const[err,setErr]=useState('');const [showPassword,setShowPassword]=useState(false);
 const [activating,setActivating]=useState(false);const[activationToken,setActivationToken]=useState('');const[newPassword,setNewPassword]=useState('');const[activationResult,setActivationResult]=useState('');
 const [recovering,setRecovering]=useState(false);const[resetEmail,setResetEmail]=useState('');
 const [resetToken,setResetToken]=useState('');const[resetPassword,setResetPassword]=useState('');
 const [resetNotice,setResetNotice]=useState('');const[resetBusy,setResetBusy]=useState(false);
 const [savedAccounts,setSavedAccounts]=useState<string[]>(()=>{try{const result=JSON.parse(localStorage.getItem('sass_known_accounts_v33')||'[]');return Array.isArray(result)?result.filter((v:unknown)=>typeof v==='string'&&v.includes('@')).slice(0,10):[]}catch{return []}});
 const [rememberAccount,setRememberAccount]=useState(false);
 const forgetAccount=(address:string)=>{const next=savedAccounts.filter(x=>x!==address);setSavedAccounts(next);localStorage.setItem('sass_known_accounts_v33',JSON.stringify(next));if(email===address){setEmail('');setPassword('')}};

 async function submit(e:React.FormEvent){e.preventDefault();setLoading(true);setErr('');try{const data=await req<{token:string;user:Rec}>('/auth/login','POST',{email,password});sessionStorage.setItem('sass_token',data.token);if(rememberAccount){const next=[email.trim().toLowerCase(),...savedAccounts.filter(x=>x!==email.trim().toLowerCase())].slice(0,10);setSavedAccounts(next);localStorage.setItem('sass_known_accounts_v33',JSON.stringify(next))}setPassword('');onLogin(data.user)}catch(e){setErr((e as Error).message)}finally{setLoading(false)}}
 return (
  <div className="login-shell enterprise-login-layout">
   <aside className="login-intro" aria-label="About SASS HRM — SASS INNOVATIONS ENTERPRISE">
    <div className="login-brand"><span className="brand-icon"><Sparkles size={25}/></span><span>SASS <b>HRM</b><small>SASS INNOVATIONS ENTERPRISE</small></span></div>
    <div className="login-statement">
     <div className="pill inverse"><span className="pulse-dot"/> THE INTELLIGENT PEOPLE PLATFORM</div>
     <h1>People first.<br/><span>Everything connected.</span></h1>
     <p>One beautifully connected workspace for your people, workflows, payroll, and AI-powered employee experience.</p>
     <div className="login-features">
      <span><CheckCircle2 size={17}/> All-in-one HRMS &amp; HRIS</span>
      <span><CheckCircle2 size={17}/> Role-secured workflows</span>
      <span><CheckCircle2 size={17}/> AI-assisted self service</span>
     </div>
    </div>
    <div className="login-end">SASS INNOVATIONS ENTERPRISE <span>Technology · Transformation · Talent</span></div>
   </aside>
   <main className="login-main">
    <div className="login-panel">
     <div className="mobile-brand"><span className="brand-icon"><Sparkles size={20}/></span><span>SASS <b>HRM</b><small>SASS INNOVATIONS ENTERPRISE</small></span></div>
     {signupOpen ? <SignupForm onCancel={hideSignup}/> : <>
     <form className="login-card" onSubmit={submit}>
      <div className="overline">WELCOME BACK</div>
      <h2>Sign in to your workspace</h2>
      {notice&&<p role="status" className="sass-session-message">{notice}</p>}
      <p>Manage your day, your team and your people in one place.</p>
      {savedAccounts.length>0&&<div className="saved-login-accounts"><label htmlFor="sass-account-select">Choose a previously used account</label><div className="saved-account-list"><select id="sass-account-select" value={savedAccounts.includes(email)?email:''} onChange={e=>{setEmail(e.target.value);setPassword('');setErr('')}}><option value="">Use another account</option>{savedAccounts.map(x=><option key={x} value={x}>{x}</option>)}</select>{savedAccounts.includes(email)&&<button type="button" onClick={()=>forgetAccount(email)} title="Forget this email on this device">Remove</button>}</div><small>Only account emails are saved here, never passwords or tokens.</small></div>}
      <label htmlFor="sass-login-email">Sign-in email or work email</label>
      <input id="sass-login-email" name="email" type="email" autoComplete="username" placeholder="you@company.com" value={email} onChange={e=>setEmail(e.target.value)} required/>
      <div className="login-password-heading"><label htmlFor="sass-login-password">Password</label>
       <button className="login-text-action" type="button" aria-controls="sass-login-reset" aria-expanded={recovering} onClick={()=>{setRecovering(v=>!v);setActivating(false)}}>Forgot password?</button>
      </div>
      <div className="login-password-field">
       <input id="sass-login-password" name="password" type={showPassword?'text':'password'} autoComplete="current-password" placeholder="Enter your password" value={password} onChange={e=>setPassword(e.target.value)} required/>
       <button type="button" className="login-password-visibility" onClick={()=>setShowPassword(v=>!v)} aria-label={showPassword?'Hide password':'Show password'} aria-pressed={showPassword} title={showPassword?'Hide password':'Show password'}>{showPassword?<EyeOff size={18}/>:<Eye size={18}/>}</button>
      </div>
      <label className="remember-account"><input type="checkbox" checked={rememberAccount} onChange={e=>setRememberAccount(e.target.checked)}/><span>Remember this account email on this device (not the password)</span></label>
      {err&&<div className="alert error login-error" role="alert">{err}</div>}
      <button className="btn primary login-submit" disabled={loading} type="submit"><span>{loading?'Signing in…':'Sign in to SASS HRM'}</span><ArrowRight size={18}/></button>
     </form>
     <div className="signup-switch">New to SASS HRM? <button type="button" onClick={showSignup}><Settings2 size={15} aria-hidden="true"/> Create Employee / HR / Admin account</button></div>
     <div className="login-secondary">
      <div className="activation-card">
       <button className="activation-toggle" type="button" aria-controls="sass-login-activate" aria-expanded={activating} onClick={()=>{setActivating(v=>!v);setRecovering(false)}}><Fingerprint size={18}/><span>{activating?'Hide employee activation':'Have an invitation token? Activate your account'}</span><ChevronDown size={17} className={activating?'login-rotated':''}/></button>
       {activating&&<form id="sass-login-activate" className="activation-form" onSubmit={async e=>{e.preventDefault();setActivationResult('');try{const result=await req<{message:string}>('/auth/activate','POST',{token:activationToken,new_password:newPassword});setActivationResult(result.message);setActivationToken('');setNewPassword('')}catch(e){setActivationResult((e as Error).message)}}}>
        <label>Invitation token<input value={activationToken} onChange={e=>setActivationToken(e.target.value)} autoComplete="off" required minLength={20}/></label>
        <label>Create password (12+ characters)<input type="password" value={newPassword} onChange={e=>setNewPassword(e.target.value)} autoComplete="new-password" required minLength={12}/></label>
        <button type="submit" className="btn primary">Activate account</button>{activationResult&&<p className="helper-note" role="status">{activationResult}</p>}
       </form>}
      </div>
      {recovering&&<div className="activation-card login-recovery" id="sass-login-reset">
       <div className="login-recovery-heading"><KeyRound size={17}/><strong>Reset your password</strong><button type="button" aria-label="Close password reset" onClick={()=>setRecovering(false)}><X size={17}/></button></div>
       <div className="activation-form">
        <form onSubmit={async e=>{e.preventDefault();setResetBusy(true);setResetNotice('');try{const result=await req<{message:string}>('/auth/password-reset/request','POST',{email:resetEmail});setResetNotice(result.message)}catch(err){setResetNotice((err as Error).message)}finally{setResetBusy(false)}}}>
         <label>Work email<input type="email" required autoComplete="email" value={resetEmail} onChange={e=>setResetEmail(e.target.value)}/></label>
         <button type="submit" className="btn primary" disabled={resetBusy}>Email a one-time reset token</button>
        </form>
        <form onSubmit={async e=>{e.preventDefault();setResetBusy(true);setResetNotice('');try{const result=await req<{message:string}>('/auth/password-reset/confirm','POST',{token:resetToken,new_password:resetPassword});setResetNotice(result.message);setResetToken('');setResetPassword('')}catch(err){setResetNotice((err as Error).message)}finally{setResetBusy(false)}}}>
         <label>Reset token from email<input required minLength={24} autoComplete="off" value={resetToken} onChange={e=>setResetToken(e.target.value)}/></label>
         <label>New password (12+ characters, letters and numbers)<input required type="password" minLength={12} autoComplete="new-password" value={resetPassword} onChange={e=>setResetPassword(e.target.value)}/></label>
         <button type="submit" className="btn primary" disabled={resetBusy}>Save new password</button>
        </form>
        {resetNotice&&<p className="helper-note" role="status">{resetNotice}</p>}
       </div>
      </div>}
     </div>
     </>}
    </div>
    <div className="login-disclaimer"><LockKeyhole size={14}/> Authorized SASS personnel only</div>
   </main>
  </div>
 );
}
export function DialogBox({dialog,close,submit,busy}:{dialog:Dialog;close:()=>void;submit:(body:Rec)=>Promise<string|void>;busy:boolean}){
 const initial:Rec={};for(const f of dialog.fields)initial[f.key]=dialog.fixed?.[f.key]??f.value??'';
 const [form,setForm]=useState<Rec>(initial);
 const [error,setError]=useState('');
 const [attachment,setAttachment]=useState<File|null>(null);
 const [attachmentError,setAttachmentError]=useState('');
 const attachmentInput=useRef<HTMLInputElement>(null);
 const closeButton=useRef<HTMLButtonElement>(null);
 const firstField=useRef<HTMLInputElement|HTMLTextAreaElement|HTMLSelectElement|null>(null);
 useEffect(()=>{
  (firstField.current??closeButton.current)?.focus();
  const esc=(e:KeyboardEvent)=>{if(e.key==='Escape'&&!busy)close()};
  document.addEventListener('keydown',esc);
  return ()=>document.removeEventListener('keydown',esc);
 },[close,busy]);
 const save=async(e:React.FormEvent)=>{
  e.preventDefault();if(busy)return;setError('');
  for(const f of dialog.fields){
   const val=String(form[f.key]??'');
   if(f.required!==false&&!val.trim()){setError(`${f.label} is required.`);return;}
   if(f.minLength!==undefined&&val.trim()&&val.trim().length<f.minLength){setError(`${f.label} must contain at least ${f.minLength} characters.`);return;}
   if(f.type==='number'&&val.trim()){
    const n=Number(val);
    if(!Number.isFinite(n)||f.step===1&&!Number.isInteger(n)||f.min!==undefined&&n<Number(f.min)||f.max!==undefined&&n>Number(f.max)){setError(`Enter a valid value for ${f.label}.`);return;}
   }
  }
  if(('confirm_password' in form) && String(form.confirm_password||'')!==String(form.initial_password||form.new_password||'')){
   setError('The two passwords must match.');return;
  }
  if(dialog.accountDeleteCode!==undefined&&String(form.confirm_code??'').trim()!==dialog.accountDeleteCode){
   setError('Type the exact employee code to confirm deletion.');return;
  }
  const start=form.start_date??form.start_day,end=form.end_date??form.end_day;
  if(start&&end&&String(start)>String(end)){setError('End date must not be before start date.');return;}
  if('change_reason' in form && ('code' in form || 'join_date' in form)){
   const prior=(key:string)=>dialog.fields.find(field=>field.key===key)?.value;
   const identityChanged=('code' in form && String(form.code).trim()!==String(prior('code')??'')) ||
    ('join_date' in form && String(form.join_date)!==String(prior('join_date')??''));
   if(identityChanged && String(form.change_reason||'').trim().length<6){
    setError('A reason of at least 6 characters is required to change an employee code or joining date.');return;
   }
  }
  const body:Rec={...dialog.fixed};for(const f of dialog.fields){const val=form[f.key];body[f.key]=f.key==='manager_id'&&val===''?null:f.type==='number'&&String(val??'').trim()!==''?Number(val):val;}
  delete body.confirm_password;
  if(dialog.documentAttachment&&attachmentError)return;
  if(dialog.documentAttachment&&attachment)body.attachment=attachment;
  const result=await submit(body);
  if(typeof result==='string')setError(result);
 };
 return <div className="modal-overlay" onMouseDown={e=>{if(e.currentTarget===e.target&&!busy)close()}}><div className="modal-box enterprise-workflow-dialog" role="dialog" aria-modal="true" aria-labelledby="sass-dialog-title"><div className="modal-header"><div><span className="eyebrow">SASS HRM / WORKFLOW</span><h2 id="sass-dialog-title">{dialog.title}</h2>{dialog.description&&<p>{dialog.description}</p>}</div><button ref={closeButton} onClick={close} disabled={busy} className="icon-button" aria-label="Close form"><X size={19}/></button></div><form onSubmit={save}>{error&&<p role="alert" className="sass-form-error">{error}</p>}<div className="form-content" data-field-count={dialog.fields.length}>{dialog.fields.map((f,i)=><label className={`field ${f.type==='textarea'?'wide':''}`} key={f.key}>{f.label}{f.type==='textarea'?<textarea ref={i===0?firstField as React.Ref<HTMLTextAreaElement>:undefined} rows={3} maxLength={f.maxLength} value={form[f.key]??''} onChange={e=>setForm(x=>({...x,[f.key]:e.target.value}))} required={f.required!==false} disabled={dialog.documentAttachment&&busy}/>:f.type==='select'?<select ref={i===0?firstField as React.Ref<HTMLSelectElement>:undefined} value={form[f.key]??''} disabled={dialog.documentAttachment&&busy} required={f.required!==false} onChange={e=>setForm(x=>({...x,[f.key]:e.target.value}))}><option value="">Select option</option>{(f.options||[]).map(a=><option key={typeof a==='string'?a:a.value} value={typeof a==='string'?a:a.value}>{typeof a==='string'?a:a.label}</option>)}</select>:<input ref={i===0?firstField as React.Ref<HTMLInputElement>:undefined} value={form[f.key]??''} type={f.type||'text'} autoComplete={f.type==='password'?'new-password':undefined} min={f.min} max={f.max} minLength={f.minLength} maxLength={f.maxLength} pattern={f.pattern} step={f.type==='number'?f.step??'any':undefined} disabled={dialog.documentAttachment&&busy} required={f.required!==false} onChange={e=>setForm(x=>({...x,[f.key]:e.target.value}))}/>}</label>)}
 {dialog.documentAttachment&&<div className="field wide document-attachment-field">
  <label htmlFor="document-attachment">Document file <span>(optional)</span></label>
  <input ref={attachmentInput} id="document-attachment" type="file" accept={DOCUMENT_FILE_ACCEPT} disabled={busy}
   aria-describedby="document-file-format" aria-invalid={Boolean(attachmentError)}
   onChange={e=>{const file=e.currentTarget.files?.[0]??null;setAttachment(file);setAttachmentError(file?documentFileError(file):'')}}/>
  <small id="document-file-format">One file up to 5 MB: PDF, DOCX, XLSX, PPTX, ODT, ODS, ODP, TXT, CSV, PNG or JPEG.</small>
  {attachment&&<div className="document-attachment-selection"><span>{attachment.name} · {documentFileSize(attachment.size)}</span>
   <button type="button" className="btn outline" disabled={busy} onClick={()=>{
    if(attachmentInput.current){attachmentInput.current.value='';attachmentInput.current.focus()}
    setAttachment(null);setAttachmentError('');
   }}>Remove file</button></div>}
  {attachmentError&&<p className="sass-form-error" role="alert">{attachmentError}</p>}
 </div>}
 </div><div className="modal-footer"><Button onClick={close} variant="outline" disabled={busy}>Cancel</Button><button disabled={busy||Boolean(attachmentError)} className={dialog.accountDeleteCode!==undefined||dialog.deleteButtonLabel?'btn danger':'btn primary'} type="submit">{busy?(dialog.accountDeleteCode!==undefined||dialog.deleteButtonLabel?'Deleting…':'Saving…'):dialog.title.startsWith('Acknowledge:')?'I have read this policy — Acknowledge':dialog.method==='DELETE'?(dialog.deleteButtonLabel??'Permanently delete'):(dialog.submitLabel??'Save changes')} <ArrowRight size={15}/></button></div></form></div></div>;
}
function DeveloperConsole(){
 const [dbAudit,setDbAudit]=useState<Rec|null>(null);
 const [dbAuditError,setDbAuditError]=useState('');
 const [dbAuditBusy,setDbAuditBusy]=useState(false);
 const [dbModuleCoverage,setDbModuleCoverage]=useState<Rec[]|null>(null);
 const [dbHistory,setDbHistory]=useState<Rec[]>([]);
 const saveDbVerification=async()=>{setDbAuditBusy(true);setDbAuditError('');try{
   await req<Rec>('/admin/database/verification-runs','POST');
   setDbHistory(await req<Rec[]>('/admin/database/verification-runs'));
   setDbAudit(await req<Rec>('/admin/database/status?probe_tables=true'));
 }catch(e){setDbAuditError((e as Error).message)}finally{setDbAuditBusy(false)}};
 const verifyMysql=async()=>{setDbAuditBusy(true);setDbAuditError('');try{
   const [status,coverage,history]=await Promise.all([
     req<Rec>('/admin/database/status?probe_tables=true'),
     req<Rec>('/admin/database/feature-coverage'),
     req<Rec[]>('/admin/database/verification-runs')]);
   setDbAudit(status);setDbModuleCoverage(coverage.modules||[]);setDbHistory(history);
 }catch(e){setDbAuditError((e as Error).message)}finally{setDbAuditBusy(false)}};
 const [status,setStatus]=useState<Rec|null>(null);
 const [error,setError]=useState('');
 const [loading,setLoading]=useState(false);
 const reload=async()=>{setLoading(true);setError('');try{setStatus(await req<Rec>('/developer/status'))}catch(e){setError((e as Error).message)}finally{setLoading(false)}};
 useEffect(()=>{void reload()},[]);
 useRefreshData(reload);
 return <><Header eyebrow="SYSTEM / RESTRICTED" title="Developer console" desc="Read-only system status and setup checks. No employee details, passwords or JWT secrets are exposed." />
 {error&&<div className="data-error-banner" role="alert">{error}</div>}
 {status&&status.app_version!==webPackage.version&&<div className="data-error-banner" role="alert"><CircleHelp size={20}/><span>This frontend release (v{webPackage.version}) does not match the connected SASS HRM API (v{status.app_version||'unknown'}). Rebuild frontend and backend from the same release before changing HR data. Keep existing MySQL volumes and backups intact.</span></div>}
 <Section title="System status" subtitle="Diagnostic results from the connected API">
  {status?<><div className="metric-line"><div><span>API</span><b>{status.api_status}</b></div><div><span>Database</span><b>{status.database_status}</b></div><div><span>Engine</span><b>{status.database_engine}</b></div><div><span>Tables</span><b>{status.schema_table_count}</b></div></div><p className="muted">Backend {status.app_version} · Checked {fmt(status.checked_at)} · {status.checked_at?.slice(11,19)} UTC</p></>:<p className="muted">{loading?'Checking API and database status…':'Unable to load diagnostics'}</p>}
 </Section>
 {status?.checks&&<Section title="Configuration readiness" subtitle="These checks inspect configuration and record presence—not production security or SMTP delivery"><div className="v27-checks">{status.checks.map((check:Rec)=><div key={check.key} className="v27-check-row"><span className={check.ready?'v27-check-pass':'v27-check-attention'}>{check.ready?<CheckCircle2 size={18}/>:<CircleHelp size={18}/>}</span><div><strong>{check.label}</strong><small>{check.hint}</small></div><Badge value={check.ready?'Configured':'Action needed'}/></div>)}</div><p className="helper-note">SMTP must be tested separately with a real invitation. JWT configuration is never displayed. Only authorized administrators may use this console.</p></Section>}
 <Section title="MySQL database connectivity" subtitle="Administrator-only, read-only checks against the active MySQL instance">
  <div style={{padding:20}}>
   <Button variant="outline" onClick={()=>void verifyMysql()} disabled={dbAuditBusy}>{dbAuditBusy?'Checking…':'Verify all database tables'}</Button>
   <Button variant="outline" onClick={()=>void saveDbVerification()} disabled={dbAuditBusy}>
     Save verification snapshot</Button>
   {dbAuditError&&<p className="data-error-banner" role="alert">{dbAuditError}</p>}
   {dbAudit&&<><div className="metric-line" style={{marginTop:15}}>
     <div><span>Present / required</span><b>{dbAudit.table_count} / {dbAudit.expected_table_count??'—'}</b></div>
     <div><span>Tables readable</span><b>{dbAudit.table_access_passed??'—'}</b></div>
     <div><span>Schema</span><b>{dbAudit.schema_complete?'Complete':'Review needed'}</b></div>
     <div><span>DB foundations only</span><b>{dbAudit.schema_only_table_count??'—'}</b></div>
   </div>
   {dbAudit.schema_complete?<p role="status" className="helper-note">All declared MySQL tables, columns, indexes and foreign keys were found, and the database user could open the available tables. This does not test full business workflows.</p>:<p role="alert" className="data-error-banner">Database verification found issues: {['missing_tables','missing_columns','missing_indexes','missing_foreign_keys','table_access_failures'].map(k=>`${k.replaceAll('_',' ')}: ${(dbAudit[k]||[]).length}`).join(' · ')}. Back up MySQL before making schema changes.</p>}
   <p className="helper-note">The remaining 131 database-foundation tables require operational API and screen verification. Schema checks alone do not establish full workflow functionality. No personal records are read by this check.</p>
   </>}
   {dbModuleCoverage&&<div className="v27-checks" style={{marginTop:14}}>
     <h4>Feature-domain database coverage (table presence only)</h4>
     {dbModuleCoverage.map((m:Rec)=><div key={m.module} className="v27-check-row">
       <div><strong>{m.module}</strong><small>{m.present_count??'Not live verified'} / {m.required_count} tables
       {m.missing_tables?.length?` · Missing: ${m.missing_tables.join(', ')}`:''}</small></div>
       <Badge value={m.state==='complete'?'Present':m.state==='not_live_verified'?'Not verified':'Missing tables'}/>
     </div>)}</div>}
   {!!dbHistory.length&&<div className="v27-checks" style={{marginTop:14}}><h4>Saved verification snapshots</h4>
     {dbHistory.slice(0,5).map((r:Rec)=><div className="v27-check-row" key={r.id}>
       <strong>Run #{r.id} · {r.run_status}</strong><small>{fmt(r.checked_at)} · {r.present_tables} / {r.expected_tables} tables
       · {r.missing_tables+r.missing_columns+r.missing_indexes+r.missing_foreign_keys+r.access_failures} structural/access findings</small>
     </div>)}</div>}
  </div>
 </Section>
 <div className="privacy-banner"><ShieldCheck size={20}/> Database verification reads only schema metadata; saving a snapshot writes audit metadata, not HR records. Use Company setup, Organization settings and Account administration for approved changes.</div>
 </>;
}

function App(){
 const [user,setUser]=useState<Rec|null>(null);const [checking,setChecking]=useState(true);
 const [sessionCheckError,setSessionCheckError]=useState('');
 const [sessionCheckAttempt,setSessionCheckAttempt]=useState(0);
 const [page,setPage]=useState(()=>pageFromPath(window.location.pathname)==='assistant'?'dashboard':pageFromPath(window.location.pathname)||'dashboard');const[mobileMenu,setMobileMenu]=useState(false);
 const [aiDockOpen,setAiDockOpen]=useState(()=>pageFromPath(window.location.pathname)==='assistant');
 const [candidateFocus,setCandidateFocus]=useState<number|null>(null);
 const contentRef=useRef<HTMLElement|null>(null);
 const [unreadNotifications,setUnreadNotifications]=useState(0);
 const inboxRefreshSequence=useRef(0);
 const bellInFlight=useRef<{token:string;sequence:number}|null>(null);
 const [bellState,setBellState]=useState<'loading'|'ready'|'failed'>('loading');
 const [routeError,setRouteError]=useState<{kind:'not-found'|'forbidden';path:string;label:string}|null>(null);
 const [data,setData]=useState<Record<string,Rec[]>>({});const [privateProfile,setPrivateProfile]=useState<Rec>({});const[report,setReport]=useState<Rec|null>(null);
 const [employeeFilters,setEmployeeFilters]=useState(noEmployeeFilters);
 const [accountFilters,setAccountFilters]=useState(noAccountFilters);
 const inviteInFlight=useRef(false);
 const [sendingInvite,setSendingInvite]=useState(false);
 const [documentOverrides,setDocumentFilters]=useState<Partial<DocumentFilters>>({});
 const [approvalFilter,setApprovalFilter]=useState<string|null>(null);
 const [leaveStatus,setLeaveStatus]=useState('All statuses');
 const [leaveFilterCategory,setLeaveFilterCategory]=useState('');
 const [leaveAfter,setLeaveAfter]=useState('');
 const [leaveBefore,setLeaveBefore]=useState('');
 const [dialog,setDialog]=useState<Dialog|null>(null);const[busy,setBusy]=useState(false);
 const [surveyView,setSurveyView]=useState<Rec|null>(null);

 const[toast,setToast]=useState<{type:'success'|'error';text:string}|null>(null);const[search,setSearch]=useState('');
 const dataRefreshSequence=useRef(0);
 const writeInFlight=useRef<{token:string}|null>(null);
 const[notificationsOpen,setNotificationsOpen]=useState(false);const [loadingData,setLoadingData]=useState(false);const [navFilter,setNavFilter]=useState('');
 const [loadFailures,setLoadFailures]=useState<string[]>([]);
 const [lastSync,setLastSync]=useState<string>('');
 const [connectionIssue,setConnectionIssue]=useState(false);
 const [sessionNotice,setSessionNotice]=useState('');
 const [collapsedGroups,setCollapsedGroups]=useState<Record<string,boolean>>({});
 const [workspaceOpen,setWorkspaceOpen]=useState(false);
 const [organizationName,setOrganizationName]=useState('SASS Innovations');
 const [leaveZone,setLeaveZone]=useState<string|null>(null);
 const orgRefresh=useRef(0);
 const workspaceDisplay=useWorkspacePreferences(user?Number(user.id):null,req);
 const clearWorkspaceDisplay=workspaceDisplay.clear;
 const isHR=user?.role==='admin';const management=!!user&&user.role!=='employee';
 const reloadOrganization=useCallback(async()=>{
  const token=sessionStorage.getItem('sass_token');
  if(!user||!token)return;
  const sequence=++orgRefresh.current;
  try{
   const profile=await req<{name:string;leave_timezone?:string}>('/organization/identity');
   if(sequence!==orgRefresh.current||token!==sessionStorage.getItem('sass_token'))return;
   setOrganizationName(profile?.name||'SASS Innovations');
   let zone=profile?.leave_timezone||'UTC';
   try{leaveDateInZone(zone)}catch{zone='UTC'}
   setLeaveZone(zone);
  }catch{/* Keep the last known organization settings; Refresh data can retry. */}
 },[user]);
 useRefreshData(reloadOrganization);
 useEffect(()=>{void reloadOrganization()},[reloadOrganization]);
 const logout=useCallback(()=>{writeInFlight.current=null;setBusy(false);setDialog(null);setToast(null);clearWorkspaceDisplay();dataRefreshSequence.current++;inboxRefreshSequence.current++;bellInFlight.current=null;setBellState('loading');setNotificationsOpen(false);setUnreadNotifications(0);setLoadingData(false);setLastSync('');setWorkspaceOpen(false);setOrganizationName('SASS Innovations');setLeaveZone(null);sessionStorage.removeItem('sass_token');setUser(null);setLeaveStatus('All statuses');setLeaveFilterCategory('');setLeaveAfter('');setLeaveBefore('');setData({});setPrivateProfile({});setLoadFailures([]);setReport(null);setPage('dashboard');setRouteError(null);window.history.replaceState(null,'','/sign-in')},[clearWorkspaceDisplay]);
 const signOut=useCallback(async()=>{try{await req('/auth/logout-current','POST');logout()}catch{logout();setSessionNotice('Signed out locally. Server session revocation could not be confirmed. Sign in again and use My Account Security to revoke all sessions if needed.')}},[logout]);
 useEffect(()=>{
   const expired=()=>{logout();setSessionNotice('Your session expired or was revoked. Sign in again to continue securely.');};
   const lost=()=>setConnectionIssue(true);
   const restored=()=>setConnectionIssue(false);
   // The browser going online does not prove the HRM backend has recovered.
   const offline=()=>{setConnectionIssue(true);reportHrmConnectionLost();};
   window.addEventListener(HRM_SESSION_EXPIRED,expired);
   window.addEventListener(HRM_CONNECTION_LOST,lost);
   window.addEventListener(HRM_CONNECTION_RESTORED,restored);
   window.addEventListener('offline',offline);
   if(navigator.onLine===false)offline();
   return ()=>{window.removeEventListener(HRM_SESSION_EXPIRED,expired);window.removeEventListener(HRM_CONNECTION_LOST,lost);window.removeEventListener(HRM_CONNECTION_RESTORED,restored);window.removeEventListener('offline',offline)};
 },[logout]);
 // An unavailable API is not an expired session. Keep the token and deep link
 // until the server can confirm identity, without exposing signed-in screens.
 useEffect(()=>{
  const token=sessionStorage.getItem('sass_token');
  if(!token){setChecking(false);return}
  let active=true;
  setChecking(true);setSessionCheckError('');
  void req<Rec>('/auth/me').then(profile=>{
   if(!active||token!==sessionStorage.getItem('sass_token'))return;
   if(!profile||!Number.isSafeInteger(profile.id)||profile.id<=0||
      !['admin','manager','employee'].includes(profile.role)||typeof profile.name!=='string'){
    throw new Error('The server returned an invalid account response.');
   }
   setUser(profile);
  }).catch(error=>{
   if(!active||token!==sessionStorage.getItem('sass_token'))return;
   if(error instanceof WorkspaceRequestError&&error.status===401){logout();return}
   setSessionCheckError('The HRM API could not verify your session. Check the connection and try again.');
  }).finally(()=>{if(active)setChecking(false)});
  return()=>{active=false};
 },[logout,sessionCheckAttempt]);
 const refresh=useCallback(async(retry?:readonly string[])=>{
  const token=sessionStorage.getItem('sass_token');
  if(!user||!token)return;
  const sequence=++dataRefreshSequence.current;
  setLoadingData(true);
  const entry=selectWorkspaceSources(entities,user.role,retry);
  const inboxSequence=entry.some(([key])=>key==='notifications')?++inboxRefreshSequence.current:null;
  const values=await Promise.allSettled(entry.map(([_,url])=>req(url)));
  if(sequence!==dataRefreshSequence.current||token!==sessionStorage.getItem('sass_token'))return;
  const next:Record<string,Rec[]>={};
  const failed:string[]=[];
  const clear:string[]=[];
  entry.forEach(([key],i)=>{
   const item=values[i];
   if(item.status==='rejected'||!isExpectedWorkspacePayload(key,item.value)){
    if(key==='notifications'&&inboxSequence!==inboxRefreshSequence.current)return;
    failed.push(key);
    if(key==='notifications')setBellState('failed');
    if(item.status==='rejected'&&shouldDiscardWorkspaceSource(item.reason)){
     if(key==='reports')setReport(null);
     else if(key==='privateProfile')setPrivateProfile({});
     else if(key==='notifications'){if(inboxSequence===inboxRefreshSequence.current){clear.push(key);setUnreadNotifications(0);}}
     else clear.push(key);
    }
    return;
   }
   if(key==='notifications'){
    if(inboxSequence===inboxRefreshSequence.current){
     const inbox=item.value as {items:Rec[];unread_count:number};
     next.notifications=inbox.items;setUnreadNotifications(inbox.unread_count);setBellState('ready');
    }
   }else if(key==='reports')setReport(item.value as Rec);
   else if(key==='privateProfile')setPrivateProfile(item.value as Rec);
   else next[key]=item.value as Rec[];
  });
  const authorized=new Set(selectWorkspaceSources(entities,user.role).map(([key])=>key));
  if(!authorized.has('reports'))setReport(null);
  setLoadFailures(previous=>collectWorkspaceFailures(previous,entry.filter(([key])=>key!=='notifications'||inboxSequence===inboxRefreshSequence.current).map(([key])=>key),failed,!!retry).filter(key=>authorized.has(key)));
  setData(previous=>{
   const merged={...previous,...next};
   for(const key in merged)if(!authorized.has(key)||clear.includes(key))delete merged[key];
   return merged;
  });
  if(failed.length<entry.length)setLastSync(new Date().toLocaleTimeString());
  setLoadingData(false);
 },[user]);
 useEffect(()=>{refresh()},[refresh]);
 const refreshInboxBell=useCallback(async(force=true)=>{
  const token=sessionStorage.getItem('sass_token');
  if(!token||(!force&&(writeInFlight.current?.token===token||bellInFlight.current?.token===token)))return;
  const request={token,sequence:++inboxRefreshSequence.current};
  bellInFlight.current=request;
  const current=()=>request.sequence===inboxRefreshSequence.current&&request.token===sessionStorage.getItem('sass_token');
  try{
   const payload=await req<{items:Rec[];unread_count:number}>(entities.notifications);
   if(!current())return;
   if(!isExpectedWorkspacePayload('notifications',payload))throw new Error('Unexpected notification response.');
   setData(previous=>({...previous,notifications:payload.items}));
   setUnreadNotifications(payload.unread_count);setBellState('ready');
   setLoadFailures(previous=>previous.filter(key=>key!=='notifications'));
  }catch(e){
   if(!current())return;
   if(shouldDiscardWorkspaceSource(e)){
    setData(previous=>({...previous,notifications:[]}));setUnreadNotifications(0);
   }
   setBellState('failed');
  }finally{if(bellInFlight.current===request)bellInFlight.current=null}
 },[]);
 const signedInAccount=user?.id;
 useEffect(()=>{
  if(!signedInAccount)return;
  let last=0;
  const refreshVisible=()=>{
   if(document.visibilityState==='hidden'||!sessionStorage.getItem('sass_token')||writeInFlight.current||Date.now()-last<1000)return;
   last=Date.now();
   void refreshInboxBell(false);
   window.dispatchEvent(new Event(INBOX_CHANGED_EVENT));
  };
  refreshVisible();
  const timer=window.setInterval(refreshVisible,INBOX_REFRESH_INTERVAL_MS);
  window.addEventListener('focus',refreshVisible);
  document.addEventListener('visibilitychange',refreshVisible);
  return()=>{window.clearInterval(timer);window.removeEventListener('focus',refreshVisible);document.removeEventListener('visibilitychange',refreshVisible)};
 },[signedInAccount,refreshInboxBell]);
 // Refresh open leave views on the same focus and visibility cycle as the inbox.
 useEffect(()=>{
  if(!signedInAccount||(page!=='leave'&&!(page==='approvals'&&management)))return;
  const source=page;
  let sequence=0;
  const sync=async()=>{
   const token=sessionStorage.getItem('sass_token');
   if(!token||writeInFlight.current||document.visibilityState==='hidden')return;
   const version=dataRefreshSequence.current, request=++sequence;
   const current=()=>request===sequence&&version===dataRefreshSequence.current&&
    token===sessionStorage.getItem('sass_token')&&!writeInFlight.current;
   try{
    const rows=await req<Rec[]>(entities[source]);
    if(!current())return;
    if(!isExpectedWorkspacePayload(source,rows))throw new Error('Unexpected leave response');
    setData(prev=>({...prev,[source]:rows}));
    setLoadFailures(prev=>prev.includes(source)?prev.filter(key=>key!==source):prev);
   }catch(error){
    if(!current())return;
    if(shouldDiscardWorkspaceSource(error))setData(prev=>({...prev,[source]:[]}));
    setLoadFailures(prev=>prev.includes(source)?prev:[...prev,source]);
   }
  };
  void sync();
  window.addEventListener(INBOX_CHANGED_EVENT,sync);
  return()=>{sequence++;window.removeEventListener(INBOX_CHANGED_EVENT,sync)};
 },[signedInAccount,page,management]);
 const rowsFor=(key:string)=>{const value=data[key];return Array.isArray(value)?value.filter((row):row is Rec=>!!row&&typeof row==='object'):[]};
 const scoped=(arr:Rec[])=>{const rows=Array.isArray(arr)?arr.filter(row=>!!row&&typeof row==='object'):[];return !search?rows:rows.filter(r=>Object.values(r).some(v=>String(v??'').toLowerCase().includes(search.toLowerCase())))};
 const notify=(text:string,type:'success'|'error'='success')=>setToast({type,text});
 const action=async(path:string,method='POST',body?:unknown,success='Changes saved successfully')=>{
  const token=sessionStorage.getItem('sass_token');
  if(!token||writeInFlight.current?.token===token)return;
  const transaction={token};
  const current=()=>writeInFlight.current===transaction&&sessionStorage.getItem('sass_token')===token;
  writeInFlight.current=transaction;setBusy(true);
  try{
   const pendingFile=path==='/documents'&&method==='POST'?(body as Rec|undefined)?.attachment:undefined;
   if(pendingFile instanceof File){
    const encoded=await encodeDocumentFile(pendingFile);
    if(!current())return;
    body={...(body as Rec),attachment:encoded};
   }
   const result=await req<Rec>(path,method,body);
   if(!current())return;
   notify(success);setDialog(null);
   if(method==='PATCH'&&/^\/notifications\/\d+\/read$/.test(path)){
    await refreshInboxBell();
    if(current())window.dispatchEvent(new Event(INBOX_CHANGED_EVENT));
    return;
   }
   if(method==='DELETE'&&/^\/admin\/accounts\/\d+$/.test(path)){const deletedId=Number(path.split('/').pop());setData(previous=>({...previous,employees:(previous.employees||[]).filter(e=>Number(e.id)!==deletedId),accounts:(previous.accounts||[]).map(e=>Number(e.id)===deletedId?{...e,account_deleted_at:new Date().toISOString(),account_active:0,pending_invites:0}:e)}));setAccountFilters(noAccountFilters);}
   if(path===`/admin/accounts/${user?.id}/profile`||(path===`/employees/${user?.id}`&&result?.sessions_revoked)){logout();return;}
   if(path===`/employees/${user?.id}`){
    try{const profile=await req<Rec>('/auth/me');if(current())setUser(profile)}catch{/* The write already succeeded. Refresh can recover the profile. */}
   }
   if(current())await refresh();
   if(current())window.dispatchEvent(new Event(REFRESH_DATA_EVENT));
  }catch(e){
   if(current()){
    if(path==='/documents'&&method==='POST')return (e as Error).message;
    notify((e as Error).message,'error');
   }
  }
  finally{if(writeInFlight.current===transaction){writeInFlight.current=null;setBusy(false)}}
 };
 const leaveNoticeActions=(item:Rec,disabled:boolean)=>{
  if(!management||item.leave_status!=='Pending'||!item.leave_request_id||item.is_archived)return null;
  const review=(decision:'Approved'|'Rejected')=>{
   const label=decision==='Approved'?'Approve':'Reject';
   setNotificationsOpen(false);
   setDialog({title:label+' leave request #'+item.leave_request_id,description:item.body,
    path:`/leave/${item.leave_request_id}/decision`,method:'POST',fields:[],
    fixed:{decision,notification_id:item.id},submitLabel:label,success:'Leave '+decision.toLowerCase()+'. Employee notified.'});
  };
  return <div className="leave-alert-actions">
   <button type="button" disabled={busy||disabled} onClick={()=>review('Approved')}>Approve</button>
   <button type="button" disabled={busy||disabled} onClick={()=>review('Rejected')}>Reject</button>
  </div>;
 };
 const open=(title:string,path:string,fields:Field[],description='',method='POST',fixed?:Rec)=>setDialog({title,path,fields,description,method,fixed});
 const askUpdate=(path:string,key:string,value:string|number,msg='Updated successfully')=>action(path,'PATCH',{[key]:value},msg);
 const col=(key:string,label?:string,render?:Column['render']):Column=>({key,label:label||titleCase(key),render});
 const employeeOptions=rowsFor('employees').map(e=>({label:`${e.name} (${e.code})`,value:String(e.id)}));
 const interviewTime=()=>{const t=new Date(Date.now()+86400000);return new Date(t.getTime()-t.getTimezoneOffset()*60000).toISOString().slice(0,16)};
 const employeeField:Field={key:'employee_id',label:'Employee',type:'select',options:employeeOptions};
 const documentFields=(entry?:Rec):Field[]=>[
  {key:'title',label:'Document title',value:entry?.title,minLength:3,maxLength:120},
  {key:'document_type',label:'Document type',type:'select',options:['Contract','HR Form','Compliance','Certificate','Other'],value:entry?.document_type??'HR Form'}
 ];
 const registerDocument=()=>setDialog({
  title:'Register document',path:'/documents',method:'POST',fields:[employeeField,...documentFields()],
  description:'Add a record with an optional file. Attachments are scanned and encrypted before saving.',
  documentAttachment:true,submitLabel:'Register document',success:'Document registered.'
 });
 const editDocument=(entry:Rec)=>setDialog({
  title:'Edit document details',path:`/documents/${entry.id}`,method:'PATCH',fields:documentFields(entry),
  description:'Edit the title or type. If either changes, the document will need a new HR review. Past reviews are kept.',
  success:'Document details saved.'
 });
 const deleteDocument=(entry:Rec)=>setDialog({
  title:'Delete document record',path:`/documents/${entry.id}`,method:'DELETE',fields:[],
  description:`Remove “${entry.title}” for ${entry.employee_name} from the Employee documents register? Audit and review history are kept. ${entry.attachment_name?'The attached file will be deleted. ':''}No file in the Secure Document Vault will be deleted.`,
  fixed:{confirm:'DELETE'},deleteButtonLabel:'Delete document',success:'Document removed from the register.'
 });
 useEffect(()=>{setDocumentFilters({});setApprovalFilter(null)},[page,user?.id]);
 const canOpenPage=useCallback((key:string)=>{
  key=canonicalPage(key);
  const entry=menus.find(m=>m.key===key);
  if(!entry||!user||!PAGE_ROUTES[key])return false;
  if(entry.only==='admin'&&user.role!=='admin')return false;
  if(entry.only==='management'&&user.role==='employee')return false;
  if(key==='approvals'&&!['admin','manager'].includes(user.role))return false;
  if(key==='developer'&&!user.developer_access)return false;
  return true;
 },[user]);
 const applyPage=(key:string)=>{
  setRouteError(null);setPage(key);setSearch('');setDocumentFilters({});setApprovalFilter(null);setEmployeeFilters(noEmployeeFilters);setAccountFilters(noAccountFilters);setNavFilter('');setMobileMenu(false);
  setDialog(null);setNotificationsOpen(false);setWorkspaceOpen(false);
  contentRef.current?.scrollTo(0,0);
 };
 useLayoutEffect(()=>{
  if('scrollRestoration' in history) history.scrollRestoration='manual';
  contentRef.current?.scrollTo(0,0);
 },[page]);
 // All module buttons and cards navigate through the same address-bar router.
 const setActive=(key:string)=>{
  key=canonicalPage(key);
  if(key==='assistant'){setAiDockOpen(true);setMobileMenu(false);return;}
  if(!canOpenPage(key)){notify('You do not have permission to open this feature.','error');return;}
  const href=pageUrl(key);
  if(window.location.pathname!==href)window.history.pushState({sassPage:key},'',href);
  applyPage(key);
 };
 // Refresh, direct links, browser Back/Forward and new tabs resolve the same URL.
 useEffect(()=>{
  if(!user)return;
  const syncRoute=()=>{
    const requested=pageFromPath(window.location.pathname);
    if(requested==='assistant'){
      window.history.replaceState({sassPage:'dashboard'},'',pageUrl('dashboard'));
      setAiDockOpen(true);applyPage('dashboard');return;
    }
    if(!requested && window.location.pathname!=='/sign-in'){
      // Do not silently show Overview at an invalid deep link.
      setRouteError({kind:'not-found',path:window.location.pathname,label:'Unknown feature'});
      setPage('__unavailable__');setMobileMenu(false);setDialog(null);
      return;
    }
    if(requested && !canOpenPage(requested)){
      // Frontend only provides an explanation; the API remains the authority.
      setRouteError({kind:'forbidden',path:window.location.pathname,label:menus.find(m=>m.key===requested)?.label||'Restricted feature'});
      setPage('__unavailable__');setMobileMenu(false);setDialog(null);
      return;
    }
    const safe=requested||'dashboard';
    if(window.location.pathname!==pageUrl(safe))window.history.replaceState({sassPage:safe},'',pageUrl(safe));
    applyPage(safe);
  };
  syncRoute();
  window.addEventListener('popstate',syncRoute);
  return()=>window.removeEventListener('popstate',syncRoute);
 },[user,canOpenPage]);
 // Ctrl+K opens role-scoped record search from any feature page.
 useEffect(()=>{
  if(!user)return;
  const onSearch=(event:KeyboardEvent)=>{
   if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='k'){
    event.preventDefault();setActive('globalsearch');
   }
  };
  window.addEventListener('keydown',onSearch);
  return ()=>window.removeEventListener('keydown',onSearch);
 },[user,canOpenPage]);
 // Document title distinguishes each feature even when browser tabs are duplicated.
 useEffect(()=>{
  document.title=`${page==='__unavailable__'?'Page unavailable':menus.find(m=>m.key===page)?.label||'Overview'} | SASS HRM — SASS INNOVATIONS ENTERPRISE`;
 },[page]);
 const readable=menus.filter(m=>canOpenPage(m.key));
 const title=page==='__unavailable__'?'Page unavailable':menus.find(m=>m.key===page)?.label||'Overview';
 const stats=report?.stats||{};
 const totalPeople=rowsFor('employees').length;
 const pendingLeaves=rowsFor('leave').filter(x=>x.status==='Pending');
 const unread=unreadNotifications;
 const person=user||{};
 function boxTable(key:string,cols:Column[],actions?:(r:Rec)=>React.ReactNode,empty?:string){return <Table rows={scoped(rowsFor(key))} cols={cols} actions={actions} emptyLabel={empty} allCount={rowsFor(key).length} onClearSearch={()=>setSearch('')}/>}
 async function downloadProtectedCSV(path:string,filename:string){
  try{
   const token=sessionStorage.getItem('sass_token');
   if(!token)throw Error('Sign in to download your records');
   const response=await hrmFetch(API+path,{headers:{Authorization:`Bearer ${token}`},cache:'no-store'});
   if(!response.ok){let detail='Export failed';try{const error=await response.json();if(typeof error.detail==='string')detail=error.detail}catch{}throw Error(detail)}
   const blob=await response.blob();const url=URL.createObjectURL(blob);
   try{const link=document.createElement('a');link.href=url;link.download=filename;link.click()}
   finally{window.setTimeout(()=>URL.revokeObjectURL(url),1000)}
   notify('CSV export downloaded');
  }catch(e){notify((e as Error).message,'error')}
 }
 async function downloadDocument(entry:Rec){
  const token=sessionStorage.getItem('sass_token');
  if(!token)return;
  const current=()=>sessionStorage.getItem('sass_token')===token;
  try{
   const response=await hrmFetch(API+`/documents/${entry.id}/attachment/download`,{headers:{Authorization:`Bearer ${token}`},cache:'no-store'});
   if(!response.ok){let detail='Could not download the document';try{const error=await response.json();if(typeof error.detail==='string')detail=error.detail}catch{}throw Error(detail)}
   const blob=await response.blob();
   if(!current())return;
   const url=URL.createObjectURL(blob);
   try{const link=document.createElement('a');link.href=url;link.download=String(entry.attachment_name);link.click()}
   finally{window.setTimeout(()=>URL.revokeObjectURL(url),1000)}
  }catch(e){if(current())notify((e as Error).message,'error')}
 }
 function exportCSV(){const token=sessionStorage.getItem('sass_token');hrmFetch(API+'/reports/departments.csv',{headers:token?{Authorization:`Bearer ${token}`}:{}}).then(async response=>{if(!response.ok)throw Error('Export failed');return response.blob()}).then(blob=>{const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='sass-department-summary.csv';a.click();URL.revokeObjectURL(url)}).catch(e=>notify((e as Error).message,'error'))}
 const exportMyRecords=async()=>{
  try{const data=await req<Rec>('/privacy/export-me');const blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'});
   const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=`sass-my-hr-records-${person.code}.json`;a.click();URL.revokeObjectURL(url);notify('Personal records exported locally');}
  catch(e){notify((e as Error).message,'error')}
 };
 const makeManagedAccount=()=>open('Create sign-in account','/admin/accounts/create',[
  {key:'name',label:'Full name'},{key:'email',label:'Sign-in email',type:'email'},
  {key:'work_email',label:'Work email (optional; defaults to sign-in email)',type:'email',required:false},
  {key:'designation',label:'Designation'},{key:'department',label:'Department'},
  {key:'location',label:'Office location'},
  {key:'work_mode',label:'Work mode',type:'select',options:['Remote','Hybrid','On-site'],value:'Hybrid'},
  {key:'role',label:'Access role',type:'select',options:[{value:'employee',label:'Employee — personal HR'}, {value:'hr_subadmin',label:'HR Sub-Admin — team workflows, no full HR administration'}, {value:'manager',label:'Manager — team approvals'}, {value:'admin',label:'HR Administrator — HR administration'}, {value:'developer_admin',label:'Developer Administrator — administrator + restricted diagnostics'}],value:'employee'},
  {key:'initial_password',label:'Set initial password (12+ characters, letters and numbers)',type:'password'},
  {key:'confirm_password',label:'Confirm initial password',type:'password'}
 ],'Only existing administrators may create accounts. New users can sign in immediately with the initial password. Share it privately and ask them to change it. Passwords are hashed and cannot be viewed later.');
 const editManagedAccount=(employee:Rec)=>open(`Edit account: ${employee.name}`,`/admin/accounts/${employee.id}/profile`,[
  {key:'code',label:'Employee code',value:employee.code,minLength:3,maxLength:50,pattern:'[A-Za-z0-9][A-Za-z0-9._-]{2,49}'},
  {key:'name',label:'Full name',value:employee.name},
  {key:'email',label:'Sign-in email',type:'email',value:employee.email},
  {key:'work_email',label:'Work email',type:'email',value:employee.work_email||employee.email},
  {key:'designation',label:'Designation',value:employee.designation},
  {key:'department',label:'Department',value:employee.department},
  {key:'location',label:'Office location',value:employee.location},
  {key:'work_mode',label:'Work mode',type:'select',options:['Remote','Hybrid','On-site'],value:employee.work_mode||'Hybrid'},
  {key:'join_date',label:'Joining date',type:'date',value:employee.join_date?.slice(0,10)},
  {key:'change_reason',label:'Reason for changing employee code or joining date',type:'textarea',required:false,maxLength:450}
 ],`Database ID ${employee.id} stays unchanged. A reason is required for employee code or joining date edits. Email changes revoke this employee's existing sessions. Roles and passwords are managed separately.`, 'PATCH');
 const updateAccountRole=(employee:Rec)=>open(`Change role: ${employee.name}`,`/admin/accounts/${employee.id}/role`,[
  {key:'role',label:'New access role',type:'select',options:[{value:'employee',label:'Employee'}, {value:'hr_subadmin',label:'HR Sub-Admin — limited team permissions'}, {value:'manager',label:'Manager'}, {value:'admin',label:'HR Administrator'}, {value:'developer_admin',label:'Developer Administrator'}],value:employee.access_tier||employee.role}
 ],'Changing a role will revoke all existing JWT sessions.','PATCH');
 const setAccountPassword=(employee:Rec)=>open(`Set password: ${employee.name}`,`/admin/accounts/${employee.id}/set-password`,[
   {key:'new_password',label:'New password (12+ characters, letters and numbers)',type:'password'},
   {key:'confirm_password',label:'Confirm new password',type:'password'}
 ],'This securely changes the account password, activates the account and revokes all previous sessions. Only use for authorized password recovery.');
 const deleteManagedAccount=(employee:Rec)=>setDialog({
  title:`Permanently delete sign-in: ${employee.name}`,
  description:`This removes sign-in access for ${employee.email}, signs out all devices and invalidates invitations and reset links. It cannot be undone. The employee disappears from current employee lists. Historical HR and payroll records remain, and the account can no longer use self-service.`,
  path:`/admin/accounts/${employee.id}`,method:'DELETE',accountDeleteCode:String(employee.code),
  fields:[{key:'confirm_code',label:`Type ${employee.code} to confirm`,maxLength:191}],
  success:'Account deleted and removed from current employee lists. Historical records were kept.'
 });
 const revokeAccountSessions=(employee:Rec)=>{if(window.confirm(`Sign out all sessions for ${employee.name}?`))action(`/admin/accounts/${employee.id}/revoke-sessions`,'POST',{},'All previous sessions revoked')};
 const setDeveloperGrant=(employee:Rec)=>{const enabled=!Boolean(employee.developer_access);if(window.confirm(`${enabled?'Enable':'Disable'} read-only developer diagnostics for ${employee.name}?`))action(`/admin/accounts/${employee.id}/developer`,'PATCH',{enabled},'Developer access updated; sessions revoked')};
 const createInvite=async(employee:Rec)=>{
  const token=sessionStorage.getItem('sass_token');
  if(inviteInFlight.current||busy||!token)return;
  const replacing=Number(employee.pending_invites)>0;
  const prompt=replacing
   ?`Send a replacement activation email to ${employee.email}? Any previous unused invitation link will stop working.`
   :`Send a one-time activation email to ${employee.email}?`;
  if(!window.confirm(prompt))return;
  inviteInFlight.current=true;setSendingInvite(true);
  try{const result=await req<{message:string}>('/admin/invitations','POST',{employee_id:employee.id});if(token===sessionStorage.getItem('sass_token')){notify(result.message);await refresh()}}
  catch(e){if(token===sessionStorage.getItem('sass_token'))notify((e as Error).message,'error')}
  finally{inviteInFlight.current=false;setSendingInvite(false)}
 };
 const refreshCurrentPage=async()=>{
  // Shared tables and current module records stay in sync without discarding forms.
  await refresh();
  window.dispatchEvent(new Event(REFRESH_DATA_EVENT));
 };
 const makeEmployee=()=>open('Add employee','/employees',[
  {key:'name',label:'Full name'}, {key:'email',label:'Work email',type:'email'},
  {key:'designation',label:'Designation'},{key:'department',label:'Department',type:'select',options:rowsFor('departments').map(x=>x.name)},
  {key:'location',label:'Office location'},{key:'work_mode',label:'Working arrangement',type:'select',options:['On-site','Hybrid','Remote'],value:'Hybrid'},
  {key:'role',label:'Access role',type:'select',options:['employee','manager'],value:'employee'}
 ],'New accounts require separate secure credential provisioning.');
 const editEmployee=(employee:Rec)=>open(`Edit employee: ${employee.name}`,`/employees/${employee.id}`,[
  {key:'code',label:'Employee code',value:employee.code,minLength:3,maxLength:50,pattern:'[A-Za-z0-9][A-Za-z0-9._-]{2,49}'},
  {key:'name',label:'Official full name',value:employee.name,maxLength:100},
  {key:'email',label:'Sign-in email',type:'email',value:employee.email,maxLength:200},
  {key:'work_email',label:'Work email',type:'email',value:employee.work_email||employee.email,maxLength:200},
  {key:'designation',label:'Designation',value:employee.designation,maxLength:120},
  {key:'department',label:'Department',value:employee.department,maxLength:100},
  {key:'location',label:'Office / location',value:employee.location,maxLength:100},
  {key:'work_mode',label:'Work mode',type:'select',options:['Remote','Hybrid','On-site'],value:employee.work_mode},
  {key:'join_date',label:'Joining date',type:'date',value:employee.join_date?.slice(0,10)},
  {key:'manager_id',label:'Reporting manager (optional)',type:'select',required:false,options:rowsFor('employees').filter(p=>p.id!==employee.id&&['admin','manager'].includes(p.role)).map(p=>({label:`${p.name} (${p.code})`,value:String(p.id)})),value:employee.manager_id??''},
  {key:'change_reason',label:'Reason for code / joining date change',type:'textarea',required:false,maxLength:450}
 ],`Employee code example: SASS0047. HR administrators can update employment information. Enter a reason (6+ characters) if changing the code or joining date. Database ID, role, password and permissions are never changed here. Email edits revoke the employee's sessions.`, 'PATCH');
 const activeLeaveCategories=rowsFor('entitlements').filter(r=>r.active!==0&&r.active!==false);
 const leaveChoices=(previous?:string)=>{
  const choices=activeLeaveCategories.map(r=>({value:String(r.leave_type),label:`${r.leave_type} · max ${r.max_days??30} days${r.notice_days?` · ${r.notice_days} days’ notice`:''}`}));
  return previous&&!choices.some(option=>option.value===previous)
   ? [{value:previous,label:previous+' (current request)'},...choices]:choices;
 };
 const filteredLeaveRows=rowsFor('leave').filter(r=>(leaveStatus==='All statuses'||r.status===leaveStatus)
  && (!leaveFilterCategory||r.leave_type===leaveFilterCategory)
  && leaveOverlaps({start_date:String(r.start_date),end_date:String(r.end_date)},leaveAfter,leaveBefore));
 const categorySettingsFields=(r?:Rec):Field[]=>[
  {key:'days',label:'Annual allowance (days)',type:'number',value:r?.days,min:0,max:365,step:1},
  {key:'max_days',label:'Maximum calendar days per request',type:'number',value:r?.max_days??30,min:1,max:365,step:1},
  {key:'notice_days',label:'Minimum calendar days’ notice',type:'number',value:r?.notice_days??0,min:0,max:365,step:1},
  {key:'description',label:'Category description (optional)',type:'textarea',value:r?.description??'',required:false,maxLength:500}
 ];
 const addLeaveCategory=(name='')=>open('Add leave category','/leave/entitlements',[
  {key:'leave_type',label:'Leave category name',value:name,minLength:2,maxLength:80},...categorySettingsFields()
 ],'Use your approved HR policy. These settings do not calculate pay or override eligibility.');
 const editLeaveCategory=(r:Rec)=>open('Settings: '+r.leave_type,`/leave/entitlements/${encodeURIComponent(r.leave_type)}`,[
  ...(!r.has_requests?[{key:'leave_type',label:'Leave category name',value:r.leave_type,minLength:2,maxLength:80}]:[]),
  ...categorySettingsFields(r)
 ],r.has_requests?'This category has leave history. Its name is locked; archive it if no longer offered.':'Request limits apply to new or rescheduled requests. Allowances are checked when a request is approved.','PATCH');
 const makeLeave=()=>{
  const earliest=leaveDateInZone(leaveZone||'UTC');
  open('Apply for leave','/leave',[
  {key:'leave_type',label:'Leave category',type:'select',options:leaveChoices()},
  {key:'start_date',label:'Start date',type:'date',value:earliest,min:earliest},{key:'end_date',label:'End date',type:'date',value:earliest,min:earliest},
  {key:'reason',label:'Reason',type:'textarea',minLength:3,maxLength:500}
 ],`Leave dates use the organization time zone (${leaveZone||'UTC'}). Your manager or HR can review the submitted request.`);
 };
 const editLeaveRequest=(r:Rec)=>open('Edit pending leave request',`/leave/${r.id}`,[
  {key:'leave_type',label:'Leave category',type:'select',value:r.leave_type,options:leaveChoices(r.leave_type)},
  {key:'start_date',label:'Start date',type:'date',value:r.start_date},{key:'end_date',label:'End date',type:'date',value:r.end_date},
  {key:'reason',label:'Reason for leave',type:'textarea',value:r.reason,minLength:3,maxLength:500},
  ...(r.employee_id!==person.id?[{key:'change_reason',label:'HR reason for editing',type:'textarea' as const,minLength:5,maxLength:300}]:[])
 ],'The request remains pending and needs approval.','PATCH');
 const makeTicket=()=>open('Create HR support ticket','/helpdesk/tickets',[
  {key:'subject',label:'Subject'}, {key:'category',label:'Category',type:'select',options:['General','IT Support','Payroll','Facilities','Leave','Other'],value:'General'},
  {key:'priority',label:'Priority',type:'select',options:['Low','Normal','High'],value:'Normal'},{key:'description',label:'Describe your request',type:'textarea'}
 ]);
 const makeGoal=()=>open('Add performance goal','/performance/goals',[
  {key:'employee_id',label:'Employee ID',type:'select',options:[{value:String(person.id),label:person.name},...rowsFor('employees').filter(e=>Number(e.id)!==Number(person.id)&&goalOwnerInScope(person.role,Number(person.id),{id:e.id,manager_id:e.manager_id,account_active:e.account_active})).map(e=>({value:String(e.id),label:`${e.name} (${e.code})`}))],value:String(person.id)},
  {key:'title',label:'Goal title'},{key:'due_date',label:'Target date',type:'date',value:nextMonth()},
  {key:'description',label:'Success criteria',type:'textarea'}
 ],'Goal owners and reporting managers can track progress.');
 if(checking)return <div className="loading-screen"><span className="spinner"/> Loading your workspace…</div>;
 if(!user&&sessionCheckError)return <main className="loading-screen">
  <section className="sass-route-panel" role="alert">
   <CircleHelp size={26} aria-hidden="true"/><div><h1>Could not reconnect to your workspace</h1><p>{sessionCheckError}</p>
   <div className="button-pair"><Button onClick={()=>setSessionCheckAttempt(n=>n+1)}>Retry connection</Button>
   <Button variant="outline" onClick={()=>{void signOut().finally(()=>setSessionCheckError(''))}}>Sign out</Button></div></div>
  </section>
 </main>;
 if(!user)return <Login notice={sessionNotice} onLogin={u=>{setSessionNotice('');setConnectionIssue(false);setUser(u)}}/>;
 return <div className="shell enterprise-layout">
 <aside className={`sidebar ${mobileMenu?'visible':''}`}>
  <div className="brand"><div className="brand-icon"><Sparkles size={22}/></div><div className="brand-words">SASS <b>HRM</b><small>SASS INNOVATIONS ENTERPRISE</small></div></div>
  <div className="workspace-selector"><button type="button" className="workspace workspace-button" aria-expanded={workspaceOpen} aria-controls="sass-workspace-menu" onClick={()=>setWorkspaceOpen(open=>!open)}><div className="workspace-mark">S</div><div><strong>{organizationName}</strong><small>Organization workspace</small></div><ChevronDown size={14} className={`workspace-chevron ${workspaceOpen?'open':''}`}/></button>
  {workspaceOpen&&<nav id="sass-workspace-menu" className="workspace-menu" aria-label="Organization workspace menu"><div className="workspace-menu-label">Workspace</div><button type="button" onClick={()=>setActive('organization')}><Building2 size={16}/> View organization</button>{isHR&&<><button type="button" onClick={()=>setActive('orgsettings')}><Settings2 size={16}/> Set up the SASS organization</button><button type="button" onClick={()=>setActive('accounts')}><UserCog size={16}/> Account administration</button><button type="button" onClick={()=>setActive('companysetup')}><UploadCloud size={16}/> HRIS import & readiness</button></>}</nav>}</div>
  <div className="sidebar-scroll"><div className="sidebar-directory-label">HR WORKSPACE</div><div className="sidebar-nav-search"><Search size={16}/><input aria-label="Find HR modules" placeholder="Find a module..." value={navFilter} onChange={e=>setNavFilter(e.target.value)}/>{navFilter&&<button aria-label="Clear module search" onClick={()=>setNavFilter('')}><X size={13}/></button>}</div>{menuGroups.map(group=>{
   const words=navFilter.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
   const matches=group.keys.map(key=>readable.find(m=>m.key===key)).filter((m):m is MenuItem=>!!m&&words.every(word=>sidebarSearchText(m.key,m.label).toLocaleLowerCase().includes(word)));
   return matches.length?<div className="nav-group" key={group.title}><button type="button" className="menu-label nav-group-toggle" aria-expanded={!!navFilter||!collapsedGroups[group.title]} onClick={()=>setCollapsedGroups(old=>({...old,[group.title]:!old[group.title]}))}><span>{group.title}</span><ChevronDown size={13} className={collapsedGroups[group.title]&&!navFilter?'rotated':''}/></button>{(!collapsedGroups[group.title]||!!navFilter)&&<nav className="nav-list" aria-label={group.title}>{matches.map(m=><a href={pageUrl(m.key)} title={m.label} aria-current={page===m.key||(page==='helpdesk'&&m.key==='requestdesk')||(m.key==='recruitment'&&['candidatesearch','interviews'].includes(page))?'page':undefined} className={page===m.key||(page==='helpdesk'&&m.key==='requestdesk')||(m.key==='recruitment'&&['candidatesearch','interviews'].includes(page))?'active':''} key={m.key} onClick={e=>{if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();setActive(m.key)}}><m.icon size={18}/><span>{m.label}</span>{m.key==='leave'&&pendingLeaves.length>0&&management&&<small className="nav-count">{pendingLeaves.length}</small>}</a>)}</nav>}</div>:null;
  })}
  <div className="menu-label second">PREFERENCES</div><nav className="nav-list"><a href={pageUrl('settings')} className={page==='settings'?'active':''} onClick={e=>{if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();setActive('settings')}}><Settings2 size={18}/><span>Settings</span></a></nav></div>
  <div className="side-bottom"><div className="side-profile"><AccountAvatar name={person.name} color={person.avatar_color}/><div><strong>{person.name}</strong><small>{person.role==='admin'?'HR Administrator':titleCase(person.role)}</small></div><button aria-label="Sign out" title="Sign out" onClick={signOut}><LogOut size={17}/></button></div></div>
 </aside>
 {mobileMenu&&<button aria-label="Close navigation" className="mobile-backdrop" onClick={()=>setMobileMenu(false)}/>}
 <div className="main-area"><header className="topbar"><div className="breadcrumb"><button className="mobile-toggle" aria-label="Open menu" onClick={()=>setMobileMenu(true)}><Menu size={21}/></button><a href={pageUrl('dashboard')} className="sass-breadcrumb-link" onClick={e=>{if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();setActive('dashboard')}}>Workspace</a><ChevronRight size={15}/><strong>{title}</strong></div><div className="top-actions"><button type="button" className="sass-search-top-link" title="Find HR records" onClick={()=>setActive('globalsearch')}><Search size={16}/><span>Find records</span></button><button type="button" className="sass-refresh-workspace" aria-label="Refresh data" aria-busy={loadingData} title="Refresh data for this page and the workspace" onClick={()=>void refreshCurrentPage()} disabled={loadingData}><Activity size={16}/><span>Refresh data</span></button><span className="top-date"><CalendarDays size={16}/>{new Date().toLocaleDateString('en-IN',{month:'short',day:'numeric',year:'numeric'})}</span><div className="notifications-wrap"><button className="icon-button notification-button" aria-label="Notifications" aria-expanded={notificationsOpen} aria-controls="sass-notification-popover" onClick={()=>{if(!notificationsOpen)void refreshInboxBell();setNotificationsOpen(!notificationsOpen)}}><Bell size={19}/>{unread>0&&<span className="notification-indicator"/>}</button>{notificationsOpen&&<div id="sass-notification-popover" className="notification-popover" aria-label="Recent notifications"><h3>Notifications</h3><button type="button" onClick={()=>setActive('inbox')}><span><strong>Open notification inbox →</strong><small>Manage all, unread and archived alerts</small></span></button>{bellState==='failed'&&<><p role="alert">Could not refresh notifications.</p><button type="button" onClick={()=>void refreshInboxBell()}>Retry notifications</button></>}{rowsFor('notifications').length?rowsFor('notifications').map(n=><div key={n.id}><button disabled={busy||bellState==='failed'} onClick={()=>action(`/notifications/${n.id}/read`,'PATCH',undefined,'Notification marked read')}><span className={`notification-dot ${n.is_read?'read':''}`}/><span><strong>{n.title}</strong><small>{n.body}</small></span></button>{leaveNoticeActions(n,bellState==='failed')}</div>):bellState==='ready'?<p>You're all caught up.</p>:bellState==='loading'?<p role="status">Loading notifications…</p>:null}</div>}</div><div className="top-divider"/><button type="button" className="profile-top-button" title="Open my profile" aria-label="Open my profile" onClick={()=>setActive('profile')}><AccountAvatar name={person.name} color={person.avatar_color}/></button></div></header>
 <main className="content" ref={contentRef} id="hrm-main-content"><div className="page-content" key={page} data-hrm-page={page}>
 {connectionIssue&&<div className="data-error-banner sass-connectivity-warning" role="alert"><CircleHelp size={18}/><span>Cannot reach the API reliably. Saved records may be out of date. Verify Docker and MySQL are running; use the single Refresh data button when the connection returns. Do not re-submit a form until its previous result is confirmed.</span></div>}
 {lastSync&&<div className="sass-sync-note" role="status">Workspace last checked at {lastSync}{loadFailures.length>0?' · Some sources need attention':''}</div>}
 {loadFailures.length>0&&<div className="data-error-banner" role="alert"><CircleHelp size={18}/><span>{loadFailures.length} workspace data source(s) could not load. Affected views may be incomplete or out of date.</span><Button variant="outline" disabled={loadingData||busy} onClick={()=>void refresh(loadFailures)}>{loadingData?'Retrying…':'Retry failed sources'}</Button></div>}
 {toast&&<div className={`toast ${toast.type}`} role="status">{toast.type==='success'?<CheckCircle2 size={17}/>:<CircleHelp size={17}/>}<span>{toast.text}</span><button onClick={()=>setToast(null)} aria-label="Dismiss"><X size={15}/></button></div>}
 {page==='__unavailable__'&&routeError&&<section className="sass-route-panel" role="alert"><ShieldCheck size={30}/><div><span className="eyebrow">{routeError.kind==='forbidden'?'ACCESS RESTRICTED':'PAGE NOT FOUND'}</span><h1>{routeError.kind==='forbidden'?'You cannot open this page':'This feature URL does not exist'}</h1><p>{routeError.kind==='forbidden'?`${routeError.label} is not available to your account. Ask your HR administrator if access is required.`:'Check the address or choose an existing module from the sidebar.'}</p><code>{routeError.path}</code><div className="button-pair"><Button onClick={()=>setActive('dashboard')}>Open Overview</Button><Button variant="outline" onClick={()=>setActive('settings')}>My settings</Button></div></div></section>}
 {page!=='__unavailable__'&&page!=='dashboard'&&page!=='assistant'&&page!=='settings'&&!['profile','profilemgmt','candidatesearch','workcenter','inbox','workflowsettings','selfservice','globalsearch','dataquality','coverage','tasktemplates','career','voice','discipline','requestdesk','calendar','developer','companysetup','orgsettings','readiness','products','projects','documents'].includes(page)&&<div className="global-search"><Search size={17}/><input placeholder={`Search ${title.toLowerCase()}...`} value={search} onChange={e=>setSearch(e.target.value)}/>{loadingData&&<span className="tiny-spinner"/>}</div>}
 <ModuleSettingsLinks page={page} navigate={setActive} canOpen={canOpenPage}/>
 {page==='dashboard'&&<>
 <GlassyDashboard name={person.name||''} organization={organizationName} role={person.role} loading={loadingData}
  data={data} failures={loadFailures} report={report} today={today()} navigate={setActive} api={req}
  applyLeave={makeLeave} createTicket={makeTicket} exportDepartments={exportCSV} formatDate={fmt}/>
 {isHR&&<SetupProgress navigate={setActive}/>}
 </>}
 {page==='employees'&&<><Header eyebrow="CORE HR / PERSONNEL INFORMATION" title="Employee directory" desc="A unified view of your workforce, reporting lines and work arrangements." right={isHR&&<div className="button-pair"><Button variant="outline" onClick={()=>setActive('companysetup')}><UploadCloud size={16}/> Import staff CSV</Button><Button onClick={makeEmployee}><Plus size={16}/> Add employee</Button></div>}/><div className="metric-line"><div><span>People</span><b>{totalPeople}</b></div><div><span>Departments</span><b>{new Set(rowsFor('employees').map(r=>r.department)).size}</b></div><div><span>Locations</span><b>{new Set(rowsFor('employees').map(r=>r.location)).size}</b></div><div><span>Remote employees</span><b>{rowsFor('employees').filter(r=>r.work_mode==='Remote').length}</b></div></div><Section title="All employees" subtitle="Work contact data only · Payroll information is separate"><EmployeeDirectoryFilters rows={rowsFor('employees')} value={employeeFilters} onChange={setEmployeeFilters}/><EmployeeDirectoryTable rows={scoped(rowsFor('employees')).filter(row=>matchesEmployee(row,employeeFilters))} allCount={totalPeople} onClearSearch={()=>{setSearch('');setEmployeeFilters(noEmployeeFilters)}} onEdit={isHR?editEmployee:undefined} onManageAccess={isHR?(employee)=>{setActive('accounts');setAccountFilters({...noAccountFilters,focus:Number(employee.id)})}:undefined}/></Section>{isHR&&<Section title="Account access" subtitle="Manage invitations, passwords, roles and sign-in status in Account provisioning." actions={<Button variant="outline" onClick={()=>setActive('accounts')}><UserCog size={16}/> Open Account provisioning</Button>}>{null}</Section>}</>}
 {page==='corrections'&&<AttendanceCorrections role={person.role} employeeId={person.id} onChanged={refresh}/>}
 {page==='vault'&&<DocumentVault role={person.role} employeeId={person.id} employees={rowsFor('employees')}/>}
 {page==='selfservice'&&<SelfServiceHub navigate={setActive}/>}
 {page==='reminders'&&<WorkflowReminders isHR={isHR} navigate={setActive}/>}
 {page==='coverage'&&<LeaveCoveragePlanner isHR={isHR} zone={leaveZone??'UTC'}/>}
 {page==='tasktemplates'&&management&&<HRTaskTemplates isHR={isHR} userId={Number(person.id)} employees={rowsFor('employees').map(e=>({id:Number(e.id),name:String(e.name),department:String(e.department||''),manager_id:e.manager_id?Number(e.manager_id):undefined,account_active:e.account_active}))}/>} 
 {(['workcenter','inbox','workflowsettings'] as const).includes(page as any)&&<WorkspaceControl key={'workspacecontrol-'+page} mode={page as 'workcenter'|'inbox'|'workflowsettings'} isHR={isHR} navigate={setActive} onInboxChanged={refreshInboxBell} leaveActions={leaveNoticeActions}/>}
 {(['growthplans','feedbackrequests'] as const).includes(page as any)&&<PerformanceGrowth page={page as 'growthplans'|'feedbackrequests'} userId={Number(person.id)} role={String(person.role)} employees={rowsFor('employees').map(e=>({id:Number(e.id),name:String(e.name),manager_id:e.manager_id?Number(e.manager_id):undefined,account_active:e.account_active}))} navigate={setActive}/>}
 {(['evidence','goaljournal'] as const).includes(page as any)&&<PerformanceJournal page={page as 'evidence'|'goaljournal'} userId={Number(person.id)} role={String(person.role)} navigate={setActive}/>}
 {(['followups','reviewprogress'] as const).includes(page as any)&&<PerformanceFollowups page={page as 'followups'|'reviewprogress'} userId={Number(person.id)} role={String(person.role)} employees={rowsFor('employees').map(e=>({id:Number(e.id),name:String(e.name),manager_id:e.manager_id?Number(e.manager_id):undefined,account_active:e.account_active}))} navigate={setActive}/>}
 {(['performancecycles','appraisals'] as const).includes(page as any)&&<PerformanceSuite page={page as 'performancecycles'|'appraisals'} userId={Number(person.id)} role={String(person.role)} employees={rowsFor('employees').map(e=>({id:Number(e.id),name:String(e.name),manager_id:e.manager_id?Number(e.manager_id):undefined,account_active:e.account_active}))} navigate={setActive}/>}
 {page==='profile'&&<MyProfile navigate={setActive} onSaved={async()=>{setUser(await req<Rec>('/auth/me'))}}/>}
 {page==='profilemgmt'&&isHR&&<ProfileManagement navigate={setActive}/>}
 {page==='compensationsettings'&&isHR&&<><CompensationSettings isHR={isHR}/><PayrollComponentManagement api={req}/></>}
 {page==='orgsettings'&&isHR&&<OrganizationSettings navigate={setActive} onOrganizationSaved={()=>void reloadOrganization()}/>}
 {page==='companysetup'&&isHR&&<AdminSetupCenter navigate={setActive} onChanged={refresh}/>}
 {page==='developer'&&user?.developer_access&&<DeveloperConsole/>}
 {page==='readiness'&&isHR&&<><ReadinessCenter navigate={setActive}/><DatabaseRemediation api={req} employeeId={Number(person.id)}/><IntegrationOperations api={req} employeeId={Number(person.id)}/></>}
 {page==='attendance' &&<><Header eyebrow="TIME / WORKFORCE" title="Time & attendance" desc="Your real-time attendance, check-in and check-out history." right={<div className="button-pair"><Button variant="outline" onClick={()=>downloadProtectedCSV('/attendance/export-me.csv','sass-my-attendance.csv')}><Download size={16}/> Download my attendance CSV</Button><Button variant="outline" disabled={busy} onClick={()=>action('/attendance/check-out','POST',undefined,'Checked out successfully')}><ArrowDownRight size={16}/> Check out</Button><Button disabled={busy} onClick={()=>action('/attendance/check-in','POST',undefined,'Checked in successfully')}><ArrowDownLeft size={16}/> Check in</Button></div>}/><Section title="Attendance records" subtitle="Today's check-ins and recent time logs">{boxTable('attendance',[col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('day','Date',r=>fmt(r.day)),col('check_in','Check-in'),col('check_out','Check-out'),col('status','Status',r=><Badge value={r.status}/>),])}</Section><AttendanceModalities isHR={isHR} employees={rowsFor('employees')} onChanged={()=>void refreshCurrentPage()}/></>}
 {page==='shifts'&&<><Header eyebrow="WORKFORCE SCHEDULING" title="Shifts & schedules" desc="View your assigned shifts, their timing and the upcoming work roster." right={<div className="button-pair">{isHR&&<Button variant="outline" onClick={()=>open('Create shift template','/shifts',[{key:'name',label:'Shift name'},{key:'start_time',label:'Start time (HH:MM)',value:'09:30'},{key:'end_time',label:'End time (HH:MM)',value:'18:30'},{key:'location',label:'Work location',value:'Office'}])}><Plus size={15}/> Shift template</Button>}{management&&<Button onClick={()=>open('Assign work shift','/schedule',[employeeField,{key:'shift_id',label:'Shift',type:'select',options:rowsFor('shifts').map(r=>({value:String(r.id),label:`${r.name} (${r.start_time}–${r.end_time})`}))},{key:'work_day',label:'Work date',type:'date',value:nextMonth()}])}><Plus size={16}/> Assign shift</Button>}</div>}/><Section title="Shift templates" subtitle="Standardized work-time configurations">{boxTable('shifts',[col('name','Shift',r=><strong>{r.name}</strong>),col('start_time','Start'),col('end_time','End'),col('location')],isHR?r=><div className="button-pair"><Button variant="subtle" onClick={()=>open(`Edit shift template: ${r.name}`,`/shifts/${r.id}`,[{key:'name',label:'Shift name',value:r.name},{key:'start_time',label:'Start time (HH:MM)',value:r.start_time,pattern:'([01][0-9]|2[0-3]):[0-5][0-9]'},{key:'end_time',label:'End time (HH:MM)',value:r.end_time,pattern:'([01][0-9]|2[0-3]):[0-5][0-9]'},{key:'location',label:'Work location',value:r.location}], 'Templates already assigned to rosters cannot be changed; create a new one instead.','PUT')}>Edit</Button><Button variant="outline" onClick={()=>open(`Delete shift: ${r.name}`,`/shifts/${r.id}`,[{key:'reason',label:'Reason for deletion (5+ characters)',type:'textarea',minLength:5,maxLength:500},{key:'confirm',label:'Type DELETE',pattern:'DELETE'}],'Permanent deletion is allowed only for unassigned shift templates.','DELETE')}><Trash2 size={15}/> Delete</Button></div>:undefined)}</Section><Section title="Scheduled work" subtitle="Upcoming shift allocations, scoped to your team or profile">{boxTable('schedule',[col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('work_day','Work date',r=>fmt(r.work_day)),col('shift_name','Shift'),col('start_time','Start'),col('end_time','End'),col('location')],management?r=><div className="button-pair"><Button variant="subtle" onClick={()=>open(`Edit scheduled shift: ${r.employee_name}`,`/schedule/${r.id}`,[{key:'employee_id',label:'Employee',type:'select',options:employeeOptions,value:r.employee_id},{key:'shift_id',label:'Shift',type:'select',options:rowsFor('shifts').map(s=>({value:String(s.id),label:`${s.name} (${s.start_time}–${s.end_time})`})),value:r.shift_id},{key:'work_day',label:'Work date',type:'date',value:String(r.work_day).slice(0,10)}],'Only authorized future or current schedules can be updated.','PUT')}>Edit</Button><Button variant="outline" onClick={()=>open(`Delete scheduled shift: ${r.employee_name}`,`/schedule/${r.id}`,[{key:'reason',label:'Reason for deletion (5+ characters)',type:'textarea',minLength:5,maxLength:500},{key:'confirm',label:'Type DELETE',pattern:'DELETE'}],'Past schedules are preserved and cannot be removed.','DELETE')}><Trash2 size={15}/> Delete</Button></div>:undefined)}</Section></>}
 {page==='leave'&&<>
  <Header eyebrow="TIME OFF / APPROVAL WORKFLOWS" title="Leave management" desc="Request time off, manage leave categories and track approvals."
   right={<Button onClick={makeLeave} disabled={!activeLeaveCategories.length||!leaveZone||loadFailures.includes('entitlements')}><Plus size={16}/> Request leave</Button>}/>
  <p className="helper-note">{leaveZone?`Leave dates use ${leaveZone}. Leave is counted in calendar days.`:'Organization time zone not available yet. Use Refresh data if it does not load.'}</p>
  {loadFailures.includes('entitlements')?<p role="alert">Leave categories could not be refreshed. Use Refresh data before submitting.</p>:!loadingData&&!activeLeaveCategories.length&&<p className="helper-note">No active leave categories. {isHR?'Add or restore a category in Leave settings below.':'Ask HR to configure a leave category.'}</p>}
  {leaveZone&&!loadFailures.includes('entitlements')&&<LeaveBalances key={person.id} refreshKey={JSON.stringify(rowsFor('leave').filter(r=>r.employee_id===person.id&&r.status==='Approved').map(r=>[r.id,r.days,r.leave_type,r.start_date]))} zone={leaveZone} active={activeLeaveCategories.map(r=>String(r.leave_type))} requestYears={rowsFor('leave').filter(r=>r.employee_id===person.id).map(r=>Number(String(r.start_date).slice(0,4)))} api={req}/>}
  {management&&leaveZone&&<LeaveReporting requests={rowsFor('leave')} api={req} zone={leaveZone} categories={rowsFor('entitlements').map(r=>String(r.leave_type))} download={downloadProtectedCSV} refreshKey={JSON.stringify([rowsFor('leave').map(r=>[r.id,r.status,r.days,r.leave_type,r.start_date,r.end_date]),rowsFor('entitlements').map(r=>[r.leave_type,r.days,r.active])])}/>}
  {activeLeaveCategories.length>0&&<details className="leave-rule-summary"><summary>View available leave categories and rules</summary><ul>
   {activeLeaveCategories.map(r=><li key={r.leave_type}><strong>{r.leave_type}</strong> · {r.days} days per year · up to {r.max_days??30} days per request{r.notice_days?` · ${r.notice_days} days’ notice`:''}{r.description&&<div>{r.description}</div>}</li>)}
  </ul></details>}
  <Section title="Leave requests" subtitle={`${pendingLeaves.length} pending in your authorized view. Approved and rejected requests stay in history.`}>
   <div className="leave-category-suggestions-controls leave-request-filters">
    <label className="field">Status<select value={leaveStatus} onChange={e=>setLeaveStatus(e.target.value)}>{['All statuses','Pending','Approved','Rejected','Cancelled'].map(status=><option key={status}>{status}</option>)}</select></label>
    <label className="field">Category<select value={leaveFilterCategory} onChange={e=>setLeaveFilterCategory(e.target.value)}><option value="">All categories</option>{[...new Set(rowsFor('leave').map(r=>String(r.leave_type)))].sort().map(name=><option key={name}>{name}</option>)}</select></label>
    <label className="field">Overlaps dates from<input type="date" max={leaveBefore||undefined} value={leaveAfter} onChange={e=>setLeaveAfter(e.target.value)}/></label>
    <label className="field">Overlaps dates to<input type="date" min={leaveAfter||undefined} value={leaveBefore} onChange={e=>setLeaveBefore(e.target.value)}/></label>
    <Button variant="outline" onClick={()=>{setLeaveStatus('All statuses');setLeaveFilterCategory('');setLeaveAfter('');setLeaveBefore('')}}>Reset filters</Button>
   </div>
   {leaveAfter&&leaveBefore&&leaveAfter>leaveBefore?<p role="alert">The end of the filter window cannot be before its start.</p>:<Table rows={scoped(filteredLeaveRows)} allCount={rowsFor('leave').length} emptyLabel={rowsFor('leave').length?'No matching leave requests':'No leave requests yet'} cols={[col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('leave_type','Category'),col('start_date','From',r=>fmt(r.start_date)),col('end_date','To',r=>fmt(r.end_date)),col('days','Days'),col('status','Status',r=><Badge value={r.status}/>),col('decided_by_name','Reviewer',r=>r.status==='Pending'?
     'Awaiting '+(r.reporting_manager_name||'HR review'):r.decided_by_name?
     r.status+' by '+r.decided_by_name:'—')]}
    actions={r=>{
     const own=r.employee_id===person.id;
     const canManage=own||isHR;
     const canDecide=management&&!own&&(isHR||rowsFor('employees').some(e=>e.id===r.employee_id&&e.manager_id===person.id));
     return <div className="button-pair leave-request-actions">
      {canManage&&r.status==='Pending'&&<Button variant="outline" onClick={()=>editLeaveRequest(r)}>Edit request</Button>}
      {own&&r.status==='Pending'&&<Button variant="outline" onClick={()=>{if(window.confirm('Cancel this request and keep it in the leave history?'))void action(`/leave/${r.id}/cancel`,'POST',undefined,'Leave request cancelled')}}>Cancel request</Button>}
      {canManage&&['Pending','Cancelled'].includes(r.status)&&<Button variant="danger" onClick={()=>open('Permanently delete leave request',`/leave/${r.id}`,[{key:'reason',label:'Reason for deletion',type:'textarea',minLength:5,maxLength:300}], 'Saving permanently deletes this request. Approved and rejected requests and linked records cannot be deleted. An audit entry is retained.', 'DELETE',{confirm:'DELETE'})}>Delete request</Button>}
      {r.status==='Pending'&&canDecide&&<><Button variant="subtle" onClick={()=>action(`/leave/${r.id}/decision`,'POST',{decision:'Approved'},'Leave approved')}><Check size={15}/> Approve</Button><Button variant="danger" onClick={()=>action(`/leave/${r.id}/decision`,'POST',{decision:'Rejected'},'Leave rejected')}>Reject</Button></>}
     </div>
    }}/>}
  </Section>
  {isHR&&<Section title="Leave settings" subtitle="Manage category allowances, maximum days per request and minimum notice." actions={<div className="button-pair"><Button variant="outline" onClick={()=>setActive('orgsettings')}>Organization time zone</Button><Button variant="subtle" onClick={()=>addLeaveCategory()}><Plus size={15}/> Add custom leave category</Button></div>}>
   <LeaveCategorySuggestions configured={rowsFor('entitlements').map(e=>e.leave_type)} onAdd={addLeaveCategory}/>
   {boxTable('entitlements',[col('leave_type','Category'),col('active','Availability',r=><Badge value={r.active!==0&&r.active!==false?'Active':'Archived'}/>),col('days','Annual allowance',r=>`${r.days} days`),col('max_days','Max per request',r=>`${r.max_days??30} days`),col('notice_days','Minimum notice',r=>`${r.notice_days??0} days`),col('description','Description')],r=>{
     const path=`/leave/entitlements/${encodeURIComponent(r.leave_type)}`;
     return <div className="button-pair leave-request-actions">
      <Button variant="outline" onClick={()=>editLeaveCategory(r)}>Edit settings</Button>
      <Button variant="subtle" onClick={()=>{if(window.confirm(r.active?'Archive this category for new requests? Existing requests and balances are kept.':'Restore this category for new requests?'))void action(path+'/state','PATCH',{active:!r.active},r.active?'Leave category archived':'Leave category restored')}}>{r.active?'Archive':'Restore'}</Button>
      {!r.active&&!r.has_requests&&<Button variant="danger" onClick={()=>open('Permanently delete '+r.leave_type,path,[{key:'reason',label:'Reason for deletion',type:'textarea',minLength:5,maxLength:300}], 'Saving permanently deletes this archived category. A category with leave history is protected.', 'DELETE',{confirm:'DELETE'})}>Delete category</Button>}
     </div>
   })}
  </Section>}
 </>}
 {page==='candidatesearch'&&management&&<CandidateLibrary isHR={isHR} focusCandidateId={candidateFocus}/>}
 {page==='recruitment' &&management&&<><Header eyebrow="TALENT / APPLICANT TRACKING" title="Recruitment ATS" desc="Manage open positions and progress applicants through your hiring pipeline." right={<div className="button-pair"><Button variant="outline" onClick={()=>setActive('candidatesearch')}><Search size={16}/> Advanced Candidate Search</Button><Button onClick={()=>open('Add candidate','/candidates',[{key:'name',label:'Candidate name'},{key:'job_title',label:'Role applied for'},{key:'source',label:'Candidate source',type:'select',options:['Careers Portal','LinkedIn','Referral','Naukri','Other'],value:'Careers Portal'}])}><Plus size={16}/> Add candidate</Button></div>}/><JobDescriptions isHR={isHR} context="ats" onOpenCandidate={id=>{setCandidateFocus(id);setActive('candidatesearch')}}/><div className="metric-line"><div><span>Total candidates</span><b>{rowsFor('candidates').length}</b></div><div><span>Open positions</span><b>{rowsFor('jobs').filter(x=>x.status==='Open').length}</b></div><div><span>At interview stage</span><b>{rowsFor('candidates').filter(x=>x.stage==='Interview').length}</b></div><div><span>Offers</span><b>{rowsFor('candidates').filter(x=>x.stage==='Offer').length}</b></div></div><Section title="Job openings" subtitle="Vacancies and requisitions" actions={isHR&&<Button variant="outline" onClick={()=>open('Publish vacancy','/recruitment/jobs',[{key:'title',label:'Position title'},{key:'department',label:'Department'},{key:'location',label:'Location'},{key:'employment_type',label:'Employment type',type:'select',options:['Full-time','Part-time','Internship','Contract'],value:'Full-time'},{key:'openings',label:'Openings',type:'number',value:1}])}><Plus size={15}/> Add vacancy</Button>}>{boxTable('jobs',[col('title','Job title',r=><strong>{r.title}</strong>),col('department'),col('location'),col('employment_type','Employment'),col('openings'),col('status','Status',r=><Badge value={r.status}/>)],isHR?r=><select className="inline-select" value={r.status} onChange={e=>askUpdate(`/recruitment/jobs/${r.id}`,'status',e.target.value)}>{['Open','Paused','Closed'].map(x=><option key={x}>{x}</option>)}</select>:undefined)}</Section><Section title="Candidate pipeline" subtitle="Status changes are tracked in the audit trail">{boxTable('candidates',[col('name','Candidate',r=><strong>{r.name}</strong>),col('job_title','Position'),col('source'),col('applied_at','Applied',r=>fmt(r.applied_at)),col('stage','Stage',r=><Badge value={r.stage}/>)],r=><select className="inline-select" value={r.stage} onChange={e=>askUpdate(`/candidates/${r.id}/stage`,'stage',e.target.value,'Candidate stage updated')}>{['Applied','Screening','Assessment','Interview','Offer','Hired','Rejected'].map(x=><option key={x}>{x}</option>)}</select>)}</Section></>}
 {page==='onboarding'&&<><Header eyebrow="EMPLOYEE LIFECYCLE" title="Onboarding hub" desc="Track joining tasks, handbook acknowledgments, and first-week readiness." right={isHR&&<Button onClick={()=>open('Assign onboarding task','/onboarding',[employeeField,{key:'title',label:'Task description'},{key:'due_date',label:'Due date',type:'date',value:nextMonth()}])}><Plus size={16}/> Assign task</Button>}/><div className="metric-line"><div><span>Assigned tasks</span><b>{rowsFor('onboarding').length}</b></div><div><span>Completed</span><b>{rowsFor('onboarding').filter(r=>r.status==='Completed').length}</b></div><div><span>Pending</span><b>{rowsFor('onboarding').filter(r=>r.status==='Pending').length}</b></div></div><Section title="Joining checklist" subtitle="Track actions and complete your own assigned items">{boxTable('onboarding',[col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('title','Task'),col('due_date','Due date',r=>fmt(r.due_date)),col('status','Status',r=><Badge value={r.status}/>)],r=>isHR||r.employee_id===person.id?<Button variant="subtle" onClick={()=>askUpdate(`/onboarding/${r.id}`,'status',r.status==='Completed'?'Pending':'Completed')}>{r.status==='Completed'?'Reopen':'Mark done'}</Button>:null)}</Section></>}
 {page==='payrollengine'&&<PayrollWorkbench isHR={isHR}/>}
 {page==='payroll'&&<><Header eyebrow="PAYROLL / RECORDS" title="Payslip archive" desc="Historic payroll records in your authorized view. New pay-run statements are managed in Payroll workbench." right={<Button variant="outline" onClick={()=>setActive('payrollengine')}><WalletCards size={16}/> Open payroll workbench</Button>}/><div className="privacy-panel"><ShieldCheck size={20}/><div><strong>Confidential pay information</strong><p>Employees only see their own historical records. Only authorized HR administrators can view organization-wide records. New monthly and yearly salary documents are generated from published payroll snapshots. Correct individual drafts in Payroll workbench.</p></div></div><div className="pay-shell"><PayslipArchive isHR={isHR}/></div><Section title="Historical payslips" subtitle="Existing legacy records; no sample data is preloaded">{boxTable('payroll',[col('employee_name','Employee'),col('month','Pay period'),col('gross','Gross pay',r=>currency(Number(r.gross))),col('deductions','Deductions',r=>currency(Number(r.deductions))),col('net','Net pay',r=>currency(Number(r.net)))])}</Section></>}
 {page==='taxcalculator'&&<TaxCalculator isHR={isHR}/>}
 {page==='performance'&&<><Header eyebrow="PEOPLE DEVELOPMENT" title="Performance & goals" desc="Track objectives, continuous progress and manager feedback." right={<div className="button-pair"><Button variant="outline" onClick={()=>setActive('appraisals')}><ClipboardList size={16}/> Appraisal center</Button><Button onClick={makeGoal}><Plus size={16}/> Add goal</Button></div>}/><div className="metric-line"><div><span>Tracked goals</span><b>{rowsFor('goals').length}</b></div><div><span>Goals completed</span><b>{rowsFor('goals').filter(x=>x.progress===100).length}</b></div><div><span>Performance reviews</span><b>{rowsFor('reviews').length}</b></div></div><Section title="Performance goals" subtitle="Update goal progress when milestones are reached">{boxTable('goals',[col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('title','Goal'),col('due_date','Due date',r=>fmt(r.due_date)),col('progress','Progress',r=><div className="progress-cell"><div className="progress-bar"><span style={{width:`${r.progress}%`}}/></div><small>{r.progress}%</small></div>),col('status','Status',r=><Badge value={r.status}/>)],r=><select className="inline-select" value={r.progress} onChange={e=>askUpdate(`/performance/goals/${r.id}`,'progress',Number(e.target.value))}>{[0,25,50,75,100,r.progress].filter((v,i,a)=>a.indexOf(v)===i).sort((a,b)=>a-b).map(v=><option key={v} value={v}>{v}%</option>)}</select>)}</Section><Section title="Performance reviews" subtitle="Manager-authored feedback" actions={management&&<Button variant="outline" onClick={()=>open('New performance review','/performance/reviews',[{...employeeField,options:employeeOptions.filter(o=>Number(o.value)!==person.id)},{key:'cycle',label:'Review cycle'},{key:'rating',label:'Rating (1–5)',type:'number',min:1,max:5,value:4},{key:'feedback',label:'Written feedback',type:'textarea'}])}><Plus size={15}/> Add review</Button>}>{boxTable('reviews',[col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('cycle','Cycle'),col('rating','Rating',r=><span className="rating">★ {r.rating}/5</span>),col('feedback','Feedback'),col('reviewer_name','Reviewer')])}</Section></>}
 {page==='training'&&<><Header eyebrow="TALENT / SKILLS" title="Learning & development" desc="Discover training programs, enroll in courses and track skill development." right={isHR&&<Button onClick={()=>open('Create training course','/training/courses',[{key:'title',label:'Course title'},{key:'category',label:'Category'},{key:'duration_hours',label:'Duration (hours)',type:'number',min:1},{key:'description',label:'Description',type:'textarea'}])}><Plus size={16}/> New course</Button>}/><div className="course-grid">{scoped(rowsFor('courses')).map((r,i)=>{const enrolled=rowsFor('enrollments').find(e=>e.course_id===r.id&&e.employee_id===person.id);return <div className="course-card" key={r.id}><div className={`course-top course-${i%4}`}><span><BookOpen size={19}/></span><span>{r.category}</span></div><h3>{r.title}</h3><p>{r.description}</p><div className="course-bottom"><span><Clock3 size={15}/>{r.duration_hours} hours</span>{enrolled?<Badge value={enrolled.status}/>:<Button variant="outline" onClick={()=>action('/training/enrollments','POST',{course_id:r.id},'Course enrolled')}>Enroll <ArrowRight size={14}/></Button>}</div></div>})}</div><Section title="My and team enrollments" subtitle="Track courses through enrollment and completion">{boxTable('enrollments',[col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('course_title','Course'),col('status','Progress',r=><Badge value={r.status}/>),col('enrolled_at','Enrolled',r=>fmt(r.enrolled_at))],r=>r.employee_id===person.id||isHR?<select className="inline-select" value={r.status} onChange={e=>askUpdate(`/training/enrollments/${r.id}`,'status',e.target.value)}>{['Enrolled','In Progress','Completed'].map(x=><option key={x}>{x}</option>)}</select>:null)}</Section></>}
 {page==='requestdesk'&&<><ServiceCenter api={req} isHR={isHR} onNewTicket={makeTicket}>
 <CultureModule kind="requestdesk" user={person as any}/>
 </ServiceCenter>
 </>}
 {page==='expenses'&&<ExpensesClaims isHR={isHR} userId={Number(person.id||0)} expenses={rowsFor('expenses')} onChanged={refresh}/>}
 {isHR&&(page==='products'||page==='projects')&&<>
  <nav className="button-pair" aria-label={page==='products'?'Product links':'Project links'} style={{marginBottom:12}}>
   <Button variant="outline" onClick={()=>setActive('dashboard')}><LayoutDashboard size={16}/> Overview</Button>
   {page==='products'?<Button variant="outline" onClick={()=>setActive('assets')}><Laptop2 size={16}/> Asset Management</Button>:
   <Button variant="outline" onClick={()=>setActive('timesheets')}><Timer size={16}/> Project Timesheets</Button>}
  </nav>
  <CatalogWorkspace key={'catalogworkspace-'+page} kind={page} api={req} employees={rowsFor('employees').map(e=>({id:Number(e.id),name:String(e.name)}))} onChanged={()=>void refresh()}/>
 </>}
 {page==='assets'&&<><Header eyebrow="EMPLOYEE SERVICES / EQUIPMENT" title="Asset management" desc="Complete equipment register, required descriptions, condition checks, service history and employee custody."/><AssetManagement isHR={isHR} employees={rowsFor('employees')} onChanged={()=>void refreshCurrentPage()} zone={leaveZone??'UTC'}/></>}
 {page==='assets'&&isHR&&<FeatureRecords kind="warranties" api={req}/>}
 {isHR&&page==='interviews'&&<FeatureRecords key="interview-proposals" kind="interview-proposals" api={req}/>}
 {isHR&&page==='expenses'&&<FeatureRecords key="expense-lines" kind="expense-lines" api={req}/>}
 {isHR&&page==='assets'&&<FeatureRecords key="asset-reservations" kind="asset-reservations" api={req} employees={rowsFor('employees').map(e=>({id:Number(e.id),name:String(e.name)}))}/>}
 {isHR&&page==='growthplans'&&<FeatureRecords key="development-evidence" kind="development-evidence" api={req}/>}

 {isHR&&page==='leave'&&<PersonnelReviews key="leave-reconciliations" kind="leave-reconciliations" api={req}/>}
 {isHR&&page==='dataquality'&&<><IndependentAccessReviews key="independent-access-reviews" api={req} employeeId={Number(person.id)}/><AdvisoryRetentionRules key="advisory-retention-rules" api={req}/></>}
 {isHR&&page==='dataquality'&&<><AdvisoryHoldRequests key="advisory-hold-requests" api={req} employeeId={Number(person.id)}/><EmployeeExportReviews key="employee-export-reviews" api={req} employeeId={Number(person.id)}/></>}
 {isHR&&page==='dataquality'&&<DatabaseQualityChecks key="database-quality-checks" api={req}/>}
 {isHR&&page==='dataquality'&&<PersonnelReviews key="consent-evidence" kind="consent-evidence" api={req}/>}
 {isHR&&page==='dataquality'&&<EmployeeCorrectionReviews key="privacy-corrections" api={req} employeeId={Number(person.id)}/>}
 {isHR&&page==='assets'&&<PersonnelReviews key="asset-custody" kind="asset-custody" api={req}/> }
 {isHR&&page==='assets'&&<PersonnelReviews key="asset-return-confirmations" kind="asset-return-confirmations" api={req}/> }
 {isHR&&page==='assets'&&<AssetInventoryControls api={req}/>}
 {isHR&&page==='expenses'&&<PersonnelReviews key="expense-receipts" kind="expense-receipts" api={req}/> }
 {isHR&&page==='offboarding'&&<PersonnelReviews key="exit-clearance" kind="exit-clearance" api={req}/> }
 {isHR&&page==='attendance'&&<><AttendanceDeviceOperations api={req} employeeId={Number(person.id)}/><DeviceMappingEvidence api={req}/></>}
 {isHR&&page==='attendance'&&<PersonnelReviews key="remote-work" kind="remote-work" api={req}/>}
 {isHR&&page==='leave'&&<PersonnelReviews key="leave-documents" kind="leave-documents" api={req}/>}
 {isHR&&page==='leave'&&<PersonnelReviews key="leave-encashment" kind="leave-encashment" api={req}/>}
 {isHR&&page==='leave'&&<PersonnelReviews key="leave-adjustments" kind="leave-adjustments" api={req}/>}
 {isHR&&page==='interviews'&&<PersonnelReviews key="feedback" kind="feedback" api={req}/>}
 {isHR&&page==='interviews'&&<InterviewManagement api={req} employeeId={Number(person.id)}/>} 
 {isHR&&page==='recruitment'&&<><PersonnelReviews key="assessments" kind="assessments" api={req}/><PersonnelReviews key="references" kind="references" api={req}/></>}
 {isHR&&page==='leave'&&<PersonnelReviews key="return-to-work" kind="return-to-work" api={req}/>}
 {isHR&&page==='attendance'&&<PersonnelReviews key="overtime" kind="overtime" api={req}/>}
 {isHR&&page==='coverage'&&<CoverageHandover key="coverage-tasks" api={req}/>}
 {isHR&&page==='requestdesk'&&<CoverageServiceControls key="ticket-escalation" kind="tickets" api={req}/>}
 {isHR&&page==='leave'&&<CoverageServiceControls key="blackout-planning" kind="blackouts" api={req}/>}
 {isHR&&page==='attendance'&&<PersonnelReviews key="break-reviews" kind="break-reviews" api={req}/>}
 {page==='shifts'&&<ShiftRequestOperations api={req} employeeId={Number(person.id)} isHR={isHR} shifts={rowsFor('shifts').map(s=>({id:Number(s.id),name:String(s.name)}))} onRosterChanged={()=>void refresh(['schedule'])}/>}
 {isHR&&page==='attendance'&&<PersonnelReviews key="attendance-exceptions" kind="attendance-exceptions" api={req}/>}
 {isHR&&page==='attendance'&&<PersonnelReviews key="location-exceptions" kind="location-exceptions" api={req}/>}
 {isHR&&page==='recruitment'&&<OfferManagement api={req} employeeId={Number(person.id)}/>}
 {isHR&&page==='recruitment'&&<WorkforceHiringManagement key="requisitions" api={req} employeeId={Number(person.id)} mode="requisitions"/>}
 {isHR&&page==='recruitment'&&<><RecruitmentQualityControls api={req}/><ScreeningTemplateManagement api={req} employeeId={Number(person.id)}/></>}
 {isHR&&page==='recruitment'&&<FeatureRecords key="job-skills" kind="job-skills" api={req}/>}
 {isHR&&page==='leave'&&<FeatureRecords key="leave-handovers" kind="leave-handovers" api={req} employees={rowsFor('employees').map(e=>({id:Number(e.id),name:String(e.name)}))}/>}
 {isHR&&page==='shifts'&&<FeatureRecords key="shift-coverage" kind="shift-coverage" api={req} departments={rowsFor('departments').map(d=>({id:Number(d.id),name:String(d.name)}))}/>}
 {isHR&&page==='recruitment'&&<FeatureRecords key="job-channels" kind="job-channels" api={req}/>}


 {page==='documents'&&<>
 <Header eyebrow="HRIS / FILE REGISTER" title="Employee documents" desc="Register, find and review employee documents and attachments." right={<div className="button-pair document-register-actions">
  <Button variant="outline" onClick={()=>setActive('vault')}><FolderLock size={16}/> Open Secure Document Vault</Button>
  {isHR&&<Button disabled={busy||loadFailures.includes('employees')||!employeeOptions.length} onClick={registerDocument}><Plus size={16}/> Register document</Button>}
 </div>}/>
 <p className="document-register-intro"><ShieldCheck size={16} aria-hidden="true"/> Only HR administrators can register, edit, or delete entries. Attachments can only be downloaded by the employee or an HR administrator.</p>
 <ServiceViewScope key={person.id} module="documents" api={req}>{prefs=>{
 const source=rowsFor('documents');
 const filters={...noDocumentFilters,status:prefs.view.filter,type:prefs.view.category,...documentOverrides};
 const visible=sortServiceRows(source.filter(row=>matchesDocument(row,filters)),prefs.view.order,{name:r=>r.title,date:r=>r.created_at});
 const failed=loadFailures.includes('documents');
 const state=documentRegisterState({hasLoaded:Array.isArray(data.documents),failed,total:source.length,visible:visible.length});
 return <Section className="document-register" title="Document register" subtitle="Records visible only to their owner and HR administrators">
 <DocumentRegisterFilters rows={source} filters={filters} showCount={state==='ready'||state==='no-matches'}
  settings={<ServiceViewSettings title="Employee documents" state={prefs} isHR={isHR} onApply={()=>setDocumentFilters(documentOverrides.query?{query:documentOverrides.query}:{})}/>}
  onChange={next=>{
   if(next===noDocumentFilters){setDocumentFilters(next);return}
   setDocumentFilters(old=>({...old,query:next.query,...(next.type===filters.type?{}:{type:next.type}),
    ...(next.status===filters.status?{}:{status:next.status})}))
 }}>
 {state!=='ready'?<DocumentRegisterEmpty state={state} onRetry={()=>void refresh(['documents'])}/>:
  <Table key={prefs.view.order} rows={visible} showRecordCount={false} cols={[
   col('title','Document',r=><div className="asset-name"><FileText size={19}/><strong>{r.title}</strong></div>),
   col('document_type','Type'),col('employee_name','Employee'),col('created_at','Created',r=>fmt(r.created_at)),col('status','Status',r=> <Badge value={r.status}/>),
   col('attachment_name','Attachment',r=>r.attachment_name?<div className="document-attachment-cell">
    <span title={r.attachment_name}>{r.attachment_name}</span>
    <button type="button" className="btn outline" aria-label={`Download ${r.attachment_name}`} onClick={()=>void downloadDocument(r)}><Download size={14}/> Download</button>
   </div>:<span>No file</span>)
  ]} actions={isHR?r=><div className="button-pair"><Button variant="outline" disabled={busy||failed} onClick={()=>editDocument(r)}>Edit</Button><Button variant="danger" disabled={busy||failed} onClick={()=>deleteDocument(r)}>Delete</Button></div>:undefined}/>}
 </DocumentRegisterFilters>
 </Section>}}</ServiceViewScope>
 </>}

 {page==='offboarding'&&<><Header eyebrow="EMPLOYEE LIFECYCLE" title="Offboarding" desc="Request an exit and follow the HR review and clearance process." right={<Button onClick={()=>open('Request offboarding','/offboarding',[{key:'last_working_day',label:'Proposed final working day',type:'date',value:nextMonth()},{key:'reason',label:'Reason for request',type:'textarea'}],'This request does not automatically terminate employment.')}><Plus size={16}/> New request</Button>}/><Section title="Exit requests" subtitle="HR-led approval workflow with tracked outcomes">{boxTable('offboarding',[col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('last_working_day','Last working day',r=>fmt(r.last_working_day)),col('reason'),col('status','Status',r=><Badge value={r.status}/>),col('created_at','Requested',r=>fmt(r.created_at))],isHR?r=><select className="inline-select" value={r.status} onChange={e=>askUpdate(`/offboarding/${r.id}`,'status',e.target.value)}>{['Requested','Under Review','Approved','Closed'].map(x=><option key={x}>{x}</option>)}</select>:undefined)}</Section></>}
 {page==='organization'&&<><Header eyebrow="COMPANY / ADMINISTRATION" title="Our organization" desc="Manage departments, approved holidays, company announcements and organization settings."/><OrganizationWorkspace isAdmin={isHR} departments={rowsFor('departments')} holidays={rowsFor('holidays')} announcements={rowsFor('announcements')} employees={rowsFor('employees')} onChanged={refresh} navigate={setActive} search={search}/></>}
 {isHR&&page==='organization'&&<WorkforceHiringManagement key="headcount" api={req} employeeId={Number(person.id)} mode="headcount"/>}
 {page==='policies'&&<><Header eyebrow="KNOWLEDGE / EMPLOYEE SELF SERVICE" title="HR policies & handbook" desc="Understand your organization's guidelines with searchable policy information." right={<div className="button-pair"><Button variant="outline" onClick={()=>setActive('assistant')}><Sparkles size={16}/> Ask SASS AI</Button>{isHR&&<Button onClick={()=>open('Publish HR policy','/policies',[{key:'title',label:'Policy title'},{key:'category',label:'Policy category'},{key:'content',label:'Approved policy text',type:'textarea'}])}><Plus size={16}/> New policy</Button>}</div>}/>{rowsFor('policies').length===0&&<div className="privacy-panel"><BookOpen size={22}/><div><strong>No approved HR policies published yet</strong><p>Employees cannot acknowledge a policy until HR publishes its approved content. Draft your organization policies, confirm legal requirements, and then publish them using New policy.</p>{isHR&&<Button variant="outline" onClick={()=>setActive('companysetup')}>Open company setup</Button>}</div></div>}<div className="policy-grid">{scoped(rowsFor('policies')).map(p=><div key={p.id} className="policy-card"><div className="policy-icon"><FileText size={22}/></div><span className="policy-category">{p.category}</span><h3>{p.title}</h3><p>{p.content}</p><small>Updated {fmt(p.last_updated)}</small>{isHR&&<div className="policy-edit"><Button variant="subtle" onClick={()=>open('Edit HR policy',`/policies/${p.id}`,[{key:'title',label:'Policy title',value:p.title},{key:'category',label:'Category',value:p.category},{key:'content',label:'Policy text',type:'textarea',value:p.content}],'Use only officially approved policies.','PATCH',{expected_revision:p.revision})}>Edit policy</Button></div>}</div>)}</div><p className="helper-note">Only HR-published policies are shown. Confirm legal requirements with HR.</p></>}
 {page==='reports'&&management&&<><Header eyebrow="PEOPLE INSIGHTS" title="Reports & analytics" desc="Aggregated and role-scoped workforce reporting to support HR decisions." right={<Button onClick={exportCSV}><Download size={17}/> Export department CSV</Button>}/><div className="metric-line">{Object.entries(stats).slice(0,5).map(([k,v])=><div key={k}><span>{titleCase(k)}</span><b>{String(v)}</b></div>)}</div><div className="dashboard-grid"><Section title="Headcount by department" subtitle="Workforce distribution, scoped to your permission level"><div className="chart-bars">{((report?.departments||[]) as Rec[]).map((r:Rec)=>{const max=Math.max(1,...(report?.departments||[]).map((x:Rec)=>x.value));return <div className="chart-line" key={r.name}><span>{r.name}</span><div><div style={{width:(r.value/max*100)+'%'}}/></div><strong>{r.value}</strong></div>})}</div></Section><Section title="Analytics integrity" subtitle="Data visibility and scope"><div className="insight-list"><div><ShieldCheck size={19}/><span>Managers only see summary data for their reporting team.</span></div><div><LockKeyhole size={19}/><span>CSV export contains aggregated department counts, not salaries or identities.</span></div><div><Activity size={19}/><span>Reports read current records from your organizational database.</span></div></div></Section></div></>}
 {page==='orgchart'&&<><Header eyebrow="STRUCTURE / REPORTING LINES" title="Organization chart" desc="Reporting relationships, teams and departments from the active staff directory."/><div className="metric-line"><div><span>Active employees</span><b>{rowsFor('orgChart').length}</b></div><div><span>Reporting managers</span><b>{new Set(rowsFor('orgChart').map(x=>x.manager_id).filter(Boolean)).size}</b></div><div><span>Departments</span><b>{new Set(rowsFor('orgChart').map(x=>x.department)).size}</b></div></div><div className="org-cards">{scoped(rowsFor('orgChart')).map(p=><article className="org-person" key={p.id}><Avatar name={p.name} color={p.avatar_color} size="large"/><div><strong>{p.name}</strong><small>{p.designation} · {p.department}</small><span>{p.manager_id?`Reports to ${rowsFor('orgChart').find(x=>x.id===p.manager_id)?.name||'Not assigned'}`:'Executive / no manager assigned'}</span></div></article>)}</div><p className="helper-note">HR may update reporting managers from Employee HRIS. Circular reporting structures are rejected.</p>{isHR&&rowsFor('orgChart').length===1&&<div className="privacy-panel"><Network size={21}/><div><strong>Reporting lines will grow with your team</strong><p>Create employee records, then assign their reporting managers using the Employee HRIS Edit action. The organization chart uses those real reporting relationships.</p><Button variant="outline" onClick={()=>setActive('employees')}>Manage employees and managers</Button></div></div>}</>}
 {page==='skills'&&<><Header eyebrow="TALENT / CAPABILITIES" title="Skills & competencies" desc="A searchable employee skills catalog and self-assessed proficiency levels." right={<div className="button-pair">{isHR&&<Button variant="outline" onClick={()=>open('Create skill','/skills/catalog',[{key:'name',label:'Skill name'},{key:'category',label:'Category'}])}><Plus size={15}/> Add catalog skill</Button>}<Button disabled={rowsFor('skillsCatalog').length===0} onClick={()=>open('Update my skill','/skills/assignments',[{key:'skill_id',label:'Skill',type:'select',options:rowsFor('skillsCatalog').map(x=>({value:String(x.id),label:`${x.name} · ${x.category}`}))},{key:'level',label:'Proficiency',type:'select',options:['Beginner','Intermediate','Advanced'],value:'Intermediate'}])}><Plus size={16}/> Update my skills</Button></div>}/><Section title="Talent skills inventory" subtitle="Managers can review direct-report skills; employees can see their own entries.">{boxTable('skillsAssignments',[col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('skill_name','Skill'),col('category'),col('level','Proficiency',r=><Badge value={r.level}/>),col('updated_at','Updated',r=>fmt(r.updated_at))])}</Section><Section title="Skills catalog" subtitle="Available skills and competency areas">{boxTable('skillsCatalog',[col('name','Skill'),col('category')])}</Section>{rowsFor('skillsCatalog').length===0&&<div className="privacy-panel"><BookMarked size={20}/><div><strong>Skills catalog not configured yet</strong><p>HR should add the approved skills catalog first. Employees can then select a skill and record their own proficiency level.</p>{isHR&&<Button variant="outline" onClick={()=>open('Create skill','/skills/catalog',[{key:'name',label:'Skill name'},{key:'category',label:'Category'}])}>Create the first skill</Button>}</div></div>}<p className="helper-note">Proficiency is self-reported; this is not a validated assessment or automated employment decision.</p></>}
 {page==='accounts'&&isHR&&<><Header eyebrow="SECURITY / IDENTITY" title="Account provisioning" desc="Create reusable sign-in accounts, choose access tiers, update passwords and manage JWT sessions." right={<Button disabled={busy||sendingInvite} onClick={makeManagedAccount}><UserRoundPlus size={16}/> Create account with password</Button>}/><div className="privacy-panel"><ShieldCheck size={22}/><div><strong>Administrator-managed account security</strong><p>Administrators create and edit database-backed accounts with sign-in email, work email, location, and access tiers. The internal MySQL ID is assigned automatically. Password hashes, not readable passwords, are saved in MySQL and are never returned by the API or saved in the browser. HR Sub-Admins have limited team-management permissions (effective manager role), not full HR admin access. Use one-time invitations for separate employee-controlled activation.</p></div></div><Section title="Sign-in accounts and access" subtitle="Deleted accounts are hidden by default. Select Permanently deleted in Account status to review history."><AccountDirectoryFilters rows={rowsFor('accounts')} value={accountFilters} onChange={setAccountFilters}/><Table rows={rowsFor('accounts').filter(r=>matchesAccount(r,accountFilters)&&matchesAccount(r,{...noAccountFilters,status:accountFilters.status,query:search}))} allCount={rowsFor('accounts').filter(r=>!r.account_deleted_at||accountFilters.status==='Permanently deleted').filter(r=>accountFilters.status!=='Permanently deleted'||r.account_deleted_at).length} onClearSearch={()=>{setSearch('');setAccountFilters(noAccountFilters)}} initialSortKey="code" cols={[col('code','Staff ID',r=><span title={`MySQL ID: ${r.id}`}>{r.code} (#{r.id})</span>),col('name','Employee',r=><strong>{r.name}</strong>),col('email','Sign-in email',r=>r.account_deleted_at?'—':r.email),col('work_email','Work email'),col('location','Location'),col('access_tier','Access tier',r=><Badge value={accountTier(r)}/>),col('account_active','Account status',r=><div><Badge value={accountStatus(r)}/>{Number(r.pending_invites)>0&&!r.account_deleted_at&&accountStatus(r)!=='Invitation pending'&&<small> Invitation pending</small>}</div>)]} actions={r=>r.account_deleted_at?<span>No sign-in actions</span>:<div className="button-pair"><Button variant="outline" disabled={busy||sendingInvite} onClick={()=>editManagedAccount(r)}>Edit details</Button><Button variant="outline" disabled={busy||sendingInvite||r.id===person.id} onClick={()=>setAccountPassword(r)}><KeyRound size={14}/> Set password</Button><Button variant="outline" disabled={busy||sendingInvite||(!r.account_active&&r.session_version!==0)} onClick={()=>createInvite(r)}>{sendingInvite?'Sending invitation…':Number(r.pending_invites)>0?'Replace invitation':'Email invitation'}</Button><Button variant="outline" disabled={busy||sendingInvite||r.id===person.id} onClick={()=>updateAccountRole(r)}>Change role</Button><Button variant="subtle" disabled={busy||sendingInvite||r.id===person.id} onClick={()=>action(`/admin/accounts/${r.id}`,'PATCH',{active:!r.account_active})}>{r.account_active?'Suspend':'Reactivate'}</Button><Button variant="subtle" disabled={busy||sendingInvite||r.id===person.id} onClick={()=>revokeAccountSessions(r)}>Revoke sessions</Button><Button variant="danger" disabled={busy||sendingInvite||r.id===person.id} onClick={()=>deleteManagedAccount(r)}><Trash2 size={14}/> Delete account permanently</Button>{r.role==='admin'&&<Button variant="subtle" disabled={busy||sendingInvite||r.id===person.id} onClick={()=>setDeveloperGrant(r)}>{r.developer_access?'Remove developer access':'Grant developer access'}</Button>}</div>}/></Section><SignupSettingsPanel/><SignupApprovalQueue/></>}

 {page==='reports'&&management&&<Section title="Six-month workforce trends" subtitle="Scope-limited headcount, approved leave requests and approved expense claims"><div className="trend-rows">{rowsFor('trends').map(row=><div className="trend-row" key={row.month}><strong>{row.month}</strong><div className="trend-meter"><span style={{width:`${Math.max(3,Math.min(100,row.headcount/Math.max(1,...rowsFor('trends').map(x=>x.headcount))*100))}%`}}/></div><span>{row.headcount} people · {row.approved_leave} approved leave · {row.approved_claims} approved claims</span></div>)}</div></Section>}
 {page==='audit'&&isHR&&<><Header eyebrow="COMPLIANCE / GOVERNANCE" title="Audit trail" desc="Trace changes to HR records and approval workflows." right={<Button variant="outline" onClick={()=>downloadProtectedCSV('/audit/export.csv','sass-hrm-audit-activity.csv')}><Download size={16}/> Export audit CSV</Button>}/><Section title="Recent activity events" subtitle="Actions and timestamps; detailed audit retention is not configured">{boxTable('audit',[col('action','Event',r=><strong>{titleCase(r.action.replaceAll('.',' '))}</strong>),col('target','Record'),col('actor_id','Actor ID'),col('details','Details'),col('created_at','Time',r=>fmt(r.created_at))])}</Section></>}

 {page==='timesheets'&&<><Header eyebrow="TIME / PROJECT TRACKING" title="Project timesheets" desc="Record work hours, submit entries, and follow manager approval decisions." right={<div className="button-pair">{isHR&&<Button variant="outline" onClick={()=>setActive('projects')}><BriefcaseBusiness size={16}/> Project Register</Button>}<Button onClick={()=>open('Add time entry','/timesheets',[{key:'work_day',label:'Work date',type:'date',value:today()},{key:'project',label:'Project / workstream'},{key:'hours',label:'Hours (0.25 increments)',type:'number',value:8,min:0.25,max:12},{key:'notes',label:'Work summary',type:'textarea',required:false}],'Use 0.25-hour increments. Submitted entries require manager review.')}><Plus size={16}/> Log hours</Button></div>}/>
 <div className="metric-line">{['Draft','Submitted','Approved','Rejected'].map(status=><div key={status}><span>{status}</span><b>{rowsFor('timesheets').filter(x=>x.status===status).length}</b></div>)}</div>
 <Section title="Work log" subtitle="Employees record their own time; reporting managers approve direct reports">{boxTable('timesheets',[col('employee_name','Employee'),col('work_day','Date',r=>fmt(r.work_day)),col('project','Project',r=><strong>{r.project}</strong>),col('hours','Hours',r=>`${r.hours} h`),col('notes','Summary'),col('status','Status',r=><Badge value={r.status}/>)],r=>r.status==='Draft'&&r.employee_id===person.id?<div className="button-pair"><Button variant="outline" onClick={()=>open('Edit draft hours',`/timesheets/${r.id}`,[{key:'hours',label:'Hours (0.25 increments)',type:'number',value:Number(r.hours),min:0.25,max:12,step:0.25},{key:'reason',label:'Change reason',minLength:3,maxLength:200}],'Only draft hours may be edited. Changes are recorded in revision history.','PUT')}>Edit hours</Button><Button variant="subtle" onClick={()=>action(`/timesheets/${r.id}/submit`,'POST',undefined,'Submitted for review')}>Submit</Button></div>:r.status==='Submitted'&&management&&r.employee_id!==person.id&&(isHR||r.manager_id===person.id)?<div className="button-pair"><Button variant="subtle" onClick={()=>action(`/timesheets/${r.id}/decision`,'POST',{decision:'Approved'},'Hours approved')}>Approve</Button><Button variant="outline" onClick={()=>action(`/timesheets/${r.id}/decision`,'POST',{decision:'Rejected'},'Hours rejected')}>Reject</Button></div>:null)}</Section></>}
 {page==='benefits'&&<><Header eyebrow="EMPLOYEE EXPERIENCE / BENEFITS" title="Benefits & programs" desc="Explore HR-managed programs, request enrollment, and track recorded status." right={isHR&&<Button onClick={()=>open('Create benefit program','/benefits/plans',[{key:'name',label:'Program name'},{key:'category',label:'Category'},{key:'description',label:'Program overview',type:'textarea'}])}><Plus size={16}/> New program</Button>}/>
 <div className="privacy-panel"><ShieldCheck size={20}/><div><strong>HR-managed programs</strong><p>Enrollment requests are not proof of insurance coverage or payment. HR must verify eligibility.</p></div></div>
 <div className="advanced-card-grid">{scoped(rowsFor('benefitPlans')).map(plan=>{const existing=rowsFor('benefitEnrollments').find(e=>e.plan_id===plan.id&&e.employee_id===person.id&&e.status==='Active');return <article className="feature-card" key={plan.id}><span className="feature-icon"><HeartHandshake size={22}/></span><small>{plan.category}</small><h3>{plan.name}</h3><p>{plan.description}</p><div className="feature-card-bottom">{existing?<Badge value="Requested"/>:<Badge value="Available"/>}{existing?<Button variant="outline" onClick={()=>action(`/benefits/enrollments/${existing.id}/cancel`,'POST',undefined,'Enrollment cancelled')}>Cancel enrollment</Button>:<Button onClick={()=>action('/benefits/enrollments','POST',{plan_id:plan.id},'Enrollment requested')}>Enroll</Button>}</div></article>})}</div>
 <Section title="Benefit enrollments" subtitle={isHR?'Organization enrollments':'Your benefit enrollments'}>{boxTable('benefitEnrollments',[col('plan_name','Program'),col('employee_name','Employee'),col('category'),col('status','Status',r=><Badge value={r.status==='Active'?'Requested':r.status}/>),col('enrolled_at','Enrolled',r=>fmt(r.enrolled_at))])}</Section></>}
 {page==='recognition'&&<><Header eyebrow="CULTURE / APPRECIATION" title="Recognition wall" desc="Celebrate teammates who show teamwork, innovation, ownership and customer focus." right={<Button onClick={()=>open('Recognize a colleague','/recognitions',[{key:'recipient_id',label:'Colleague',type:'select',options:employeeOptions.filter(x=>x.value!==String(person.id))},{key:'value',label:'Value',type:'select',options:['Teamwork','Innovation','Ownership','Customer Focus','Leadership'],value:'Teamwork'},{key:'message',label:'Appreciation message',type:'textarea'}])}><Award size={16}/> Give recognition</Button>}/>
 <div className="advanced-card-grid">{scoped(rowsFor('recognitions')).map(r=><article className="feature-card recognition-card" key={r.id}><span className="feature-icon"><Award size={22}/></span><Badge value={r.value}/><h3>{r.recipient_name}</h3><p>“{r.message}”</p><div className="feature-card-bottom"><span>From {r.sender_name}</span><small>{fmt(r.created_at)}</small></div></article>)}</div></>}
 {page==='surveys'&&<><Header eyebrow="EMPLOYEE VOICE / PULSE" title="Employee pulse surveys" desc="Share your feedback in short multiple-choice surveys. Aggregates are shown only after three responses." right={isHR&&<Button onClick={()=>open('Create pulse survey','/surveys',[{key:'title',label:'Survey name'},{key:'question',label:'Survey question'},{key:'choices',label:'Answer options (comma separated)',type:'textarea'}],'Individual employee answers are not visible through the application.')}><Plus size={16}/> New survey</Button>}/>
 <div className="privacy-panel"><Lock size={20}/><div><strong>Privacy threshold</strong><p>HR can view grouped results only after at least three responses. This workspace is not a certified anonymous survey platform.</p></div></div>
 <div className="advanced-card-grid">{scoped(rowsFor('surveys')).map(s=><article className="feature-card" key={s.id}><span className="feature-icon"><ClipboardList size={22}/></span><div className="feature-card-bottom"><Badge value={s.status}/>{s.my_answer_index!==null&&s.my_answer_index!==undefined&&<Badge value="Submitted"/>}</div><h3>{s.title}</h3><p>{s.question}</p><div className="survey-options">{(Array.isArray(s.choices)?s.choices:[]).map((choice:string,i:number)=><button key={i} type="button" disabled={s.status!=='Open'||s.my_answer_index!==null&&s.my_answer_index!==undefined} className={s.my_answer_index===i?'selected':''} onClick={()=>action(`/surveys/${s.id}/responses`,'POST',{answer_index:i},'Thank you for responding')}>{choice}{s.my_answer_index===i&&<Check size={14}/>}</button>)}</div>{isHR&&<div className="feature-card-bottom"><Button variant="outline" onClick={async()=>{try{setSurveyView(await req(`/surveys/${s.id}/results`))}catch(e){notify((e as Error).message,'error')}}}>View results</Button><Button variant="subtle" onClick={()=>askUpdate(`/surveys/${s.id}`,'status',s.status==='Open'?'Closed':'Open')}>{s.status==='Open'?'Close':'Reopen'}</Button></div>}</article>)}</div>
 {surveyView&&isHR&&<Section title="Survey response summary" subtitle="Results are grouped and cannot identify individual answers" actions={<Button variant="subtle" onClick={()=>setSurveyView(null)}>Close</Button>}><div className="result-panel"><strong>{surveyView.participants} participants</strong>{surveyView.threshold_met?(Array.isArray(surveyView.results)?surveyView.results:[]).map((r:Rec)=><div className="result-row" key={r.choice}><span>{r.choice}</span><strong>{r.count}</strong></div>):<p>At least three participants are required before grouped results are available.</p>}</div></Section>}</>}
 {page==='interviews'&&management&&<><Header eyebrow="RECRUITMENT / INTERVIEWS" title="Interview scheduling" desc="Schedule candidate interviews and track appointment status with role checks." right={<Button onClick={()=>open('Schedule interview','/recruitment/interviews',[{key:'candidate_id',label:'Candidate',type:'select',options:rowsFor('candidates').map(x=>({value:String(x.id),label:`${x.name} (${x.job_title})`}))},{key:'interviewer_id',label:'Interviewer',type:'select',options:isHR?employeeOptions.filter(x=>rowsFor('employees').some(e=>e.id===Number(x.value)&&e.role!=='employee')):[{value:String(person.id),label:person.name}],value:String(person.id)},{key:'scheduled_at',label:'Date & time',type:'datetime-local',value:interviewTime()},{key:'duration_minutes',label:'Duration (minutes)',type:'number',value:45,min:15,max:180},{key:'mode',label:'Meeting mode',type:'select',options:['Video','On-site','Phone'],value:'Video'},{key:'notes',label:'Preparation notes',type:'textarea',required:false}],'Only appointment metadata is recorded; meeting invitations require an integrated calendar service.')}><Plus size={16}/> Schedule interview</Button>}/>
 <Section title="Candidate appointments" subtitle="Only HR and management can access recruitment data">{boxTable('interviews',[col('candidate_name','Candidate',r=><strong>{r.candidate_name}</strong>),col('job_title','Position'),col('interviewer_name','Interviewer'),col('scheduled_at','Interview time',r=>new Date(r.scheduled_at).toLocaleString('en-IN')),col('mode','Mode'),col('status','Status',r=><Badge value={r.status}/>)],r=>r.status==='Scheduled'&&(isHR||r.interviewer_id===person.id)?<div className="button-pair"><Button variant="subtle" onClick={()=>askUpdate(`/recruitment/interviews/${r.id}`,'status','Completed')}>Complete</Button><Button variant="outline" onClick={()=>askUpdate(`/recruitment/interviews/${r.id}`,'status','Cancelled')}>Cancel</Button></div>:<span className="muted">—</span>)}</Section></>}
 {page==='tasks'&&<><Header eyebrow="WORKFLOW / TASK MANAGER" title="HR tasks & follow-ups" desc="Assign, complete and track HR-related work with clear ownership and due dates." right={management&&<Button onClick={()=>open('Assign HR task','/tasks',[{key:'title',label:'Task title'},{key:'assignee_id',label:'Owner',type:'select',options:employeeOptions},{key:'due_date',label:'Due date',type:'date',value:nextMonth()},{key:'priority',label:'Priority',type:'select',options:['Low','Normal','High'],value:'Normal'}])}><Plus size={16}/> Assign task</Button>}/>
 <div className="metric-line">{['Open','In Progress','Completed'].map(state=><div key={state}><span>{state}</span><b>{rowsFor('tasks').filter(x=>x.status===state).length}</b></div>)}</div>
 <Section title="Assigned tasks" subtitle="Manage your own tasks; managers may assign work to direct reports">{boxTable('tasks',[col('title','Task',r=><strong>{r.title}</strong>),col('assignee_name','Owner'),col('due_date','Due date',r=>fmt(r.due_date)),col('priority','Priority',r=><Badge value={r.priority}/>),col('status','Progress',r=><Badge value={r.status}/>)],r=><select className="inline-select" value={r.status} onChange={e=>askUpdate(`/tasks/${r.id}`,'status',e.target.value)}>{['Open','In Progress','Completed'].map(x=><option key={x}>{x}</option>)}</select>)}</Section></>}
 {(page==='assets'||page==='documents'&&rowsFor('documents').length>0)&&<EmployeeServiceOperations key={'employeeserviceoperations-'+page} page={page as 'assets'|'documents'} role={person.role} userId={person.id} assets={rowsFor('assets')} documents={rowsFor('documents')} employees={rowsFor('employees')} refreshCore={refresh}/>}
 {page==='approvals'&&(isHR||person.role==='manager')&&<><Header eyebrow="WORKFLOWS / MANAGEMENT" title="Approval inbox" desc="Review leave, expenses, attendance, work arrangements and offboarding in one place."/><ServiceViewScope key={person.id} module="approvals" api={req}>{prefs=>{
 const options=fieldsFor('approvals',isHR)[0].choices;
 const filter=approvalFilter??prefs.view.filter;
 const requests=rowsFor('approvals');
 const visible=sortServiceRows(scoped(requests).filter(row=>!filter||row.kind===filter),prefs.view.order,{date:r=>r.start_date});
 return <><ServiceViewSettings title="Approval inbox" state={prefs} isHR={isHR} onApply={()=>setApprovalFilter(null)}/>
 <div className="metric-line">{options.filter(([kind])=>kind).map(([kind])=><div key={kind}><span>{kind} requests</span><b>{requests.filter(x=>x.kind===kind).length}</b></div>)}</div>
 <Section title="Awaiting decisions" subtitle="Showing up to 40 pending requests per type. Managers see authorized direct-report requests.">
 <label className="service-current-filter">Request type<select value={filter} onChange={e=>setApprovalFilter(e.target.value)}>{options.map(([value,label])=><option key={value} value={value}>{label}</option>)}</select></label>
 <Table key={prefs.view.order} rows={visible} allCount={requests.length} onClearSearch={()=>{setSearch('');setApprovalFilter('')}} emptyLabel="No requests awaiting decisions" cols={[col('kind','Request type',r=><Badge value={r.kind}/>),col('employee_name','Employee',r=><strong>{r.employee_name}</strong>),col('label','Details'),col('start_date','Date',r=>fmt(r.start_date))]} actions={r=>{
  const decide=(label:string,method:string,payload:Rec)=>{
   if(busy||loadFailures.includes('approvals'))return;
   setDialog({title:label+' '+String(r.kind).toLowerCase()+' request',description:`For ${r.employee_name} · ${fmt(r.start_date)}. This records a decision in the original workflow.`,
    path:r.path,method,fields:r.kind==='Expense'?[{key:'reason',label:'Review reason',type:'textarea',minLength:5,maxLength:500}]:[],fixed:payload,submitLabel:label,success:r.kind==='Expense'?'Review recorded. No payment was initiated.':'Request updated.'});
  };
  const disabled=busy||loadFailures.includes('approvals');
  const patch=['Expense','Offboarding'].includes(r.kind);
  return <div className="button-pair">
   {r.kind==='Offboarding'&&r.status==='Requested'&&<Button variant="outline" disabled={disabled} onClick={()=>decide('Mark under review','PATCH',{status:'Under Review'})}>Review</Button>}
   {(r.kind!=='Offboarding'||r.status==='Under Review')&&<Button variant="subtle" disabled={disabled} onClick={()=>decide('Approve',patch?'PATCH':'POST',patch?{status:'Approved'}:{decision:'Approved'})}>Approve</Button>}
   {r.kind!=='Offboarding'&&<Button variant="outline" disabled={disabled} onClick={()=>decide('Reject',patch?'PATCH':'POST',patch?{status:'Rejected'}:{decision:'Rejected'})}>Reject</Button>}
  </div>
 }}/></Section></>}}</ServiceViewScope></>}
 {page==='calendar'&&<PersonalCalendar zone={leaveZone??'UTC'} official={rowsFor('calendar') as {day:string;kind:string;title:string;status:string}[]}/>}

 {page==='privateprofile'&&<><Header eyebrow="PERSONAL / PRIVACY" title="My private contact profile" desc="This information is visible only to you and authorized HR administrators. Your manager and colleagues cannot access it." right={<Button onClick={()=>open('Update private contact information','/private-profile/me',[
  {key:'contact_phone',label:'Contact phone',required:false,value:privateProfile.contact_phone||''},
  {key:'emergency_contact_name',label:'Emergency contact name',required:false,value:privateProfile.emergency_contact_name||''},
  {key:'emergency_contact_phone',label:'Emergency contact number',required:false,value:privateProfile.emergency_contact_phone||''},
  {key:'mailing_address',label:'Mailing address',type:'textarea',required:false,value:privateProfile.mailing_address||''}
 ],'Private fields are excluded from the employee directory and audits.','PATCH')}><Plus size={16}/> Edit my profile</Button>}/><Section title="Your personal contact details" subtitle="Only your own profile is loaded into this page"><div className="account-facts">{[['Contact number',privateProfile.contact_phone],['Emergency contact',privateProfile.emergency_contact_name],['Emergency phone',privateProfile.emergency_contact_phone],['Mailing address',privateProfile.mailing_address]].map(([k,v])=><div key={k}><span>{k}</span><strong>{v||'Not provided'}</strong></div>)}</div></Section><div className="privacy-banner"><ShieldCheck size={21}/> Data entered here is for this workspace. Complete a formal security and data protection review before storing sensitive information.</div></>}
 {page==='workmode'&&<><Header eyebrow="WORKPLACE / FLEXIBILITY" title="Work arrangement requests" desc="Request Remote, Hybrid or On-site work, then track manager and HR decisions." right={<Button onClick={()=>open('Request a work arrangement','/work-mode/requests',[
  {key:'requested_mode',label:'New work mode',type:'select',options:['Remote','Hybrid','On-site'].filter(m=>m!==person.work_mode)},
  {key:'effective_date',label:'Effective date',type:'date',value:today(),min:today()},
  {key:'reason',label:'Business reason',type:'textarea'}
 ],'The request must be approved before your working arrangement is changed.')}><Plus size={16}/> New request</Button>}/><div className="metric-line"><div><span>Current work mode</span><b>{rowsFor('employees').find(x=>x.id===person.id)?.work_mode||person.work_mode}</b></div><div><span>Pending requests</span><b>{rowsFor('workModeRequests').filter(x=>x.status==='Pending').length}</b></div></div><Section title="Work arrangement workflow" subtitle="Employees manage their requests; managers approve only direct reports">{boxTable('workModeRequests',[
  col('employee_name','Employee'),col('current_mode','Current mode'),col('requested_mode','Requested'),col('effective_date','Effective from',r=>fmt(r.effective_date)),col('status','Status',r=><Badge value={r.status}/>),col('reason','Reason')
 ],r=>r.status==='Pending'?<div className="button-pair">{r.employee_id===person.id&&<Button variant="outline" onClick={()=>action(`/work-mode/requests/${r.id}/cancel`,'POST',undefined,'Request cancelled')}>Cancel</Button>}{management&&r.employee_id!==person.id&&<><Button variant="subtle" onClick={()=>action(`/work-mode/requests/${r.id}/decision`,'POST',{decision:'Approved'},'Request approved')}>Approve</Button><Button variant="outline" onClick={()=>action(`/work-mode/requests/${r.id}/decision`,'POST',{decision:'Rejected'},'Request rejected')}>Reject</Button></>}</div>:<span className="muted">—</span>)}</Section>{isHR&&<div className="inline-toolbar"><Button variant="outline" onClick={()=>action('/work-mode/activate-due','POST',undefined,'Due approved changes activated')}><CalendarCheck2 size={16}/> Apply scheduled approvals due today</Button></div>}</>}
 {page==='compliance'&&<><Header eyebrow="COMPLIANCE / POLICY RECEIPTS" title="Policy acknowledgements" desc="Read company policies and acknowledge their current versions; updates require a fresh acknowledgement."/><div className="metric-line"><div><span>Current policies</span><b>{rowsFor('policyCompliance').length}</b></div><div><span>Need acknowledgement</span><b>{rowsFor('policyCompliance').filter(x=>!x.acknowledged_at).length}</b></div></div><Section title="My policy receipts" subtitle="Acknowledgements are tracked against each policy revision">{boxTable('policyCompliance',[
 col('title','Policy'),col('category'),col('revision','Revision'),col('last_updated','Updated',r=>fmt(r.last_updated)),col('acknowledged_at','Acknowledgement',r=>r.acknowledged_at?<Badge value="Acknowledged"/>:<Badge value="Pending"/>)
 ],r=><Button variant="outline" disabled={!!r.acknowledged_at} onClick={()=>{const p=rowsFor('policies').find(p=>p.id===r.policy_id);if(p&&p.revision===r.revision)open(`Acknowledge: ${p.title} (revision ${p.revision})`,`/policy-compliance/${r.policy_id}/acknowledge?expected_revision=${p.revision}`,[],p.content);else notify('Unable to open the policy','error')}}>{r.acknowledged_at?'Recorded':'Read & acknowledge'}</Button>)}</Section>{isHR&&<Section title="Organization acknowledgement coverage" subtitle="Summary counts for the current revision only">{boxTable('policyComplianceSummary',[col('title'),col('revision'),col('acknowledged','Acknowledged'),col('active_employees','Active workforce')])}</Section>}</>}
 {(['career','voice','discipline'] as const).includes(page as any)&&<CultureModule key={'culturemodule-'+page} kind={page as 'career'|'voice'|'discipline'} user={person as any}/>}
 {page==='globalsearch'&&<GlobalSearch navigate={setActive} role={person.role}/>}
 {page==='dataquality'&&isHR&&<DataQualityCenter navigate={setActive}/>}
 {page==='excelcenter'&&isHR&&<ExcelDataCenter navigate={setActive}/>}
 {page==='settingscenter'&&isHR&&<AdminSettingsCenter mode="center" navigate={setActive} canOpen={canOpenPage}/>}
 {page==='talentsettings'&&isHR&&<AdminSettingsCenter mode="talent" navigate={setActive} canOpen={canOpenPage}/>}
 {page==='settings'&&<><Header eyebrow="ACCOUNT / PREFERENCES" title="My workspace" desc="Manage your personal profile, security, and workspace preferences."/><div className="dashboard-grid"><Section title="Account information" subtitle="Your active session"><div className="account-block"><AccountAvatar name={person.name} color={person.avatar_color} size="large"/><div><h2>{person.name}</h2><p>{person.designation}</p></div></div><div className="account-facts">{[['Employee ID',person.code],['Email',person.email],['Access role',titleCase(person.role)],['Department',person.department],['Location',person.location],['Work arrangement',person.work_mode]].map(([k,v])=><div key={k}><span>{k}</span><strong>{v}</strong></div>)}</div></Section><Section title="Platform security" subtitle="Account security"><div className="security-list"><div><CheckCircle2 size={18}/> Password-protected, scoped session tokens</div><div><CheckCircle2 size={18}/> Manager, HR and employee permissions</div><div><CheckCircle2 size={18}/> Audit trail for sensitive workflows</div><div><CircleHelp size={18}/> Enterprise SSO / MFA requires production integration</div><div><CircleHelp size={18}/> Security review and organization policies are required before handling sensitive employee records.</div></div><div className="button-pair"><Button variant="outline" onClick={exportMyRecords}><FileDown size={16}/> Export my HR records (JSON)</Button><Button variant="outline" onClick={signOut}><LogOut size={16}/> Sign out</Button></div></Section></div></>}
 {page==='settings'&&<div className="inline-toolbar"><Button variant="outline" onClick={()=>setActive('profile')}><UserRoundCheck size={16}/> Manage my professional profile</Button>{isHR&&<Button variant="outline" onClick={()=>setActive('profilemgmt')}><UsersRound size={16}/> Open profile management</Button>}</div>}
 {page==='settings'&&<ModuleSettingsDirectory navigate={setActive} canOpen={canOpenPage}/>}
 {page==='settings'&&<WorkspacePreferences saved={workspaceDisplay.saved} loadError={workspaceDisplay.loadError} retry={workspaceDisplay.reload} savePreferences={workspaceDisplay.save}/>}
 {page==='mysecurity'&&<AccountSecurityCenter mode="me" navigate={setActive} onRevoke={logout}/>}
 {page==='securityaudit'&&isHR&&<AccountSecurityCenter mode="admin" navigate={setActive} onRevoke={logout}/>}
 {page==='settings'&&<div className="inline-toolbar"><Button variant="outline" onClick={()=>setActive('workcenter')}><ClipboardCheck size={16}/> Open action center</Button>{isHR&&<><Button variant="outline" onClick={()=>setActive('settingscenter')}><Settings2 size={16}/> Administration settings center</Button><Button variant="outline" onClick={()=>setActive('workflowsettings')}><Settings2 size={16}/> Workflow configuration</Button></>}</div>}
 {page==='approvals'&&isHR&&<EmployeeServiceOperations page="approvals" role={person.role} userId={person.id} assets={rowsFor('assets')} documents={rowsFor('documents')} employees={rowsFor('employees')} refreshCore={refresh}/>}
 {(['performance','training','recognition'] as const).includes(page as any)&&<CultureEnhancements key={'culture-'+page} page={page as 'performance'|'training'|'recognition'} userId={Number(person.id)} isHR={isHR} goals={rowsFor('goals')} enrollments={rowsFor('enrollments')} recognitions={rowsFor('recognitions')}/>}
 {page==='compliance'&&isHR&&<GovernanceControls key="phase37-evidence" api={req} employeeId={Number(person.id)}/>}
 {page==='compliance'&&isHR&&<PolicyCampaigns records={rowsFor('policies')} api={req}/>}
 {page==='timesheets'&&<WorkflowHistory key="time-history" kind="timesheets" records={rowsFor('timesheets')} api={req}/>}
 {page!=='expenses'&&<CompensationTools key={'comp-'+page} page={page} isHR={isHR} userId={Number(person.id||0)} expenses={rowsFor('expenses')} benefits={rowsFor('benefitEnrollments')} refreshCore={refresh}/>}
 {page!=='requestdesk'&&<TalentTools key={'talenttools-'+page} page={page} isHR={isHR} management={management} userId={Number(person.id||0)} candidates={rowsFor('candidates')} employees={rowsFor('employees')} tickets={rowsFor('tickets')} offboarding={rowsFor('offboarding')} tasks={rowsFor('tasks')} jobs={rowsFor('jobs')} onboarding={rowsFor('onboarding')} interviews={rowsFor('interviews')} refreshCore={refresh}/>} 
 </div></main><footer className="footer">© 2026 SASS Innovations <span>Technology · Transformation · Talent</span><span className="footer-right">SASS HRM · SASS INNOVATIONS ENTERPRISE</span></footer></div>
 <FloatingAIBot open={aiDockOpen} onOpenChange={setAiDockOpen} user={{name:String(person.name||''),role:String(person.role||'')}} navigate={setActive} activeFeatureKey={page}/>

 {dialog&&<DialogBox key={dialog.title+dialog.path} dialog={dialog} close={()=>setDialog(null)} busy={busy} submit={async body=>action(dialog.path,dialog.method||'POST',dialog.path==='/surveys'?{...body,choices:String(body.choices).split(',').map((x:string)=>x.trim()).filter(Boolean)}:dialog.path==='/recruitment/interviews'?{...body,scheduled_at:new Date(body.scheduled_at).toISOString()}:body,dialog.success||'Changes saved successfully')}/>}
 </div>
}
export default App;
