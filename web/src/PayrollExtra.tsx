import {adjustmentFor,payrollMonthDays} from './payrollAdjustmentView';
import {PayslipRunTools,PayslipArchive,PayslipBranding} from './PayslipDocuments';
import {hrmFetch} from './apiTransport';
import {useRefreshData} from './useRefreshData';
import React,{useCallback,useEffect,useRef,useState} from 'react';
import {Calculator,ShieldCheck,Download,FileCheck2,AlertTriangle,Trash2,RotateCcw,ClipboardCheck,Search,History} from 'lucide-react';
import './payroll-extra.css';
import {pageUrl} from './pageRoutes';

type Item=Record<string,any>;
const API=(import.meta.env.VITE_API_URL||'').replace(/\/$/,'')+'/api';
async function api<T=any>(path:string,method='GET',body?:unknown):Promise<T>{
 const token=sessionStorage.getItem('sass_token');
 const res=await hrmFetch(API+path,{method,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`}:{})},...(body!==undefined?{body:JSON.stringify(body)}:{})});
 const response=await res.json().catch(()=>null);
 if(!res.ok)throw Error(typeof response?.detail==='string'?response.detail:`HTTP ${res.status}: Request failed`);
 return response as T;
}
const money=(amount:number,cur='INR')=>new Intl.NumberFormat('en-IN',{style:'currency',currency:cur,maximumFractionDigits:2}).format(amount||0);
const number=(x:any)=>Number(x||0);
const label=(s:string)=>s.replace(/_/g,' ').replace(/\b\w/g,c=>c.toUpperCase());
function Message({value,error=false}:{value:string;error?:boolean}){return value?<div className={`pay-msg ${error?'pay-error':'pay-good'}`} role="status">{value}</div>:null}
function DataGrid({items,keys}:{items:Item[];keys:string[]}){return <div className="pay-table" tabIndex={0} role="region" aria-label="Payroll records — scroll horizontally for all columns"><table><thead><tr>{keys.map(k=><th key={k}>{label(k)}</th>)}</tr></thead><tbody>{items.map((r,i)=><tr key={i}>{keys.map(k=><td key={k}>{typeof r[k]==='boolean'?(r[k]?'Yes':'No'):typeof r[k]==='number'&&['basic','hra','allowance','gross','net','employee_pf','employee_esi','income_tax_tds','deductions'].includes(k)?money(r[k],r.currency):String(r[k]??'—')}</td>)}</tr>)}</tbody></table>{!items.length&&<div className="pay-empty">No records yet.</div>}</div>}
type TaxCountry='IN'|'GB'|'US'|'AU'|'AE';
const taxCountries:Record<TaxCountry,{name:string;code:string;regimes:{value:string;label:string}[];subtitle:string;year:string}>={
 IN:{name:'India',code:'INR',year:'2026–27',regimes:[{value:'new',label:'New tax regime'},{value:'old',label:'Old tax regime (under 60)'}],subtitle:'Salary income · regular income tax (FY 2026–27)'},
 GB:{name:'United Kingdom',code:'GBP',year:'2026–27',regimes:[{value:'standard',label:'England, Wales & Northern Ireland'},{value:'scotland',label:'Scotland (employment income)'}],subtitle:'Personal Allowance and regional UK employment tax rates'},
 US:{name:'United States',code:'USD',year:'2026',regimes:[{value:'single',label:'Single federal filer'},{value:'married_joint',label:'Married filing jointly'},{value:'head_household',label:'Head of household'},{value:'married_separate',label:'Married filing separately'}],subtitle:'Federal ordinary income tax only · no state tax or payroll withholding'},
 AU:{name:'Australia',code:'AUD',year:'2026–27',regimes:[{value:'resident',label:'Full-year Australian resident'}],subtitle:'Full-year resident with tax-free threshold · Medicare levy excluded'},
 AE:{name:'United Arab Emirates',code:'AED',year:'2026',regimes:[{value:'salary',label:'Personal employment salary'}],subtitle:'UAE personal employment income tax only · foreign tax obligations excluded'}
};
function TaxRuleHistory({country}:{country:TaxCountry}){
 const [data,setData]=useState<Item|null>(null);
 const [error,setError]=useState('');const [message,setMessage]=useState('');const [loading,setLoading]=useState(false);const [saving,setSaving]=useState(false);
 const request=useRef(0);
 const refresh=useCallback(async()=>{
  const id=++request.current;setLoading(true);setError('');
  try{const r=await api<Item>(`/payroll-v2/tax-rule-history?country=${country}`);if(id===request.current)setData(r)}
  catch(e){if(id===request.current){setData(null);setError((e as Error).message)}}finally{if(id===request.current)setLoading(false)}
 },[country]);
 useEffect(()=>{setData(null);setMessage('');void refresh();return()=>{request.current++}},[refresh]);
 useRefreshData(refresh);
 async function record(){
  setSaving(true);setError('');setMessage('');
  try{const r=await api<Item>('/payroll-v2/tax-rule-history','POST',{country});setMessage(r.created?`Reference revision ${r.revision_number} recorded.`:`Revision ${r.revision_number} already matches the current reference.`);await refresh()}
  catch(e){setError((e as Error).message)}finally{setSaving(false)}
 }
 const current=data?.current?.country===country?data.current:null;
 return <section className="pay-card pay-tax-history"><div className="pay-tax-result-heading"><div><h2>Tax rule reference history · HR restricted</h2><p className="pay-hint">Record an immutable snapshot of the shipped fixed-year reference rules. This is not a legal approval or a change to payroll tax rates. No salary inputs are stored.</p></div></div>
 <div className="pay-actions"><button className="pay-secondary" onClick={refresh} disabled={loading||saving}>Refresh history</button><button className="pay-primary" onClick={record} disabled={loading||saving||!current}>{saving?'Recording…':'Record current rule reference'}</button></div>
 <Message value={error} error/><Message value={message}/>{loading&&<p role="status">Loading tax rule history…</p>}
 {current&&data&&<><p className="pay-hint">Reference: {current.ruleset_version} · Effective from {current.effective_from} · <a href={current.source_url} target="_blank" rel="noopener noreferrer">Official reference ↗</a></p>
 <details className="pay-details"><summary>View reference tax bands and assumptions</summary>{Object.entries(current.modes).map(([mode,raw])=>{const v=raw as Item;return <div key={mode}><h3>{taxCountries[country].regimes.find(r=>r.value===mode)?.label||mode}</h3><p className="pay-hint">Reference standard allowance: {money(v.reference_standard_allowance,current.currency)} (actual eligibility or taper may differ).</p><DataGrid items={v.bands.map((b:Item)=>({upper:b.upper===null?'No upper limit':money(b.upper,current.currency),rate:`${Number(b.rate)*100}%`}))} keys={['upper','rate']}/><ul>{v.limitations.map((l:string)=><li key={l}>{l}</li>)}</ul></div>})}</details>
 <div className="pay-table" tabIndex={0} role="region" aria-label="Recorded tax rule revisions"><table><thead><tr><th>Tax year</th><th>Revision</th><th>Effective from</th><th>Recorded by</th><th>Recorded at (UTC)</th><th>Reference version</th></tr></thead><tbody>{data.items.map((r:Item)=><tr key={r.id}><td>{r.tax_year}</td><td>{r.revision_number}</td><td>{r.effective_from}</td><td>{r.recorded_by}</td><td>{String(r.created_at)}</td><td title={r.engine_sha256}>{r.ruleset_version}</td></tr>)}</tbody></table>{!data.items.length&&<div className="pay-empty">No recorded references for this jurisdiction.</div>}</div><p className="pay-hint">Shows up to {data.limit} most recently recorded revisions. Earlier records are preserved.</p></>}
 </section>
}
export function TaxCalculator({isHR=false}:{isHR?:boolean}){
 const [country,setCountry]=useState<TaxCountry>('IN');
 const [regime,setRegime]=useState('new');
 const [payPeriod,setPayPeriod]=useState<'annual'|'monthly'>('annual');
 const [income,setIncome]=useState('');
 const [deductions,setDeductions]=useState('0');
 const [resident,setResident]=useState(true);
 const [result,setResult]=useState<Item|null>(null);
 const [comparison,setComparison]=useState<Item|null>(null);
 const calculationRequest=useRef(0);
 useEffect(()=>()=>{calculationRequest.current++},[]);
 const [error,setError]=useState('');
 const [busy,setBusy]=useState(false);
 const option=taxCountries[country];
 const deductionsAllowed=(country==='IN'&&regime==='old') || country==='AU' || country==='GB';
 const clearResult=()=>{calculationRequest.current++;setResult(null);setComparison(null);setError('');setBusy(false)};
 const switchCountry=(next:TaxCountry)=>{
  setCountry(next);setRegime(taxCountries[next].regimes[0].value);setIncome('');setDeductions('0');setResident(true);clearResult();
 };
 async function calculate(e:React.SyntheticEvent,compare=false){
  e.preventDefault();clearResult();const id=calculationRequest.current;
  const salary=Number(income);
  const annual=payPeriod==='monthly'?salary*12:salary;
  const other=deductionsAllowed?Number(deductions):0;
  if(!income.trim() || !Number.isFinite(annual) || annual<0 || annual>100000000 ||
     !Number.isFinite(other) || other<0 || other>annual){
   setError('Enter valid salary and deduction amounts. Deductions cannot exceed annual salary.');return;
  }
  setBusy(true);
  try{
   const r=await api<Item>(compare?'/payroll-v2/tax-compare':'/payroll-v2/tax-estimate','POST',{
    country,annual_gross:annual,deductions:other,regime,resident
   });
   if(id!==calculationRequest.current)return;
   if(compare)setComparison(r);else setResult(r);
  }catch(err){if(id===calculationRequest.current)setError((err as Error).message)}finally{if(id===calculationRequest.current)setBusy(false)}
 }
 function downloadEstimate(){
  if(!result)return;
  const fields:[string,string|number][]=[
   ['Country',taxCountries[result.country as TaxCountry]?.name||String(result.country)],
   ['Tax year',result.tax_year],['Regime',result.regime],['Currency',result.currency],
   ['Annual gross',result.annual_gross],['Taxable income',result.taxable_income],
   ['Standard allowance',result.standard_deduction],['Other deductions',result.other_deductions_used],
   ['Rebate',result.rebate],['Base income tax',result.base_tax],['Cess',result.cess],
   ['Estimated annual tax',result.estimated_annual_tax],['Estimated monthly tax',result.estimated_monthly_tax],
   ['Estimated annual salary less income tax',result.estimated_annual_net],
   ['Effective income tax rate (%)',result.effective_tax_rate_percent],
   ['Reference version',result.ruleset_version],['Sources',result.sources.join('; ')],['Limitations',result.limitations.join('; ')],
   ['Calculation type','Illustrative only — not payroll withholding or a tax return']
  ];
  const esc=(v:string|number)=>`"${String(v??'').replace(/"/g,'""')}"`;
  const csv='Field,Value\r\n'+fields.map(([key,val])=>`${esc(key)},${esc(val)}`).join('\r\n')+'\r\n';
  const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
  const anchor=document.createElement('a');anchor.href=url;anchor.download=`sass-hrm-tax-estimate-${result.country}-${result.tax_year}.csv`;document.body.appendChild(anchor);anchor.click();anchor.remove();
  window.setTimeout(()=>URL.revokeObjectURL(url),1000);
 }
 return <div className="pay-shell pay-tax-shell">
  <div className="pay-heading"><span className="pay-eyebrow">SASS HRM / COMPLIANCE WORKBENCH</span><h1><Calculator size={29}/> Country tax calculator</h1>
   <p>Compare illustrative 2026 salary income tax in five jurisdictions using country-specific tax bands. These estimates do not update payroll records or submit tax returns.</p>
  </div>
  <div className="pay-warning"><AlertTriangle size={20}/><span>Reference calculations only: exclude some credits, social contributions, exemptions and withholding rules. Consult local payroll specialists before paying employees or filing statutory returns.</span></div>
  <section className="pay-card pay-tax-card"><h2>Estimate income tax <span className="pay-period">{option.year}</span></h2>
   <p className="pay-hint">{option.subtitle}</p>
   <form className="pay-tax-form" onSubmit={e=>calculate(e)}>
    <div className="pay-tax-input-grid">
     <label className="pay-tax-control">Country or jurisdiction
      <select value={country} onChange={e=>switchCountry(e.target.value as TaxCountry)}>
       {(Object.keys(taxCountries) as TaxCountry[]).map(c=><option value={c} key={c}>{taxCountries[c].name} ({taxCountries[c].code})</option>)}
      </select>
     </label>
     <label className="pay-tax-control">{country==='GB'?'Region':country==='US'?'Federal filing status':'Tax status / regime'}
      <select value={regime} onChange={e=>{setRegime(e.target.value);if(country==='IN'&&e.target.value==='new')setDeductions('0');clearResult()}}>
       {option.regimes.map(r=><option value={r.value} key={r.value}>{r.label}</option>)}
      </select>
     </label>
     <label className="pay-tax-control">Salary input period
      <select value={payPeriod} onChange={e=>{setPayPeriod(e.target.value as 'monthly'|'annual');clearResult()}}>
       <option value="annual">Annual</option><option value="monthly">Monthly (×12)</option>
      </select>
     </label>
     <label className="pay-tax-control">{payPeriod==='annual'?'Annual':'Monthly'} salary ({option.code})
      <input type="number" min="0" step="0.01" max={payPeriod==='annual'?100000000:8333333.33} required value={income} onChange={e=>{setIncome(e.target.value);clearResult()}} placeholder="Enter salary"/>
     </label>
     <label className="pay-tax-control">Other eligible annual deductions ({option.code})
      <input type="number" min="0" max="100000000" step="0.01" required value={deductionsAllowed?deductions:'0'} disabled={!deductionsAllowed}
       onChange={e=>{setDeductions(e.target.value);clearResult()}}/>
      <small className="pay-tax-field-help">{deductionsAllowed?'Illustrative only; eligibility depends on local tax rules.':'Not used for this tax status.'}</small>
     </label>
    </div>
    <div className="pay-tax-form-footer">
     <div className="pay-tax-options">
      {country==='IN'&&<label className="pay-tax-resident"><input type="checkbox" checked={resident} onChange={e=>{setResident(e.target.checked);clearResult()}}/><span>Indian tax resident <small>Rebate eligibility, where applicable</small></span></label>}
     </div>
     <div className="pay-tax-buttons">
      <button className="pay-primary" disabled={busy} type="submit">{busy?'Calculating…':'Calculate income tax'}</button>
      {option.regimes.length>1&&<button type="button" className="pay-secondary" disabled={busy} onClick={e=>calculate(e,true)}>Compare {country==='US'?'filing scenarios':country==='GB'?'regions':'tax regimes'}</button>}
      <button type="button" className="pay-secondary" onClick={()=>{setIncome('');setDeductions('0');clearResult()}}>Clear values</button>
     </div>
    </div>
   </form>{country==='IN'&&<p className="pay-hint">To compare with eligible old-regime deductions, select the old regime, enter annual deductions, then choose Compare tax regimes. The new-regime scenario uses zero extra deductions.</p>}<Message error value={error}/>
  </section>
  {result&&<section className="pay-card" aria-live="polite">
   <div className="pay-tax-result-heading"><div><h2>Estimated income tax <span className="pay-period">{result.tax_year}</span></h2><p className="pay-hint">{option.name} · {option.regimes.find(x=>x.value===result.regime)?.label||result.regime}</p></div>
    <button className="pay-secondary" type="button" onClick={downloadEstimate}><Download size={16}/> Export estimate CSV</button>
   </div>
   <div className="pay-metrics">
    <div><span>Annual gross salary</span><strong>{money(result.annual_gross,result.currency)}</strong></div>
    <div><span>Taxable salary income</span><strong>{money(result.taxable_income,result.currency)}</strong></div>
    <div><span>Estimated annual income tax</span><strong>{money(result.estimated_annual_tax,result.currency)}</strong></div>
    <div><span>Illustrative monthly income tax</span><strong>{money(result.estimated_monthly_tax,result.currency)}</strong></div>
    <div><span>Annual salary less estimated income tax</span><strong>{money(result.estimated_annual_net,result.currency)}</strong></div>
    <div><span>Monthly salary less estimated income tax</span><strong>{money(result.estimated_monthly_net,result.currency)}</strong></div>
    <div><span>Effective income tax rate</span><strong>{Number(result.effective_tax_rate_percent).toFixed(2)}%</strong></div>
   </div>
   <h3>Calculation components</h3>
   <DataGrid items={[{
    standard_allowance:money(result.standard_deduction,result.currency),
    eligible_deductions:money(result.other_deductions_used,result.currency),
    rebate:money(result.rebate,result.currency),
    income_tax_after_rebate:money(result.base_tax,result.currency),
    cess:money(result.cess,result.currency)
   }]} keys={['standard_allowance','eligible_deductions','rebate','income_tax_after_rebate','cess']}/>
   {result.bracket_breakdown?.length>0&&<><h3>Progressive tax-band breakdown</h3>
    <div className="pay-table" tabIndex={0} role="region" aria-label="Payroll records — scroll horizontally for all columns"><table><thead><tr><th>Band starts</th><th>Band ends</th><th>Rate</th><th>Income in band</th><th>Tax before rebates</th></tr></thead>
     <tbody>{result.bracket_breakdown.map((b:Item,i:number)=><tr key={`${b.from}-${i}`}><td>{money(b.from,result.currency)}</td>
      <td>{money(b.to,result.currency)}</td><td>{b.rate_percent}%</td><td>{money(b.taxable_in_band,result.currency)}</td><td>{money(b.tax_in_band,result.currency)}</td></tr>)}</tbody>
    </table></div>
   </>}
   {country==='AE'&&<p className="pay-hint">The UAE does not levy federal personal income tax on employment salary. Taxes in another country may still apply.</p>}
   <h3>Limitations and verification</h3><ul>{result.limitations?.map((s:string)=><li key={s}>{s}</li>)}</ul>
   <p className="pay-hint">Official reference: {result.sources?.map((s:string)=><a href={s} target="_blank" rel="noopener noreferrer" key={s}>Tax authority guidance ↗</a>)}. Rule set: {result.ruleset_version}.</p>
  </section>}
  {comparison&&<section className="pay-card" aria-live="polite"><h2>Tax scenario comparison <span className="pay-period">{comparison.tax_year}</span></h2><p className="pay-hint">Annual gross: {money(comparison.annual_gross,comparison.currency)}. {comparison.note}</p>
   <div className="pay-table" role="region" aria-label="Tax scenario comparison" tabIndex={0}><table><thead><tr><th>Scenario</th><th>Eligible deductions used</th><th>Taxable income</th><th>Annual tax</th><th>Monthly tax</th><th>Annual salary less tax</th><th>Effective rate</th></tr></thead><tbody>{comparison.results.map((r:Item)=><tr key={r.regime}><td>{option.regimes.find(m=>m.value===r.regime)?.label||r.regime}</td><td>{money(r.other_deductions_used,r.currency)}</td><td>{money(r.taxable_income,r.currency)}</td><td>{money(r.estimated_annual_tax,r.currency)}</td><td>{money(r.estimated_monthly_tax,r.currency)}</td><td>{money(r.estimated_annual_net,r.currency)}</td><td>{Number(r.effective_tax_rate_percent).toFixed(2)}%</td></tr>)}</tbody></table></div>
   {comparison.results.map((r:Item)=><details className="pay-details" key={r.regime}><summary>{option.regimes.find(m=>m.value===r.regime)?.label||r.regime} — assumptions</summary><ul>{r.limitations.map((l:string)=><li key={l}>{l}</li>)}</ul><p className="pay-hint">Reference: {r.ruleset_version} · <a href={r.sources[0]} target="_blank" rel="noopener noreferrer">Official reference ↗</a></p></details>)}
  </section>}
  {isHR&&<TaxRuleHistory key={country} country={country}/>}
 </div>;
}

const fresh={expected_updated_at:'',employee_id:'',basic:'',hra:'',allowance:'',pf_enabled:false,esi_enabled:false,pf_cap:'15000',professional_tax:'0',other_deductions:'0',tax_regime:'new',tds_mode:'estimate',monthly_tds:'0'};
const currentPeriod=()=>{const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}`}
export function PayrollWorkbench({isHR}:{isHR:boolean}){
 const [archiveRevision,setArchiveRevision]=useState(0);const [runEmployee,setRunEmployee]=useState('');const activeRun=useRef<number|null>(null);
 const [packages,setPackages]=useState<Item[]>([]);const [people,setPeople]=useState<Item[]>([]);const [runs,setRuns]=useState<Item[]>([]);const [adjustments,setAdjustments]=useState<Item[]>([]);
 const [adjust,setAdjust]=useState<Item>(()=>adjustmentFor([], '',currentPeriod()));
 const [statements,setStatements]=useState<Item[]>([]);const [selected,setSelected]=useState<Item|null>(null);const [selection,setSelection]=useState('');
 const detailRequest=useRef(0);const readinessRequest=useRef(0);const refreshRequest=useRef(0);const [detailLoading,setDetailLoading]=useState(false);const [readinessLoading,setReadinessLoading]=useState(false);
 const [packageSearch,setPackageSearch]=useState('');const [adjustmentSearch,setAdjustmentSearch]=useState('');const [runStatus,setRunStatus]=useState('all');
 const [form,setForm]=useState<Item>(fresh);const [period,setPeriod]=useState(currentPeriod);const [busy,setBusy]=useState(false);const [message,setMessage]=useState('');const [error,setError]=useState('');
 const [packageToDelete,setPackageToDelete]=useState<Item|null>(null);const [packageDeleteReason,setPackageDeleteReason]=useState('');const [packageDeleteError,setPackageDeleteError]=useState('');const [packageDeleteMessage,setPackageDeleteMessage]=useState('');
 useEffect(()=>{if(packageToDelete){const panel=document.getElementById('payroll-package-delete-panel');panel?.scrollIntoView({block:'nearest'});panel?.querySelector('input')?.focus({preventScroll:true});}},[packageToDelete]);
 const [manualMode,setManualMode]=useState(false);
 const [requireAll,setRequireAll]=useState(true);
 const [preflight,setPreflight]=useState<Item|null>(null);const [preflightError,setPreflightError]=useState('');const [runHistory,setRunHistory]=useState<Item[]>([]);const [runHistoryError,setRunHistoryError]=useState('');const [runHistoryLoading,setRunHistoryLoading]=useState(false);
 const [runQuery,setRunQuery]=useState('');const [reviewNote,setReviewNote]=useState('');
 const [reviewChecks,setReviewChecks]=useState({roster:false,adjustments:false,statutory:false});
 const currentPreflight=preflight?.month===period&&preflight?.manual_only===manualMode&&preflight?.require_all===requireAll?preflight:null;
 const previewIssues=currentPreflight?.issues||[];
 const displayedPackages=packages.filter(p=>`${p.employee_name} ${p.code}`.toLowerCase().includes(packageSearch.trim().toLowerCase()));
 const displayedAdjustments=adjustments.filter(a=>a.month===period&&`${a.employee_name} ${packages.find(p=>p.employee_id===a.employee_id)?.code||''}`.toLowerCase().includes(adjustmentSearch.trim().toLowerCase()));
 const preparation=currentPreflight?.preparation;
 const selectedEvidence=preparation?.employees?.find((p:Item)=>Number(p.employee_id)===Number(adjust.employee_id));
 const adjustmentLocked=runs.some(r=>r.month===period&&r.status!=='Draft');
 const adjustmentSupported=period>='2026-04'&&period<='2027-03'&&!manualMode&&!runs.some(r=>r.month===period&&r.ruleset_version==='MANUAL-verified');
 const displayedRuns=runs.filter(r=>runStatus==='all'||r.status===runStatus);
 const readyToReview=Object.values(reviewChecks).every(Boolean)&&reviewNote.trim().length>=8;
 const esiReviewRequired=number(form.basic)+number(form.hra)+number(form.allowance)>21000;
 const markEsiPendingReview=()=>{
  setForm(x=>({...x,esi_enabled:false}));
  setError('');
  setMessage('ESI is now unchecked in this form, not yet saved. Verify coverage with your payroll specialist, then click Save salary package if suspension is appropriate.');
 };
 const refresh=useCallback(async()=>{
  const requestId=++refreshRequest.current;
  try{setError('');if(isHR){const results=await Promise.allSettled([api<Item[]>('/payroll-v2/salary-packages'),api<Item[]>('/payroll-v2/payslip-employees'),api<Item[]>('/payroll-v2/runs'),api<Item[]>('/payroll-v2/adjustments')]);if(requestId!==refreshRequest.current)return;const failures:string[]=[];const names=['Salary packages','Employee directory','Payroll runs','Monthly adjustments'];const setters=[setPackages,(records:Item[])=>setPeople(records.filter(person=>Number(person.active)===1)),setRuns,setAdjustments];results.forEach((result,index)=>{if(result.status==='fulfilled')setters[index](result.value);else failures.push(`${names[index]}: ${String(result.reason?.message||result.reason)}`)});setArchiveRevision(v=>v+1);if(failures.length)setError(`Some payroll data could not be refreshed. ${failures.join(' · ')}`)}
  else {const next=await api<Item[]>('/payroll-v2/my-statements');if(requestId===refreshRequest.current)setStatements(next);}
  }catch(e){if(requestId===refreshRequest.current)setError((e as Error).message)}
 },[isHR]);
 useEffect(()=>{void refresh();return()=>{refreshRequest.current++}},[refresh]);
 useRefreshData(refresh);
 const refreshPreflight=useCallback(async()=>{
  if(!isHR)return;
  const requestId=++readinessRequest.current;setReadinessLoading(true);setPreflight(null);setPreflightError('');
  try{const result=await api<Item>(`/payroll-v2/preflight?month=${encodeURIComponent(period)}&manual_only=${manualMode}&require_all=${requireAll}`);if(requestId===readinessRequest.current)setPreflight(result)}
  catch(e){if(requestId===readinessRequest.current){setPreflight(null);setPreflightError((e as Error).message)}}finally{if(requestId===readinessRequest.current)setReadinessLoading(false)}
 },[isHR,period,manualMode,requireAll]);
 useEffect(()=>{void refreshPreflight()},[refreshPreflight]);
 useRefreshData(refreshPreflight);
 const go=async(fn:()=>Promise<any>,success:string):Promise<boolean>=>{setBusy(true);setError('');setMessage('');try{await fn();setMessage(success);await refresh();await refreshPreflight();return true}catch(e){setError((e as Error).message);return false}finally{setBusy(false)}};
 const packageForm=(id:number,records:Item[])=>{const p=records.find(x=>Number(x.employee_id)===id);return p?{...Object.fromEntries(Object.keys(fresh).map(k=>[k,k==='employee_id'?id:['pf_enabled','esi_enabled'].includes(k)?!!p[k]:p[k]??(fresh as Item)[k]])),expected_updated_at:p.updated_at??''}:{...fresh,employee_id:id||''}};
 const loadPackage=(id:number)=>{setForm(packageForm(id,packages));setError('');};
 async function reloadPackage(){const id=Number(form.employee_id);if(!id)return;await go(async()=>{const latest=await api<Item[]>('/payroll-v2/salary-packages');setPackages(latest);setForm(packageForm(id,latest));},'Saved salary package reloaded. Unsaved edits were discarded.');}
 async function saveSalary(e:React.FormEvent){e.preventDefault();if(busy)return;const id=Number(form.employee_id);if(!id)return setError('Select an employee');
  const saved=await go(async()=>{const result=await api(`/payroll-v2/salary-packages/${id}`,'PUT',{employee_id:id,...Object.fromEntries(['basic','hra','allowance','pf_cap','professional_tax','other_deductions','monthly_tds'].map(k=>[k,number(form[k])])),pf_enabled:!!form.pf_enabled,esi_enabled:!!form.esi_enabled,tax_regime:form.tax_regime,tds_mode:form.tds_mode,expected_updated_at:form.expected_updated_at});setForm(current=>Number(current.employee_id)===id?{...current,expected_updated_at:result.updated_at}:current);},'Salary structure saved. Previously generated pay runs remain unchanged.');
  if(saved&&selected&&selected.run.status!=='Published')await runDetail(selected.run.id);
 }
 const selectAdjustment=(id:string,month:string)=>{setAdjust(adjustmentFor(adjustments,id,month));setError('');};
 async function reloadAdjustment(){
  const id=String(adjust.employee_id||'');const month=period;
  await go(async()=>{const latest=await api<Item[]>('/payroll-v2/adjustments');setAdjustments(latest);setAdjust(adjustmentFor(latest,id,month));},'Saved adjustment reloaded. Unsaved edits were discarded.');
 }
 async function saveAdjustment(e:React.FormEvent){e.preventDefault();const id=Number(adjust.employee_id);
  if(!id)return setError('Select employee for the adjustment');
  if(adjust.month!==period||!adjustmentSupported||adjustmentLocked)return setError('Choose an editable estimate-mode payroll month and reload the adjustment.');
  const payload={employee_id:id,month:period,...Object.fromEntries(['bonus','reimbursements','extra_deductions','days_worked','payable_days'].map(k=>[k,number(adjust[k])])),tds_override:adjust.tds_override===''?null:number(adjust.tds_override),notes:adjust.notes||'',expected_updated_at:adjust.expected_updated_at};
  const saved=await go(()=>api(`/payroll-v2/adjustments/${id}/${period}`,'PUT',payload),'One-off adjustment recorded. If a draft exists, recalculate it before review.');
  if(saved){setAdjust(adjustmentFor([], '',period));if(selected?.run.month===period&&selected.run.status!=='Published')await runDetail(selected.run.id);}
 }
 function editAdjustment(record:Item){
  setPeriod(record.month);setManualMode(false);
  setAdjust(adjustmentFor([record],record.employee_id,record.month));
  setMessage(`Editing adjustment for ${record.employee_name} / ${record.month}. Save before generating a draft.`);setError('');
 }
 async function confirmPackageDeletion(e:React.FormEvent){
  e.preventDefault();if(busy||!packageToDelete)return;
  const record=packageToDelete,reason=packageDeleteReason.trim();
  if(reason.length<8){setPackageDeleteError('Enter a reason with at least 8 characters.');return;}
  setBusy(true);setPackageDeleteError('');setPackageDeleteMessage('');setError('');setMessage('');
  try{
   const result=await api<Item>(`/payroll-v2/salary-packages/${record.employee_id}`,'DELETE',{confirm:'DELETE',reason,expected_updated_at:record.updated_at,preserve_adjustments:true});
   setPackages(current=>current.filter(p=>Number(p.employee_id)!==Number(record.employee_id)));
   if(Number(form.employee_id)===Number(record.employee_id))setForm(fresh);
   if(Number(adjust.employee_id)===Number(record.employee_id))setAdjust(adjustmentFor([], '',period));
   setPackageToDelete(null);setPackageDeleteReason('');
   setPackageDeleteMessage(`Salary package removed for ${record.employee_name}. ${result.retained_adjustments??0} monthly adjustment(s) retained. Existing payslips are unchanged.`);
   await refresh();await refreshPreflight();
   if(selected&&selected.run.status!=='Published')await runDetail(selected.run.id);
  }catch(err){setPackageDeleteError((err as Error).message)}finally{setBusy(false)}
 }
  async function deletePayrollItem(kind:'package'|'adjustment'|'run',record:Item){
  if(busy)return;
  if(kind==='package'){setPackageToDelete(record);setPackageDeleteReason('');setPackageDeleteError('');setPackageDeleteMessage('');return;}
  const name=kind==='adjustment'?`${record.employee_name} / ${record.month}`:`${record.month} (${record.status})`;
  if(kind==='run'&&record.status==='Published')return setError('Published payroll statements are protected and cannot be deleted.');
  // Bind confirmation to the exact snapshot (including edits), not only the run status.
  let runToken:string|undefined;
  if(kind==='run'){
   try{
    const detail=selected&&selected.run.id===record.id?selected:await api<Item>(`/payroll-v2/runs/${record.id}`);
    if(!detail?.run||detail.run.id!==record.id||detail.run.status!==record.status||
       typeof detail.review_token!=='string'||!detail.review_token){
     throw Error('Payroll run changed or could not be verified. Refresh and inspect it before deleting.');
    }
    runToken=detail.review_token;
   }
   catch(e){return setError((e as Error).message)}
  }
  const what=kind==='adjustment'?'monthly adjustment':'unpublished payroll run';
  const consequences=kind==='adjustment'?'Reviewed and published runs are protected. Recalculate any existing draft after removing the adjustment.':'All snapshot items in this unpublished payroll run will be removed. Salary packages and monthly adjustments will stay intact.';
  const reason=window.prompt(`DELETE ${what} for ${name}?\n${consequences}\n\nEnter a reason (at least 8 characters):`);
  if(reason===null)return;
  if(reason.trim().length<8)return setError('Deletion cancelled: enter a reason with at least 8 characters.');
  const confirm=window.prompt(`Final confirmation: type DELETE to permanently remove ${what} for ${name}.`);
  if(confirm!=='DELETE')return setError('Deletion cancelled: confirmation did not match DELETE.');
  const path=kind==='adjustment'?`/payroll-v2/adjustments/${record.employee_id}/${record.month}`:`/payroll-v2/runs/${record.id}`;
  const deleted=await go(()=>api(path,'DELETE',{confirm:'DELETE',reason:reason.trim(),...(kind!=='run'?{expected_updated_at:record.updated_at}:{expected_review_token:runToken})}),`${what} deleted successfully; payroll audit event recorded.`);
  if(!deleted)return;
  if(kind==='run'&&selection===String(record.id)){detailRequest.current++;activeRun.current=null;setSelected(null);setSelection('');setDetailLoading(false);}
  if(kind==='adjustment'&&Number(adjust.employee_id)===record.employee_id&&period===record.month)setAdjust(adjustmentFor([], '',period));
  if(kind!=='run'&&selected&&selected.run.status!=='Published')await runDetail(selected.run.id);
 }
 async function createMonthlyDraft(){
  if(busy||readinessLoading||!currentPreflight?.can_create_draft||!currentPreflight.preview_token)return;
  if(!requireAll&&currentPreflight.missing_salary_package_count>0&&!window.confirm(`${currentPreflight.missing_salary_package_count} active employee(s) have no salary package and will be excluded. Create this draft anyway?`))return;
  let createdId=0;
  const saved=await go(async()=>{const result=await api('/payroll-v2/runs','POST',{month:period,manual_only:manualMode,require_all:requireAll,expected_preview_token:currentPreflight.preview_token});createdId=result.id;},'Draft payroll created. Review the breakdown before publishing.');
  if(saved&&createdId){setRunStatus('all');await runDetail(createdId);document.getElementById("payroll-review-section")?.scrollIntoView({block:"start"});}
  else if(!saved)await refreshPreflight();
 }
  async function runDetail(id:number,employee=''){activeRun.current=id;setRunEmployee(employee);const requestId=++detailRequest.current;setSelection(String(id));setError('');setDetailLoading(true);setSelected(null);setRunHistory([]);setRunHistoryError('');setRunHistoryLoading(true);setReviewNote('');setReviewChecks({roster:false,adjustments:false,statutory:false});
  const historyRequest=api<Item[]>(`/payroll-v2/runs/${id}/history`).then(history=>{if(requestId===detailRequest.current)setRunHistory(history)}).catch(e=>{if(requestId===detailRequest.current)setRunHistoryError((e as Error).message)}).finally(()=>{if(requestId===detailRequest.current)setRunHistoryLoading(false)});
  try{const detail=await api<Item>(`/payroll-v2/runs/${id}`);if(requestId===detailRequest.current){setSelected(detail);setRunQuery('');}}
  catch(e){if(requestId===detailRequest.current)setError((e as Error).message)}finally{if(requestId===detailRequest.current)setDetailLoading(false)}
  await historyRequest;
 }
 async function transition(action:'review'|'publish'){if(!selected||busy||detailLoading)return;
  if(action==='review'&&!readyToReview)return setError('Complete all three review checks and enter a reason (8+ characters).');
  if(!window.confirm(action==='publish'?'Publish all payslips for this period to the employees? This cannot be undone. No payments will be sent.':'Confirm you have manually checked the payroll preview and want to mark it Reviewed?'))return;
  await go(()=>api(`/payroll-v2/runs/${selected.run.id}/transition`,'POST',{action,reviewed:true,note:action==='review'?reviewNote.trim():'Approved for release after prior review',checklist:action==='review'?reviewChecks:{},expected_review_token:selected.review_token}),`Pay run ${action==='review'?'reviewed':'published'} successfully.`);await runDetail(selected.run.id);
 }
 async function correctRun(action:'recalculate'|'reopen'){
  if(!selected)return;
  const id=selected.run.id;
  const word=action==='recalculate'?'RECALCULATE':'REOPEN';
  const plan=selected.recalculation_plan;
  if(action==='recalculate'&&!plan?.token)return setError('Recalculation preview unavailable. Reload the run after resolving salary input issues.');
  const conflicts:Item[]=action==='recalculate'?(plan.conflicts||[]):[];
  const reason=window.prompt(action==='recalculate'?`Update draft using current salary packages and adjustments. ${plan.preserved_count} unchanged manual correction(s) will be preserved. ${conflicts.length} conflicting correction(s) require separate confirmation. Enter the reason (at least 8 characters):`:'This will return the Reviewed run to Draft and remove its review status. Enter the reason (at least 8 characters):');
  if(reason===null)return;
  if(reason.trim().length<8)return setError('A correction reason with at least 8 characters is required.');
  if(window.prompt(`Type ${word} to confirm this payroll action.`)!==word)return setError('Confirmation did not match; no changes made.');
  if(conflicts.length&&window.prompt(`These manual corrections will be discarded, and the affected employees must be checked again:\n${conflicts.map(c=>`${c.code} · ${c.employee_name}: ${c.reason}`).join('\n')}\nType DISCARD CORRECTIONS to explicitly confirm.`)!=='DISCARD CORRECTIONS')return setError('Recalculation cancelled. All manual corrections are unchanged.');
  const result=await go(()=>api(`/payroll-v2/runs/${id}/${action}`,'POST',{confirm:word,reason:reason.trim(),expected_review_token:selected.review_token,...(action==='recalculate'?{expected_recalculation_token:plan.token,discard_conflicting_corrections:conflicts.length>0}:{})}),
   action==='reopen'?'Reviewed payroll reopened as Draft.':`Draft recalculated. ${plan.preserved_count} correction(s) preserved; ${conflicts.length} discarded. Inspect the new employee pay figures before review.`);
  if(result){setReviewNote('');setReviewChecks({roster:false,adjustments:false,statutory:false});await runDetail(id)}
 }
 async function downloadOwn(month:string){
  try{const token=sessionStorage.getItem('sass_token');const response=await hrmFetch(API+`/payroll-v2/my-statements/${month}/export.csv`,{headers:{Authorization:`Bearer ${token}`}});
   if(!response.ok)throw Error('Only a published personal statement can be downloaded');
   const url=URL.createObjectURL(await response.blob());const a=document.createElement('a');a.href=url;a.download=`sass-own-pay-statement-${month}.csv`;a.click();window.setTimeout(()=>URL.revokeObjectURL(url),1000);
  }catch(e){setError((e as Error).message)}
 }
 async function csv(){if(!selected)return;try{setError('');const token=sessionStorage.getItem('sass_token');const r=await hrmFetch(API+`/payroll-v2/runs/${selected.run.id}/export.csv`,{headers:{Authorization:`Bearer ${token}`}});if(!r.ok)throw Error('Export failed');const b=await r.blob();const u=URL.createObjectURL(b);const a=document.createElement('a');a.href=u;a.download=`sass-payroll-${selected.run.month}.csv`;document.body.appendChild(a);try{a.click()}finally{a.remove();setTimeout(()=>URL.revokeObjectURL(u),30000)}}catch(e){setError((e as Error).message)}}
 const jump=(id:string)=>document.getElementById(id)?.scrollIntoView({block:"start",behavior:"auto"});
 const openRun=(id:number,employee="")=>{void runDetail(id,employee);jump("payroll-review-section")};
 return <div className="pay-shell pay-workbench"><div className="pay-heading"><span className="pay-eyebrow">SASS HRM / FINANCE OPERATIONS</span><h1><ShieldCheck size={29}/> Payroll processing workbench</h1><p>India salary structures, estimated PF/ESI/TDS, immutable monthly snapshots, draft review and employee payslip publication.</p></div>
 <div className="pay-warning"><AlertTriangle size={20}/> Development payroll simulation only. Local eligibility, exemptions, state professional tax, tax declarations, PF/EPS splits and compliance filings require qualified payroll review. No payment integration exists.</div>
 <Message value={message}/><Message error value={error}/>
 {isHR&&<nav className="pay-jump-nav" aria-label="Payroll workbench sections">{[["payroll-preparation-section","Preparation"],["payroll-salary-section","Salary structures"],["payroll-packages-section","Configured packages"],["payroll-adjustment-section","Monthly adjustments"],["payroll-snapshot-section","Monthly snapshot"],["payroll-review-section","Review & publish"],["payroll-archive-section","Payslip archive"],["payroll-branding-section","Logo settings"]].map(([id,title])=><a key={id} href={`#${id}`}>{title}</a>)}</nav>}

 {!isHR?<section className="pay-card"><h2>My published salary statements</h2><p className="pay-hint">Only your own published payroll workbench payslips are visible here.</p><DataGrid items={statements} keys={['month','currency','gross','employee_pf','employee_esi','income_tax_tds','deductions','net']}/>{statements.map(s=><details className="pay-details" key={s.month}><summary>{s.month} · Detailed pay statement (simulated)</summary><button className="pay-secondary pay-download-own" type="button" onClick={()=>downloadOwn(s.month)}><Download size={15}/> Download my statement CSV</button><div className="pay-statement"><div className="pay-statement-head"><strong>SASS INNOVATIONS ENTERPRISE · PAY STATEMENT</strong><span>{s.month} / {s.currency}</span></div><p><strong>{s.employee_name}</strong> · {s.code}</p><div className="pay-slip-rows">{[
 ['Basic salary (configured)',s.salary_components?.basic],['HRA (configured)',s.salary_components?.hra],['Allowance (configured)',s.salary_components?.allowance],
 ['Gross earned pay',s.gross],['Reimbursements',s.reimbursements],['Provident fund (employee)',s.employee_pf],
 ['ESI (employee)',s.employee_esi],['Professional tax',s.professional_tax],['Estimated TDS',s.income_tax_tds],
 ['Other deductions',s.other_deductions],['Total deductions',s.deductions],['Net simulated pay',s.net]
 ].map(([label,value])=><div key={label as string}><span>{label}</span><strong>{money(Number(value),s.currency)}</strong></div>)}</div><p className="pay-hint">This statement is a simulated estimate and does not prove payment, tax withholding or statutory compliance. Contact HR for an official payslip.</p></div></details>)}</section>:<>
 <section className="pay-card" aria-label="Payroll readiness and exceptions" id="payroll-preparation-section"><div className="pay-section-header"><div><h2><ClipboardCheck size={20}/> Payroll preparation controls <span className="pay-period">{period}</span></h2><p className="pay-hint">Check exclusions, adjustments and sample calculation before creating a draft. These are reference estimates, not a statutory sign-off.</p></div><button type="button" className="pay-secondary" onClick={()=>void refreshPreflight()}>Recheck readiness</button></div>
 <div className="pay-inline"><label>Preparation month<input type="month" min="1900-01" max="9999-12" disabled={busy} value={period} onChange={e=>{const next=e.target.value;setPeriod(next);selectAdjustment(String(adjust.employee_id),next);if(next<'2026-04'||next>'2027-03')setManualMode(true)}}/></label><a className="pay-secondary" href={pageUrl('compensationsettings')}>Compensation settings ↗</a><a className="pay-secondary" href="#payroll-snapshot-section">Create monthly payroll snapshot ↓</a></div>
 {readinessLoading?<p role="status">Checking payroll readiness…</p>:currentPreflight?<><div className="pay-metrics"><div><span>Active employees</span><strong>{currentPreflight.active_employee_count}</strong></div><div><span>Configured salary packages</span><strong>{currentPreflight.configured_employee_count}</strong></div><div><span>Missing packages</span><strong>{currentPreflight.missing_salary_package_count}</strong></div><div><span>Monthly adjustments</span><strong>{currentPreflight.adjustment_count}</strong></div><div><span>{manualMode?'Placeholder net total (verify each employee)':'Preview net total (not final)'}</span><strong>{money(currentPreflight.totals?.net)}</strong></div></div>
 <p className="pay-hint">Draft readiness: <strong>{currentPreflight.can_create_draft?'Ready to create':'Not ready or period already has a run'}</strong> · Payslip publishing {currentPreflight.publication_enabled?'configured':'disabled until finance verification'}.</p>
 {preparation&&<><h3>Connected monthly source records · {period}</h3><p className="pay-hint">Active employees only. Configured monthly review cutoff: day {preparation.review_cutoff_day} (guidance). Attendance records and approved leave, timesheets and expense claims are review evidence, not automatic payable days or reimbursements.</p><div className="pay-metrics">{[['Attendance records',preparation.totals.attendance_records],['Pending attendance corrections',preparation.totals.pending_corrections],['Pending leave requests',preparation.totals.pending_leave],['Open timesheets',preparation.totals.open_timesheets],['Pending expense claims',preparation.totals.pending_expenses],['Approved expense claims',preparation.totals.approved_expenses]].map(([title,value])=><div key={title}><span>{title}</span><strong>{value}</strong></div>)}</div><div className="pay-actions">{[['Attendance','attendance'],['Attendance corrections','corrections'],['Leave management','leave'],['Timesheets','timesheets'],['Expenses','expenses']].map(([label,key])=><a className="pay-secondary" key={key} href={pageUrl(key)}>{label} ↗</a>)}</div><details className="pay-details"><summary>Employee-by-employee preparation · {preparation.employees.length} active employees</summary><div className="pay-table" tabIndex={0} role="region" aria-label="Payroll records — scroll horizontally for all columns"><table><thead><tr>{['Employee','Salary package','Adjustment','Present records','Corrections pending / approved','Leave pending / approved','Timesheets open / approved','Expenses pending / approved','Actions'].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{preparation.employees.map((p:Item)=><tr key={p.employee_id}><td>{p.code} · {p.employee_name}</td><td>{p.configured?'Configured':'Missing'}</td><td>{p.saved_adjustment?'Saved':'None'}</td><td>{p.present_records}</td><td>{p.pending_corrections} / {p.approved_corrections}</td><td>{p.pending_leave} / {p.approved_leave}</td><td>{p.open_timesheets} / {p.approved_timesheets}</td><td>{p.pending_expenses} / {p.approved_expenses}</td><td><button type="button" className="pay-secondary" disabled={busy} onClick={()=>{loadPackage(p.employee_id);document.getElementById('payroll-salary-section')?.scrollIntoView({block:'start'})}}>Salary</button> <button type="button" className="pay-secondary" disabled={busy||!p.configured||!adjustmentSupported||adjustmentLocked} onClick={()=>{selectAdjustment(String(p.employee_id),period);document.getElementById('payroll-adjustment-section')?.scrollIntoView({block:'start'})}}>Adjustment</button></td></tr>)}</tbody></table></div></details></>}
 {previewIssues.length>0?<ul className="pay-preflight-list">{previewIssues.slice(0,25).map((issue:Item,i:number)=><li key={`${issue.code}-${i}`} className={`pay-preflight-${issue.level}`}><strong>{String(issue.level).toUpperCase()}</strong> {issue.message}{issue.employee_codes?.length?' · '+issue.employee_codes.join(', '):''}</li>)}{previewIssues.length>25&&<li>Additional issues not displayed. Check salary packages before proceeding.</li>}</ul>:<p className="pay-hint">No readiness issues found in this reference calculation.</p>}</>:<p className="pay-hint">The readiness preview is unavailable. Check the backend connection and period before generating payroll.</p>}
 </section>
 <section className="pay-card" id="payroll-salary-section"><h2>1 · Salary structures <span className="pay-period">HR restricted</span></h2><p className="pay-hint">Enter monthly pay. PF and ESI apply only after eligibility verification; professional tax is a manually approved state-specific amount.</p><form onSubmit={saveSalary} className="pay-fields">
  <label>Employee<select required disabled={busy} value={form.employee_id} onChange={e=>loadPackage(Number(e.target.value))}><option value="">Select employee</option>{people.map(p=><option key={p.id} value={p.id}>{p.name} · {p.code}</option>)}</select></label>
  {(['basic','hra','allowance','professional_tax','other_deductions','pf_cap'] as const).map(k=><label key={k}>{label(k)} (INR)<input type="number" required min="0" step="0.01" value={form[k]} onChange={e=>setForm(x=>({...x,[k]:e.target.value}))}/></label>)}
  <label>Income tax regime<select value={form.tax_regime} onChange={e=>setForm(x=>({...x,tax_regime:e.target.value}))}><option value="new">New tax regime</option><option value="old">Old tax regime</option></select></label>
  <label>TDS method<select value={form.tds_mode} onChange={e=>setForm(x=>({...x,tds_mode:e.target.value}))}><option value="estimate">Estimated from annual fixed salary</option><option value="manual">Manually reviewed monthly TDS</option></select></label>
  {form.tds_mode==='manual'&&<label>Manual monthly TDS (INR)<input type="number" min="0" required step="0.01" value={form.monthly_tds} onChange={e=>setForm(x=>({...x,monthly_tds:e.target.value}))}/></label>}
  <label className="pay-check"><input type="checkbox" checked={!!form.pf_enabled} onChange={e=>setForm(x=>({...x,pf_enabled:e.target.checked}))}/> PF eligible / apply example 12% employee rate</label>
  <label className="pay-check"><input type="checkbox" checked={!!form.esi_enabled} onChange={e=>setForm(x=>({...x,esi_enabled:e.target.checked}))}/> ESI eligible / apply example 0.75% employee rate</label>
  {esiReviewRequired&&<div className="pay-esi-review" role="status">
   <strong>ESI eligibility review required · wages above ₹21,000</strong>
   <span>Do not assume ESI coverage has ended: existing insured employees may remain covered through the contribution period, and a ₹25,000 threshold can apply to persons with disabilities. Consult a qualified payroll specialist before changing deductions.</span>
   {form.esi_enabled?<button type="button" className="pay-secondary" disabled={busy} onClick={markEsiPendingReview}>Turn ESI off pending assessment (form only)</button>:<span>ESI is unchecked in this form. Save the salary package only after confirming the correct treatment for this employee.</span>}
  </div>}
  <button type="submit" className="pay-primary" disabled={busy||!form.employee_id}>Save salary package</button><button type="button" className="pay-secondary" disabled={busy||!form.employee_id} onClick={()=>void reloadPackage()}>Reload saved salary package</button></form>
  <h3 id="payroll-packages-section">Configured salary packages</h3><label className="pay-filter"><Search size={17}/><input type="search" placeholder="Search salary packages by employee name or code" value={packageSearch} onChange={e=>setPackageSearch(e.target.value)}/></label><p className="pay-hint">Showing {displayedPackages.length} of {packages.length} salary packages.</p><p className="pay-hint">Delete removes only the current salary package. Monthly adjustments and historical payroll snapshots are retained. If you recreate the package, review the retained adjustments before generating payroll.</p>
  {packageDeleteMessage&&<div className="pay-msg pay-good" role="status">{packageDeleteMessage}</div>}
  {packageToDelete&&<form id="payroll-package-delete-panel" className="pay-review-panel" aria-label="Confirm salary package deletion" onSubmit={confirmPackageDeletion}>
   <h3>Delete salary package · {packageToDelete.employee_name} ({packageToDelete.code})</h3>
   <p className="pay-hint">Only the current salary package is removed. All monthly adjustments, employee records and saved payslips are retained. New payroll runs will require a new package or an explicitly permitted exclusion. Review retained adjustments before recreating the package.</p>
   <div className="pay-fields"><label>Deletion reason<input required minLength={8} maxLength={300} value={packageDeleteReason} onChange={e=>setPackageDeleteReason(e.target.value)} disabled={busy}/></label></div>
   {packageDeleteError&&<div className="pay-msg pay-error" role="alert">{packageDeleteError} If the package changed, cancel, refresh the salary package list and try again.</div>}
   <div className="pay-row-actions"><button type="submit" className="pay-danger" disabled={busy||packageDeleteReason.trim().length<8}><Trash2 size={15}/> {busy?'Please wait…':'Confirm delete salary package'}</button><button type="button" className="pay-secondary" disabled={busy} onClick={()=>{setPackageToDelete(null);setPackageDeleteError('');setPackageDeleteReason('')}}>Cancel</button></div>
  </form>}
  <div className="pay-table" tabIndex={0} role="region" aria-label="Payroll records — scroll horizontally for all columns"><table><thead><tr>{['employee_name','basic','hra','allowance','tax_regime','tds_mode','pf_enabled','esi_enabled'].map(k=><th key={k}>{label(k)}</th>)}<th>Actions</th></tr></thead><tbody>{displayedPackages.map(p=><tr key={p.employee_id}>{['employee_name','basic','hra','allowance','tax_regime','tds_mode','pf_enabled','esi_enabled'].map(k=><td key={k}>{['basic','hra','allowance'].includes(k)?money(p[k]):String(p[k]??'—')}</td>)}<td><button type="button" className="pay-secondary" disabled={busy||Number(p.active)!==1} onClick={()=>{loadPackage(p.employee_id);setMessage(`Editing salary package for ${p.employee_name}. Save to apply changes.`);jump("payroll-salary-section")}}>Edit</button> <button type="button" className="pay-danger" disabled={busy} onClick={()=>deletePayrollItem('package',p)} aria-label={`Delete salary package for ${p.employee_name}`}><Trash2 size={15}/> Delete</button></td></tr>)}</tbody></table>{!displayedPackages.length&&<div className="pay-empty">{packages.length?'No matching salary packages.':'No salary packages yet.'}</div>}</div></section>
 <section className="pay-card" id="payroll-adjustment-section"><h2>2 · Monthly adjustments &amp; attendance corrections <span className="pay-period">{period||"Choose month"}</span></h2><p className="pay-hint">Bonuses, expense reimbursements, pay-day proration and manual withholding overrides for an employee in the selected month. If a Draft exists, save changes and then click Recalculate draft before review.</p>
  <p className="pay-hint">Changing employee or month loads that specific saved adjustment, or a blank form. Unsaved changes are discarded. Manual-only payroll uses the individual draft payslip editor instead.</p>
  {!adjustmentSupported&&<p className="pay-warning">Monthly adjustments are available for the configured estimate period only. Use individual verified draft payslips in manual-only mode.</p>}{adjustmentLocked&&<p className="pay-warning">This payroll is reviewed or published. Adjustment editing is locked.</p>}
  <form className="pay-fields" onSubmit={saveAdjustment}><label>Adjustment month<input type="month" required min="2026-04" max="2027-03" disabled={busy} value={period} onChange={e=>{setPeriod(e.target.value);selectAdjustment(String(adjust.employee_id),e.target.value)}}/></label><label>Employee<select required disabled={busy} value={adjust.employee_id} onChange={e=>selectAdjustment(e.target.value,period)}><option value="">Select employee</option>{packages.filter(p=>Number(p.active)===1).map(p=><option key={p.employee_id} value={p.employee_id}>{p.code} · {p.employee_name}</option>)}</select></label>
  {(['bonus','reimbursements','extra_deductions','days_worked','payable_days'] as const).map(k=><label key={k}>{label(k)}<input type="number" required min={k==='payable_days'?1:0} max={k==='days_worked'||k==='payable_days'?payrollMonthDays(period):10000000} step={k.includes('days')?1:'0.01'} value={adjust[k]} onChange={e=>setAdjust(x=>({...x,[k]:e.target.value}))}/></label>)}
  <label>Manual TDS override (blank = use package)<input type="number" min="0" step="0.01" value={adjust.tds_override} onChange={e=>setAdjust(x=>({...x,tds_override:e.target.value}))}/></label><label>Adjustment reason<input maxLength={300} value={adjust.notes} onChange={e=>setAdjust(x=>({...x,notes:e.target.value}))}/></label>
  <button type="submit" className="pay-primary" disabled={busy||!adjust.employee_id||!adjustmentSupported||adjustmentLocked}>Save period adjustment</button><button type="button" className="pay-secondary" disabled={busy||!adjust.employee_id} onClick={()=>void reloadAdjustment()}>Reload saved adjustment</button></form>
  {selectedEvidence&&<div className="pay-review-panel"><h3>Source evidence · {selectedEvidence.employee_name}</h3><p className="pay-hint">{selectedEvidence.present_records} present attendance records · {selectedEvidence.pending_corrections} pending / {selectedEvidence.approved_corrections} approved attendance corrections · {selectedEvidence.approved_leave} approved leave requests · {selectedEvidence.approved_expenses} approved expense claims. Verify working days and amounts independently before saving; missing attendance is not presumed absent.</p></div>}
  <label className="pay-filter"><Search size={17}/><input type="search" placeholder="Search this month by employee name or code" value={adjustmentSearch} onChange={e=>setAdjustmentSearch(e.target.value)}/></label>
  <div className="pay-table" tabIndex={0} role="region" aria-label="Payroll records — scroll horizontally for all columns"><table><thead><tr>{['employee_name','month','bonus','reimbursements','extra_deductions','days_worked','payable_days','tds_override'].map(k=><th key={k}>{label(k)}</th>)}<th>Actions</th></tr></thead><tbody>{displayedAdjustments.map(a=><tr key={a.id}>{['employee_name','month','bonus','reimbursements','extra_deductions','days_worked','payable_days','tds_override'].map(k=><td key={k}>{String(a[k]??'—')}</td>)}<td><div className="pay-row-actions"><button type="button" className="pay-secondary" disabled={busy||!packages.some(p=>p.employee_id===a.employee_id&&Number(p.active)===1)||runs.some(r=>r.month===a.month&&r.status!=='Draft')} onClick={()=>{editAdjustment(a);jump("payroll-adjustment-section")}}>Edit</button><button type="button" className="pay-danger" disabled={busy||runs.some(r=>r.month===a.month&&r.status!=='Draft')} title={runs.some(r=>r.month===a.month&&r.status!=='Draft')?'Reopen the reviewed pay run before changing adjustments; published runs are immutable.':'Remove adjustment'} onClick={()=>deletePayrollItem('adjustment',a)}><Trash2 size={15}/> Delete</button></div></td></tr>)}</tbody></table>{!displayedAdjustments.length&&<div className="pay-empty">No matching adjustments for the selected month.</div>}</div></section>
  <section className="pay-card" id="payroll-snapshot-section"><h2>3 · Create monthly payroll snapshot</h2><p className="pay-hint">Automatic estimates support April 2026 through March 2027. Manual-only payroll supports other years; every employee must be individually verified before review. Each period can be created once. No silent salary changes to historical runs.</p><div className="pay-inline"><label>Payroll month<input type="month" min={manualMode?"1900-01":"2026-04"} max={manualMode?"9999-12":"2027-03"} disabled={busy} value={period} onChange={e=>{const next=e.target.value;setPeriod(next);selectAdjustment(String(adjust.employee_id),next)}}/></label><label className="pay-check"><input type="checkbox" checked={manualMode} onChange={e=>setManualMode(e.target.checked)}/> Manual-only payroll (verified amounts)</label><label className="pay-check"><input type="checkbox" checked={requireAll} onChange={e=>setRequireAll(e.target.checked)}/> Require salary packages for all active employees</label><button className="pay-primary" disabled={busy||readinessLoading||!currentPreflight?.can_create_draft||!currentPreflight.preview_token} onClick={()=>void createMonthlyDraft()}>Create draft</button><button type="button" className="pay-secondary" disabled={busy||readinessLoading} onClick={()=>void refreshPreflight()}>Refresh snapshot preview</button></div>
  {preflightError&&<p role="alert" className="pay-error">Readiness check failed: {preflightError}</p>}
  {currentPreflight&&<div className="pay-review-panel"><h3>Snapshot preview · {period}</h3><div className="pay-metrics">{[['Employees included',currentPreflight.calculated_employee_count],['Employees without packages',currentPreflight.missing_salary_package_count],['Gross earnings (before reimbursements)',money(currentPreflight.totals?.gross)],['Deductions',money(currentPreflight.totals?.deductions)],['Net pay preview',money(currentPreflight.totals?.net)]].map(([name,value])=><div key={name}><span>{name}</span><strong>{value}</strong></div>)}</div>{currentPreflight.existing_run&&<p className="pay-hint">A {currentPreflight.existing_run.status} snapshot already exists. <button type="button" className="pay-secondary" disabled={busy||detailLoading} onClick={()=>openRun(currentPreflight.existing_run.id)}>Open existing snapshot</button></p>}</div>}
  <label>Payroll run status<select value={runStatus} onChange={e=>setRunStatus(e.target.value)}>{['all','Draft','Reviewed','Published'].map(v=><option key={v} value={v}>{v==='all'?'All statuses':v}</option>)}</select></label><div className="pay-table" tabIndex={0} role="region" aria-label="Payroll records — scroll horizontally for all columns"><table><thead><tr><th>Month</th><th>Status</th><th>Employees</th><th>Actions</th></tr></thead><tbody>{displayedRuns.map(r=><tr key={r.id}><td>{r.month}</td><td>{r.status}</td><td>{r.employee_count}</td><td><div className="pay-row-actions"><button type="button" className="pay-secondary" disabled={busy} onClick={()=>openRun(r.id)}>Inspect run</button>{r.status!=='Published'&&<button type="button" className="pay-danger" disabled={busy} onClick={()=>deletePayrollItem('run',r)} aria-label={`Delete ${r.status} payroll run for ${r.month}`}><Trash2 size={15}/> Delete</button>}</div></td></tr>)}</tbody></table>{!displayedRuns.length&&<div className="pay-empty">{runs.length?'No runs match this status.':'No runs created yet.'}</div>}</div></section>
 <div id="payroll-review-section" className="pay-review-anchor">{detailLoading&&<p role="status" className="pay-review-panel">Loading selected payroll run…</p>}{!selected&&!detailLoading&&<section className="pay-card"><h2>4 · Review payslips</h2><p className="pay-hint">Create a draft or inspect an existing monthly snapshot to review and download employee payslips.</p><a className="pay-secondary" href="#payroll-snapshot-section">Go to monthly snapshots</a></section>}
 {selected&&<section className="pay-card"><h2>4 · Review payslips <span className="pay-period">{selected.run.month} · {selected.run.status}</span></h2><div className="pay-metrics"><div><span>Total earnings (incl. reimbursements)</span><strong>{money((selected.items||[]).reduce((c:number,i:Item)=>c+Math.round((Number(i.gross||0)+Number(i.reimbursements||0))*100),0)/100)}</strong></div><div><span>Deductions</span><strong>{money(selected.totals?.deductions)}</strong></div><div><span>Net pay</span><strong>{money(selected.totals?.net)}</strong></div><div><span>Employer cost estimate</span><strong>{money(selected.totals?.employer_total_estimate)}</strong></div></div>
  {selected.manual_pending_count>0&&<div className="pay-warning" role="status">{selected.manual_pending_count} employee(s) still require verified manual salary entry before review.</div>}
  {selected.coverage_blocker&&<div className="pay-warning" role="alert">{selected.coverage_blocker}</div>}
  {selected.draft_out_of_date&&<div className="pay-warning" role="alert"><AlertTriangle size={18}/> Payroll inputs have changed since this snapshot. Reopen if reviewed, then recalculate before review or publication.</div>}
  {selected.run.status==='Draft'&&selected.recalculation_plan&&<div className="pay-review-panel"><h3>Recalculation impact</h3><p className="pay-hint">{selected.recalculation_plan.preserved_count} unchanged manual correction(s) will be kept. {selected.recalculation_plan.conflicts.length} correction(s) conflict with current source records.</p>{selected.recalculation_plan.conflicts.length>0&&<div className="pay-warning" role="alert"><div><strong>Explicit confirmation required before discarding these corrections</strong><ul>{selected.recalculation_plan.conflicts.map((c:Item)=><li key={c.employee_id}>{c.code} · {c.employee_name}: {c.reason}</li>)}</ul></div></div>}</div>}
  <div className="pay-toolbar"><label className="pay-filter"><Search size={17}/><input type="search" placeholder="Find employee code or name in this run" value={runQuery} onChange={e=>setRunQuery(e.target.value)}/></label><span className="pay-hint">{(selected.items||[]).length} employees in snapshot</span></div>
  <DataGrid items={(selected.items||[]).filter((i:Item)=>`${i.code} ${i.employee_name}`.toLowerCase().includes(runQuery.toLowerCase().trim()))} keys={['code','employee_name','gross','employee_pf','employee_esi','professional_tax','income_tax_tds','deductions','net']}/>
  <PayslipRunTools run={selected.run} items={selected.items||[]} initialEmployee={runEmployee} onSaved={employee=>{setArchiveRevision(v=>v+1);if(activeRun.current===selected.run.id){setReviewChecks({roster:false,adjustments:false,statutory:false});setReviewNote('');void runDetail(selected.run.id,employee)}}}/>
  {selected.comparison_period&&<details className="pay-details" open={selected.flagged_variance_count>0}><summary>Net pay variance against published {selected.comparison_period} · {selected.flagged_variance_count} flagged</summary><p className="pay-hint">Flagged when change exceeds both 20% and ₹1,000; newly included employees are flagged. Investigate before review.</p><DataGrid items={selected.variance||[]} keys={['code','employee_name','prior_net','current_net','difference','change_percent','reason']}/></details>}
  {selected.run.status==='Draft'&&<section className="pay-review-panel"><h3>HR review checklist</h3><p className="pay-hint">Complete every check and record a reason before marking the payroll run Reviewed.</p>
   {([['roster','Employee roster and excluded employees checked'],['adjustments','Attendance, leave and monthly adjustments checked'],['statutory','PF, ESI, professional tax and TDS reviewed by qualified payroll staff']] as const).map(([k,v])=><label className="pay-review-check" key={k}><input type="checkbox" checked={reviewChecks[k]} onChange={e=>setReviewChecks(old=>({...old,[k]:e.target.checked}))}/>{v}</label>)}
   <label className="pay-review-note">Review note / evidence<input maxLength={500} value={reviewNote} onChange={e=>setReviewNote(e.target.value)} placeholder="Reason and key checks (minimum 8 characters)"/></label>
  </section>}

  <div className="pay-actions"><button type="button" className="pay-secondary" disabled={busy||detailLoading} onClick={()=>void runDetail(selected.run.id,runEmployee)}><RotateCcw size={15}/> Reload payroll run</button><button className="pay-secondary" onClick={csv}><Download size={15}/> Export CSV</button>{selected.run.status==='Draft'&&<button className="pay-secondary" disabled={busy||!!selected.coverage_blocker||!selected.recalculation_plan?.token} onClick={()=>correctRun('recalculate')}><RotateCcw size={15}/> Recalculate draft</button>}{selected.run.status==='Reviewed'&&<button className="pay-secondary" disabled={busy} onClick={()=>correctRun('reopen')}><RotateCcw size={15}/> Reopen for corrections</button>}{selected.run.status==='Draft'&&<button disabled={busy||!readyToReview||!!selected.coverage_blocker||!!selected.draft_out_of_date||selected.manual_pending_count>0} className="pay-primary" onClick={()=>transition('review')}><FileCheck2 size={16}/> Mark reviewed</button>}{selected.run.status==='Reviewed'&&<button disabled={busy||!!selected.publication_blockers?.length||!!selected.draft_out_of_date} className="pay-primary" onClick={()=>transition('publish')}>Publish employee statements</button>}</div>
  {selected.run.status==='Reviewed'&&selected.publication_blockers?.length>0&&<div role="status" className="pay-warning"><div><strong>Publication requirements</strong><ul>{selected.publication_blockers.map((reason:string)=><li key={reason}>{reason}</li>)}</ul></div></div>}
  <p className="pay-hint">{selected.run.status==='Published'?'Published statements are visible to each employee.':'Draft and reviewed statements are only visible to HR.'} Publishing does not transfer money or file government returns.</p>
  <details className="pay-details"><summary><History size={16}/> Payroll run review and correction history</summary>{runHistoryLoading&&<p role="status">Loading history…</p>}{runHistoryError&&<div className="pay-warning" role="alert">History could not be loaded: {runHistoryError}. <button type="button" className="pay-secondary" disabled={busy} onClick={()=>void runDetail(selected.run.id,runEmployee)}>Reload run and history</button></div>}<div className="pay-table" tabIndex={0} role="region" aria-label="Payroll records — scroll horizontally for all columns"><table><thead><tr><th>Time (UTC)</th><th>Action</th><th>HR actor</th><th>Recorded note</th></tr></thead><tbody>{runHistory.map(row=><tr key={row.id}><td>{row.created_at}</td><td>{row.action}</td><td>{row.actor_name||row.actor_id}</td><td className="pay-note-cell">{row.note||'—'}</td></tr>)}</tbody></table>{!runHistory.length&&!runHistoryLoading&&!runHistoryError&&<div className="pay-empty">No history entries are available for this run.</div>}</div></details></section>}
 </div>
 </>}
 <PayslipArchive refreshKey={String(archiveRevision)} isHR={isHR} onOpenRun={isHR?(id,month,employee)=>{setPeriod(month);selectAdjustment(String(adjust.employee_id),month);const r=runs.find(x=>x.id===id);setManualMode(r?r.ruleset_version==='MANUAL-verified':month<'2026-04'||month>'2027-03');openRun(id,employee)}:undefined}/>
 {isHR&&<PayslipBranding/>}
 </div>;
}
