import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
const web=fileURLToPath(new URL('../web',import.meta.url));
const req=createRequire(web+'/package.json'), React=req('react');
const {renderToStaticMarkup}=req('react-dom/server');
const {createServer}=await import(web+'/node_modules/vite/dist/node/index.js');
const vite=await createServer({root:web,server:{middlewareMode:true,hmr:false},optimizeDeps:{noDiscovery:true,include:[]},appType:'custom'});
try{
 const {changedSettings,mergeSettings,displaySettingNumber,parseSettingNumber}=await vite.ssrLoadModule('/src/useModuleSettings.ts');
 const {ModuleSettingsDirectory,ModuleSettingsLinks,moduleSettingsLinks,findSettingsModules}=await vite.ssrLoadModule('/src/ModuleSettingsNavigation.tsx');
 const {AdminSettingsCenter}=await vite.ssrLoadModule('/src/AdminSettingsCenter.tsx');
 const {CompensationSettings}=await vite.ssrLoadModule('/src/CompensationSettings.tsx');
 const {WorkspaceControl}=await vite.ssrLoadModule('/src/WorkspaceControl.tsx');
 const {OrganizationSettings,validCompanyProfile,officeMatches}=await vite.ssrLoadModule('/src/OrganizationSettings.tsx');
 const {ExpensesClaims}=await vite.ssrLoadModule('/src/ExpensesClaims.tsx');
 const {DocumentRegisterFilters,matchesDocument,noDocumentFilters}=await vite.ssrLoadModule('/src/DocumentRegisterFilters.tsx');

 const base={window:4,cutoff:25,notice:''};
 assert.deepEqual(changedSettings(base,{...base}),[]);
 const expense={allowed_categories:['Travel','Meals'],max_claim_amount:1000};
 assert.deepEqual(changedSettings(expense,{...expense,allowed_categories:['Travel','Meals']}),[]);
 assert.deepEqual(mergeSettings(expense,{...expense,max_claim_amount:1500},{...expense,allowed_categories:['Meals']}).settings,
  {allowed_categories:['Meals'],max_claim_amount:1500});
 assert.deepEqual(mergeSettings(expense,{...expense,allowed_categories:['Travel']},{...expense,allowed_categories:['Meals']}).conflicts,['allowed_categories']);
 const documentRows=[{title:'Employment letter',employee_name:'Example One',document_type:'Other',status:'Verified'},
  {title:'Tax form',employee_name:'Example Two',document_type:'Compliance',status:'Pending'}];
 assert.ok(matchesDocument(documentRows[1],{query:'TAX  TWO',type:'Compliance',status:'Pending'}));
 assert.ok(!matchesDocument(documentRows[1],{query:'tax',type:'Compliance',status:'Verified'}));
 assert.match(renderToStaticMarkup(React.createElement(DocumentRegisterFilters,{rows:documentRows,filters:{...noDocumentFilters,status:'Pending'},onChange:()=>{}})),/Showing 1 of 2 accessible document records/);

 assert.deepEqual(mergeSettings(base,{...base,window:6},{...base,cutoff:28}),{settings:{window:6,cutoff:28,notice:''},conflicts:[]});
 assert.deepEqual(mergeSettings(base,{...base,window:6},{...base,window:7}).conflicts,['window']);
 assert.deepEqual(mergeSettings(base,{...base,window:6},{...base,window:6}).conflicts,[]);
 assert.ok(Number.isNaN(parseSettingNumber(' ')));
 assert.equal(parseSettingNumber('0'),0);
 assert.equal(displaySettingNumber(NaN),'');
 const all=()=>true, none=()=>false, navigate=()=>{};
 const adminMatches=findSettingsModules('document',all).flatMap(group=>group.pages.map(page=>page.key));
 assert.ok(adminMatches.includes('documents')&&adminMatches.includes('vault'));
 const employeeKeys=new Set(['inbox','calendar','mysecurity','settings']);
 const employee=key=>employeeKeys.has(key);
 function render(C,props){return renderToStaticMarkup(React.createElement(C,{navigate,canOpen:all,...props}));}
 const adminDirectory=render(ModuleSettingsDirectory);
 assert.match(adminDirectory,/Find a module or settings page/);
 assert.match(adminDirectory,/href="\/services\/employee-documents"/);
 assert.doesNotMatch(adminDirectory,/href="\/talent\/hr-helpdesk"/);
 const personalDirectory=render(ModuleSettingsDirectory,{canOpen:employee});
 assert.match(personalDirectory,/href="\/workspace\/notifications"/);
 assert.doesNotMatch(personalDirectory,/\/people\/organization-settings|\/services\/employee-documents/);
 assert.equal(moduleSettingsLinks('toString',all).length,0);
 assert.equal(moduleSettingsLinks('employees',none).length,0);
 assert.equal(render(ModuleSettingsLinks,{page:'employees',canOpen:employee}),'');
 assert.match(render(ModuleSettingsLinks,{page:'documents'}),/Talent &amp; service guidance/);
 assert.match(render(ModuleSettingsLinks,{page:'onboarding'}),/Workflow settings/);
 assert.match(render(AdminSettingsCenter,{mode:'center'}),/Modules &amp; settings directory/);
 assert.match(render(AdminSettingsCenter,{mode:'talent'}),/<button[^>]*disabled=""[^>]*>.*Save settings/);
 assert.match(render(CompensationSettings,{isHR:true}),/Loading saved settings/);
 const org={name:' Example ',legal_name:'Example Ltd',country:'India',timezone:'Asia/Kolkata',contact_email:'hr@example.test',website:'https://example.test'};
 assert.ok(validCompanyProfile(org));
 assert.ok(!validCompanyProfile({...org,legal_name:'  '}));
 assert.ok(!validCompanyProfile({...org,website:'http://example.test'}));
 assert.ok(!validCompanyProfile({...org,country:'x'.repeat(81)}));
 const office={code:'HYD01',name:'Hyderabad Office',city:'Hyderabad',country:'India',address:'Madhapur',timezone:'Asia/Kolkata',is_active:true};
 assert.ok(officeMatches(office,'KOLKATA  hyd01','active'));
 assert.ok(!officeMatches(office,'HYD','inactive'));
 assert.ok(officeMatches({...office,is_active:false},' Madhapur ','inactive'));
 const orgMarkup=render(OrganizationSettings,{onOrganizationSaved:()=>{}});
 assert.match(orgMarkup,/Discard identity changes/);
 assert.match(orgMarkup,/<button[^>]*disabled=""[^>]*>.*?Save company details/);
 assert.match(orgMarkup,/<select[^>]*disabled=""[^>]*>/);
 assert.match(render(OrganizationSettings,{onOrganizationSaved:()=>{}}),/<button[^>]*disabled=""[^>]*>.*?Save workspace preferences/);
 assert.match(render(ExpensesClaims,{isHR:true,userId:1,expenses:[],onChanged:async()=>{}}),/Expense policy settings/);
 assert.doesNotMatch(render(ExpensesClaims,{isHR:false,userId:2,expenses:[],onChanged:async()=>{}}),/Expense policy settings/);

 assert.match(render(WorkspaceControl,{mode:'workflowsettings',isHR:true}),/<button[^>]*type="submit"[^>]*disabled=""[^>]*>.*Save settings/);
 assert.doesNotMatch(render(WorkspaceControl,{mode:'workflowsettings',isHR:false}),/Save settings/);
 console.log('PASS searchable role-scoped links, preserved draft merge, conflict detection, numeric safety and initial save guards');
}finally{await vite.close()}
