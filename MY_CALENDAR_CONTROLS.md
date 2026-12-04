# SASS HRM Enterprise: My Calendar controls

This full package builds on **Notification Inbox Controls**. It does not add a database migration or change any saved event.

- My Calendar opens on the organization’s current date and the **Today** button uses the same setting as Leave Management and Team Leave & Coverage. If the company has no saved time zone, the fallback is UTC. A manually selected date stays selected when the organization date changes. **Today** resumes showing the current date.
- All-day HR dates keep their recorded calendar day, regardless of the browser’s time zone. Private event dates and start times also stay as entered. Existing personal entries store a date and a clock time, not a global timestamp.
- Month and Agenda exports are limited to the selected view’s date range. Private events and notes remain excluded by default. If you explicitly enable them in Calendar settings, private times export as entered. Export waits for current data from each source it will include, rather than exporting stale or partial data after a failed refresh.

## Staging checks

Use a disposable test account and a separate database. Do not reset the live MySQL volume.

1. Set the organization to Asia/Kolkata and the browser to America/New_York. At 2026-12-31 18:29 UTC, Calendar Today should be December 31. At 18:31 UTC, Calendar Today should be January 1 even though the New York browser is still on December 31. Compare with Request Leave and Coverage.
2. Add a test approved leave for January 1 and a private entry at 05:15 on January 1. Both should stay on January 1 in Month and Agenda. Neither date nor the entered 05:15 time should shift with the browser zone.
3. Download Month and Agenda exports. Private events and notes must be absent by default. If private export is explicitly enabled, verify the example event is included without a time conversion.
4. Fail a ranged Calendar API request on staging, change the date range, then retry. Export should not use the old range or the summary fallback.

Automated checks: run `node tests/calendar_controls_review.mjs`, `npm run build` in `web`, and `python scripts/test-consolidation.py --jobs 8`. The supplied `tests/personal_calendar_browser_smoke.py` requires a browser and a disposable instance. Automated checks for this release do not establish live browser or MySQL behavior.
