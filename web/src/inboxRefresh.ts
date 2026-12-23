/** The focused workspace inbox refresh is independent of the other HR modules. */
export const INBOX_CHANGED_EVENT='sass-hrm:inbox-changed';
export const INBOX_REFRESH_INTERVAL_MS=30000;

export function isInboxSnapshot(value:unknown,requirePage=false):boolean {
 if(!value||typeof value!=='object'||Array.isArray(value))return false;
 const data=value as {items?:unknown;unread_count?:unknown;has_more?:unknown};
 if(typeof data.unread_count!=='number'||!Number.isSafeInteger(data.unread_count)||data.unread_count<0||
    (requirePage&&typeof data.has_more!=='boolean')||!Array.isArray(data.items))return false;
 return data.items.every((row:unknown)=>{
  if(!row||typeof row!=='object'||Array.isArray(row))return false;
  const n=row as Record<string,unknown>;
  const flag=(v:unknown)=>v===true||v===false||v===0||v===1;
  return typeof n.id==='number'&&Number.isSafeInteger(n.id)&&n.id>0&&typeof n.title==='string'&&
      typeof n.body==='string'&&typeof n.created_at==='string'&&flag(n.is_read)&&(!requirePage||flag(n.is_archived));
 });
}

/** Older or degraded preference responses must not make the inbox query invalid. */
export function isInboxPreferenceSnapshot(value:unknown):boolean {
 if(!value||typeof value!=='object'||Array.isArray(value))return false;
 const v=value as Record<string,unknown>;
 return typeof v.unread_only==='boolean'&&typeof v.compact_view==='boolean'&&
   (v.notification_order==='oldest'||v.notification_order==='newest')&&
   (v.notification_page_size===10||v.notification_page_size===25||v.notification_page_size===50)&&
   typeof v.reminder_view==='string'&&['open','due','upcoming','done','all'].includes(v.reminder_view);
}
