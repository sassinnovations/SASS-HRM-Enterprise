/** Pure display helpers; authorization and published-only selection remain server-side. */
export type ArchiveRow={month:string;[key:string]:any};
export function archiveYears(items:ArchiveRow[],currentYear:number){
 const years=new Set<string>(items.map(i=>i.month.slice(0,4)));
 for(let y=currentYear-5;y<=currentYear+1;y++)years.add(String(y));
 return [...years].sort().reverse();
}
export function archiveYear(items:ArchiveRow[],choice:string,currentYear:number,statusRows:PayrollMonthStatus[]=[]){
 // Prefer the most recent included payroll even if the run has not been published.
 const relevant=[...items,...statusRows.filter(r=>Number(r.included)===1)];
 return choice || relevant.map(i=>i.month.slice(0,4)).sort().reverse()[0] || String(currentYear);
}
export function archiveStatusCounts(calendar:ReturnType<typeof yearCalendar>['calendar'],statusRows:PayrollMonthStatus[],ready:boolean){
 const byMonth=new Map(statusRows.map(r=>[r.month,r]));
 return calendar.reduce((counts,m)=>{const status=monthArchiveStatus(!!m.item,byMonth.get(m.key),ready);counts[status]=(counts[status]||0)+1;return counts;},{} as Record<string,number>);
}

export function yearCalendar(items:ArchiveRow[],year:string){
 const selected=items.filter(i=>i.month.startsWith(year+'-'));
 const byMonth=new Map(selected.map(i=>[i.month,i]));
 const calendar=Array.from({length:12},(_,i)=>{const key=`${year}-${String(i+1).padStart(2,'0')}`;return {key,label:new Intl.DateTimeFormat('en-IN',{month:'long',timeZone:'UTC'}).format(new Date(Date.UTC(2000,i,1))),item:byMonth.get(key)}});
 const sum=(key:string)=>selected.reduce((n,i)=>n+Math.round(Number(i[key]||0)*100),0)/100;
 return {selected,calendar,sum};
}
export function matchingEmployees<T extends Record<string,any>>(employees:T[],search:string,selected:string){
 const terms=search.trim().toLowerCase().split(/\s+/).filter(Boolean);
 return employees.filter(e=>String(e.id)===selected||terms.every(t=>`${e.code??''} ${e.name??''}`.toLowerCase().includes(t)));
}

/** Status metadata is only supplied by the HR-only endpoint. */
export type PayrollMonthStatus={month:string;status:string;included:number;run_id?:number;preview?:{pay_date:string|null;total_earnings:number;deductions:number;net:number;manual_entry_required:boolean}};
export function monthArchiveStatus(published:boolean,record:PayrollMonthStatus|undefined,metadataReady:boolean){
 if(published)return 'Published';
 if(!metadataReady)return 'Not published';
 if(!record)return 'No payroll run';
 if(Number(record.included)!==1)return `Not included (${record.status})`;
 if(record.status==='Draft'||record.status==='Reviewed')return record.status;
 // Never imply a download is available until the published snapshot is loaded.
 return 'Published — refresh required';
}
export function filterRoster<T extends Record<string,any>>(employees:T[],search:string,selected:string,department:string,active:string){
 return matchingEmployees(employees,search,selected).filter(e=>String(e.id)===selected||((!department||e.department===department)&&(active==='all'||(active==='active'?Number(e.active)===1:Number(e.active)===0))));
}

/** Separate HR preview totals from official published-only totals. A saved month is counted once. */
export function annualPreview(items:ArchiveRow[],statuses:PayrollMonthStatus[],year:string){
 const records=new Map(items.filter(i=>i.month.startsWith(year+'-')).map(i=>[i.month,i]));
 let pending=0,unpublished=0;
 for(const r of statuses){
  if(!r.month.startsWith(year+'-')||Number(r.included)!==1||!r.preview||!['Draft','Reviewed'].includes(r.status)||records.has(r.month))continue;
  records.set(r.month,{month:r.month,...r.preview});unpublished++;
  if(r.preview.manual_entry_required)pending++;
 }
 return {...yearCalendar([...records.values()],year),pending,unpublished};
}
