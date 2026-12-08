import {ArrowRight, Search, Settings2} from 'lucide-react';
import {useState,type MouseEvent} from 'react';
import {VISIBLE_FEATURE_GROUPS} from './featureCatalog';
import {menuGroups,sidebarSearchText,sidebarSettingsNotes} from './sidebarGroups';
import {pageUrl} from './pageRoutes';
import './module-settings-navigation.css';

export type SettingsLink={key:string;label:string;detail:string};
const talent:SettingsLink={key:'talentsettings',label:'Talent & service guidance',detail:'Organization-wide hiring, employee services and review guidance.'};
const workflow:SettingsLink={key:'workflowsettings',label:'Workflow settings',detail:'Reminder windows and the Action Center notice.'};
const compensation:SettingsLink={key:'compensationsettings',label:'Compensation guidance',detail:'Organization-wide review guidance, separate from operational policies.'};
const org:SettingsLink={key:'orgsettings',label:'Organization settings',detail:'Company profile, time zone, office directory and reporting preferences.'};
const related:Record<string,SettingsLink[]>=Object.fromEntries([
 ...['employees','organization','companysetup'].map(key=>[key,[org,{key:'companysetup',label:'HRIS import & upload readiness',detail:'Validate, preview and import employee data.'}]]),
 ...['recruitment','candidatesearch','interviews','offboarding','documents','assets','performance','performancecycles','appraisals','growthplans','training','voice','policies'].map(key=>[key,[talent]]),
 ...['onboarding','requestdesk','tasks','tasktemplates','workcenter'].map(key=>[key,[workflow,talent]]),
 ['reminders',[workflow]],
 ['orgchart',[org,{key:'employees',label:'Employee HRIS',detail:'Edit reporting managers from the original employee records.'}]],
 ['accounts',[{key:'securityaudit',label:'Account sign-in review',detail:'Review sign-in history in the authorized console.'}]],
 ['compliance',[{key:'policies',label:'Policies & handbook',detail:'Read or administer policy content.'}]],
 ['reviewprogress',[{key:'appraisals',label:'Employee appraisals',detail:'Open the original appraisal workflow.'}]],
 ['payroll',[{key:'payrollengine',label:'Payroll workbench',detail:'Manage current pay runs in the original workflow.'},compensation]],
 ['approvals',[{key:'workcenter',label:'Action center',detail:'Review other authorized actions and alerts.'}]],
 ['vault',[{key:'documents',label:'Employee documents',detail:'Open the separate metadata register.'}]],
 ...['attendance','corrections','shifts','timesheets','leave','coverage','payrollengine','benefits','expenses'].map(key=>[key,[compensation]]),
 ...['profile','mysecurity'].map(key=>[key,[{key:'settings',label:'My settings',detail:'Personal display preferences and workspace settings links.'}]]),
] as [string,SettingsLink[]][]);

const labels=Object.fromEntries(VISIBLE_FEATURE_GROUPS.flatMap(group=>group.pages.map(page=>[page.key,page.label])));
Object.assign(labels,{recruitment:'Recruitment Workspace',products:'Products',projects:'Projects'});
const settingsGroups=[...menuGroups,{title:'Related pages',keys:['candidatesearch','interviews','settings']}];
const queryWords=(q:string)=>q.toLocaleLowerCase().trim().split(/\s+/).filter(Boolean);
const hasWords=(value:string,words:string[])=>words.every(word=>value.toLocaleLowerCase().includes(word));
export function moduleSettingsLinks(page:string,canOpen:(key:string)=>boolean){
 return (Object.prototype.hasOwnProperty.call(related,page)?related[page]:[]).filter(item=>item.key!==page&&canOpen(item.key));
}
export function findSettingsModules(q:string,canOpen:(key:string)=>boolean){
 const words=queryWords(q);
 return settingsGroups.map(group=>({...group,pages:group.keys.map(key=>({key,label:labels[key]}))
  .filter(item=>item.label&&canOpen(item.key)&&hasWords([group.title,sidebarSearchText(item.key,item.label),
   ...moduleSettingsLinks(item.key,canOpen).map(link=>link.label+' '+link.detail)].join(' '),words))})).filter(group=>group.pages.length);
}
export function ModuleLink({page,navigate,children}:{page:string;navigate:(key:string)=>void;children:React.ReactNode}){
 const open=(e:MouseEvent<HTMLAnchorElement>)=>{
  if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
  e.preventDefault();navigate(page);
 };
 return <a href={pageUrl(page)} onClick={open}>{children}</a>;
}
export function ModuleSettingsLinks({page,navigate,canOpen}:{page:string;navigate:(key:string)=>void;canOpen:(key:string)=>boolean}){
 const links=moduleSettingsLinks(page,canOpen);
 if(!links.length)return null;
 return <nav className="ms-related" aria-label="Related module settings"><span><Settings2 size={16} aria-hidden="true"/> Related settings</span>{links.map(link=><ModuleLink key={link.key} page={link.key} navigate={navigate}>{link.label}<ArrowRight size={14} aria-hidden="true"/></ModuleLink>)}</nav>;
}
export function ModuleSettingsDirectory({navigate,canOpen}:{navigate:(key:string)=>void;canOpen:(key:string)=>boolean}){
 const [query,setQuery]=useState('');
 const groups=findSettingsModules(query,canOpen);
 const searching=!!query.trim();
 return <section className="ms-directory" aria-labelledby="ms-heading">
  <h2 id="ms-heading">Modules & settings directory</h2>
  <p>Find a module, see where its controls live, and open the original screen. The directory doesn’t create a second copy of any settings.</p>
  <label className="ms-search"><span><Search size={17} aria-hidden="true"/> Find a module or settings page</span><input type="search" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Try payroll, document or time zone"/></label>
  <p role="status">{groups.reduce((count,group)=>count+group.pages.length,0)} modules found</p>
  {groups.map(group=><details key={group.title} open={searching?true:undefined}><summary>{group.title} <small>{group.pages.length} modules</small></summary>
   <ul>{group.pages.map(page=><li key={page.key}><ModuleLink page={page.key} navigate={navigate}>{page.label}<ArrowRight size={14} aria-hidden="true"/></ModuleLink>{sidebarSettingsNotes[page.key]&&<small>{sidebarSettingsNotes[page.key]}</small>}{moduleSettingsLinks(page.key,canOpen).map(link=><ModuleLink key={link.key} page={link.key} navigate={navigate}><Settings2 size={13} aria-hidden="true"/>{link.label}</ModuleLink>)}</li>)}</ul>
  </details>)}
  {!groups.length&&<p>No modules match. Try a shorter search.</p>}
 </section>;
}
