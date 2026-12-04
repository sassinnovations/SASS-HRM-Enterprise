# SASS HRM Enterprise: Notification Inbox controls

This package includes the prior Coverage Planner release. Upgrade frontend and backend together. There are no new database migrations.

- Inbox settings check the saved configuration before changing or resetting it. If another tab or client changed it, your draft is kept until you choose **Discard draft and load saved settings**. The previous API routes still work. Saving an unrelated preference, such as compact view, no longer resets the notification tab, sort, or page.
- Notification and personal reminder lists distinguish loading, failed and empty views. Results from a different filter or page cannot be acted on while the new view loads. A failed list shows a retry button. Selecting an unread filter does not change the total unread count for the account.
- Existing notification read/unread, archive/restore, bulk actions, and private reminder add/edit/complete/delete are unchanged in scope.

## Staging verification

Use a separate, disposable database. Never reset live MySQL volumes.

1. Open Inbox settings in two tabs under one test account. Save different settings in the first. Try saving or resetting from the second. Confirm that the second tab reports the conflict without changing saved settings. Reload saved settings using the button and reapply the intended edit.
2. Filter to Archived, then change only compact mode. Confirm the current filter stays selected. Repeat for a reminder tab while another reminder has an editing draft.
3. Simulate a failed fetch when switching notification or reminder views. Confirm it shows an error instead of empty results from the new view, the prior view cannot be acted on, and Retry restores the view after the connection recovers.

Automated checks: `python scripts/test-consolidation.py --jobs 8`, `node tests/inbox_controls_review.mjs`, and `npm run build` in `web`. The extended `tests/notification_inbox_browser_smoke.cjs` requires Chromium and a disposable seeded instance; it was not run for this package. Live MySQL was not verified.
