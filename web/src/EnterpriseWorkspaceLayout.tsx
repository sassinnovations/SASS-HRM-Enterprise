import {useState} from 'react';
import {List} from 'lucide-react';
import {menuGroups} from './sidebarGroups';

type ModuleChoice={key:string;label:string};
export function workspaceModuleGroups(modules:ModuleChoice[],canOpen:(key:string)=>boolean){
 const available=modules.filter(m=>canOpen(m.key));
 const known=new Set(menuGroups.flatMap(g=>g.keys));
 const groups=menuGroups.map(g=>({title:g.title,modules:g.keys.flatMap(key=>available.filter(m=>m.key===key))}));
 const secondary=available.filter(m=>!known.has(m.key)&&m.key!=='helpdesk'&&m.key!=='assistant');
 if(canOpen('settings')&&!secondary.some(m=>m.key==='settings'))secondary.push({key:'settings',label:'Settings'});
 return [...groups,{title:'Related pages & settings',modules:secondary}].filter(g=>g.modules.length);
}
export function WorkspaceModuleBar({page,modules,canOpen,navigate}:{page:string;modules:ModuleChoice[];canOpen:(key:string)=>boolean;navigate:(key:string)=>void}){
 const groups=workspaceModuleGroups(modules,canOpen);
 const active=groups.find(g=>g.modules.some(m=>m.key===page))?.title||groups[0]?.title||'';
 const [chosen,setChosen]=useState(active);
 const current=groups.find(g=>g.title===chosen)||groups.find(g=>g.title===active)||groups[0];
 if(!current)return null;
 return <nav className="enterprise-module-bar" aria-label="Quick module navigation">
  <div className="enterprise-module-label"><List size={17} aria-hidden="true"/><strong>Module navigator</strong></div>
  <label><span>Area</span><select value={current.title} onChange={e=>setChosen(e.target.value)}>{groups.map(g=><option key={g.title}>{g.title}</option>)}</select></label>
  <label><span>Page</span><select value={current.modules.some(m=>m.key===page)?page:''} onChange={e=>{if(e.target.value&&canOpen(e.target.value))navigate(e.target.value)}}><option value="" disabled>Choose a page</option>{current.modules.map(m=><option key={m.key} value={m.key}>{m.label}</option>)}</select></label>
 </nav>;
}
