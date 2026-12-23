# Phase 60: HR notification inbox repair

## What was wrong

- Opening the top-bar bell only showed the previously loaded list. A newly delivered notification could remain missing until a full refresh.
- The inbox waited for a separate preference request before fetching notifications. Delayed, missing, or malformed preferences should not block the inbox.
- Publishing a company announcement wrote the announcements board only. It did not send an in-app notification.

## What changed

- Opening the bell fetches fresh notices. Both the bell and the open inbox refresh about every 30 seconds in a visible signed-in tab and when the tab regains focus. The inbox also has its own Refresh notifications button. Errors and an empty list are displayed differently.
- The inbox starts loading immediately with safe defaults. If valid account preferences arrive, they are used without overriding a filter or sort the person already changed. Marking a notice read from the bell refreshes the open inbox. Read/unread and archive/restore continue to apply only to the signed-in account; restore an archived notification before changing its read status.
- **Organization → Company announcements → Publish** has an opt-in checkbox: **Also notify all active accounts in the HR notification inbox**. It is off by default. When selected, publishing writes in-app notifications to active, non-deleted accounts in the same transaction and returns the recipient count. Editing an announcement does not send it again. Old announcements are not backfilled. This does not send email or schedule future deliveries.

## Verified here

The production frontend build, 13 frontend checks, and five isolated backend suites passed. Tests verified opt-in delivery, account isolation, unread and archived behavior, preference compatibility and transaction rollback. A separate role check covered 225 representative API calls across 75 features. Live MySQL and authenticated browser workflows remain unverified.

## Staging verification

Phase 60 reuses the Phase 59 schema. Extract and build the frontend and backend from the same source in a separate staging folder; keep existing configuration, volumes and backups. No live deployment or messages were sent. Verify authenticated browser behavior and live MySQL on staging before replacing your deployed build.

1. Sign into two synthetic staging employee accounts. Leave the bell closed on one and the inbox open on the other.
2. As a staging HR administrator, publish a new synthetic announcement with the in-app checkbox selected. Verify the reported count and that both employee accounts receive their own notification without reloading the whole page.
3. From the bell, mark a notification read. Check the unread badge and inbox tab. Archive and restore the notice. Verify another account cannot change it.
4. Publish another staging announcement without the checkbox. It should appear on the announcements board but not create inbox notifications. Edit the first announcement and confirm it does not resend.
5. If the concern is email rather than the in-app inbox, check SMTP delivery separately. If the concern is workflow reminders, HR still uses **Dispatch due reminders** in the existing workflow. Polling the inbox does not dispatch a reminder.
