/** Always derive an adjustment editor from its employee AND month, not the previous form. */
export function payrollMonthDays(period:string):number {
 const match=/^(\d{4})-(0[1-9]|1[0-2])$/.exec(period);
 if(!match||Number(match[1])<1900)return 0;
 return new Date(Date.UTC(Number(match[1]),Number(match[2]),0)).getUTCDate();
}
export function adjustmentFor(records:Record<string,any>[],employee:string|number,period:string) {
 const id=String(employee||'');
 const found=id?records.find(r=>String(r.employee_id)===id&&r.month===period):undefined;
 const days=payrollMonthDays(period);
 return {employee_id:id,month:period,bonus:found?.bonus??0,reimbursements:found?.reimbursements??0,
  extra_deductions:found?.extra_deductions??0,days_worked:found?.days_worked??days,
  payable_days:found?.payable_days??days,tds_override:found?.tds_override??'',notes:found?.notes??'',
  expected_updated_at:found?.updated_at??''};
}
