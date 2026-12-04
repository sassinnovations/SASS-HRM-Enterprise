# SASS HRM Enterprise: team leave and coverage controls

This builds on **Leave Policy Controls**. Upgrade frontend and backend together. This release does not add a database migration or change existing leave records.

- In **Team leave & coverage planner**, use **Jump to month** to open a month directly. **Current month** returns to the organization-local month without clearing the current department filter. With the default month selected, a saved time zone change can update the calendar month; a month explicitly selected by the user is kept. The date suggested for a new plan in the current month uses the saved organization zone.
- **Coverage warning days** counts the same highlighted days as **Daily coverage review**, including visible backup conflicts. Multiple problems on the same date count as one day. The plan list can open the first affected date for a backup absence or double booking.
- **Coverage settings** protects the HR threshold and weekday option against stale saves. If two administrators open the form and one saves first, the other must load the latest settings and reapply their changes. No settings or leave records are changed by the rejected save.

## Staging checks

1. As HR, open **Coverage settings** in two browser tabs. Change and save the threshold in one, then try saving a different value in the other. Verify the second save is rejected, the saved value is preserved, and **Load latest settings** restores it to the form.
2. Select a department, jump to another month, and select **Current month**. Verify the department remains selected. Check the calendar zone against **Organization settings → Company identity**.
3. With synthetic backup leave and double-booking fixtures, verify the warning tile matches the daily review count. Use the affected-day buttons in the plan list and verify the expected date and warning appear. Verify a manager and employee cannot see leave details outside their scope.
4. Keep existing MySQL volumes. Test in a separate staging copy rather than resetting a live database.

Automated checks: `python scripts/test-consolidation.py --jobs 8`, `node tests/coverage_controls_review.mjs` (with frontend dependencies installed), and `npm run build` in `web`. These checks do not verify the live MySQL deployment or browser session.
