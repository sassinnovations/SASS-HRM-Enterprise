import {leaveDateInZone} from './LeaveBalances';

// Treat date-only entries as civil days. UTC is used for arithmetic, not to
// reinterpret a private event's saved date or wall-clock start time.
export const calendarToday=(zone:string, now=new Date())=>leaveDateInZone(zone,now);
export const civilDate=(day:string)=>new Date(day+'T00:00:00Z');
export const isoCivilDate=(date:Date)=>date.toISOString().slice(0,10);
export function moveCivilDays(day:string, count:number){
 const date=civilDate(day);
 date.setUTCDate(date.getUTCDate()+count);
 return isoCivilDate(date);
}
export function calendarExportRows<T extends {day:string;personal?:boolean}>(
 events:T[], start:string,end:string, includePrivate:boolean,
){
 return events.filter(event=>event.day>=start&&event.day<=end&&(!event.personal||includePrivate));
}
export function calendarRangeMatches(
 data:{start:string;end:string;revision:number}|null,start:string,end:string,revision:number,
){
 return !!data&&data.start===start&&data.end===end&&data.revision===revision;
}
