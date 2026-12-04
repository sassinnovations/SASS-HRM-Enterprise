/** Optional starter names only. HR must approve and configure each allowance. */
export const suggestedLeaveCategories = [
 {label:'Common leave', names:['Annual Leave','Casual Leave','Sick Leave','Personal Leave','Emergency Leave']},
 {label:'Family and care', names:['Bereavement Leave','Family Care Leave','Maternity Leave','Paternity Leave','Parental Leave','Adoption Leave','Marriage Leave']},
 {label:'Other policies', names:['Compensatory Leave','Study Leave','Medical Leave','Unpaid Leave']},
] as const;

export function availableLeaveCategories(configured: string[]) {
 const existing = new Set(configured.map(name => name.trim().toLowerCase()));
 return suggestedLeaveCategories.map(group=>({
  label:group.label,
  names:group.names.filter(name=>!existing.has(name.toLowerCase())),
 })).filter(group=>group.names.length>0);
}
