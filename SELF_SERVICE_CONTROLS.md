# SASS HRM Enterprise: My Requests & Shortcuts controls

This cumulative release builds on My Calendar Controls. There is no new migration. Upgrade the frontend and backend together.

- **Export my CSV** still downloads all recent history. **Export filtered CSV** exports the same matches as the applied category, status and submitted search across all pages, up to the existing limit of 250 recent records per category. Both exports include only the signed-in account's submitted records, not draft notes, and retain spreadsheet formula protection.
- Request history does not show results from the previous filter or page while a new query loads. If loading fails, select **Retry request history**. A failed download no longer clears the history list. Changing only rows per page keeps the current category and status filters.
- Shortcut edits remain unsaved until **Save shortcuts**. If the stored list changed after the draft was opened, the save is rejected without replacing the other tab's changes. Choose **Discard draft and load saved shortcuts** before reapplying your edit. Existing clients without a comparison value remain compatible.

## Staging checks

1. In a disposable account, apply a category, status and search with matches across multiple pages. Compare the filtered CSV with the combined result list, then export all recent records separately.
2. Open My Requests in two tabs. Reorder the shortcuts in one and save. Try saving a different order in the other and verify the conflict message, preserved draft and successful reload of the saved list.
3. Change only the history page size while a non-default category and status are selected. The same filters should stay active and results should start at the first page. Test a failed history request; retry should recover without removing saved shortcuts.

Validation: run `python scripts/test-consolidation.py --jobs 8`, `node tests/self_service_controls_review.mjs`, and `npm run build` in `web`. Browser and live MySQL behavior are not verified by these checks. Do not reset existing MySQL volumes.
