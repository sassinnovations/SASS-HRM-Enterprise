# Payroll workbench – monthly adjustment safety

Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_READINESS_UPGRADE.zip.

- Selecting another employee or month loads the corresponding existing adjustment, or a clean form with calendar-correct day counts. No previous employee's amounts/notes carry over. Unsaved edits are discarded on a selection change (shown in the form). Added month selection, adjustment search and reload button. The month selector is synchronized with payroll generation. After saving, the adjustment selection clears to avoid repeated or stale edits.
- Updated client includes `expected_updated_at` on saves (empty string means no existing record). The API rejects stale versions with HTTP 409, and uses SQLite write locking / MySQL row locking reads for the run, salary package and adjustment. Older API clients can omit the token for backward compatibility. MySQL concurrency remains untested; this is not a comprehensive transaction-race certification.
- Adjustment form is for the existing estimate period (Apr 2026–Mar 2027). Manual-only runs require editing each draft payslip with verified figures instead. Published and reviewed adjustment editing remains locked. Existing delete confirmation and draft recalculation controls retained. No post-publication amendment support.
- Payslip archive, uploaded branding, monthly/yearly PDF and DOCX exports and all prior features retained. No SQL migration or changes to production data.

## Verification
Four isolated SQLite payroll regressions passed (workbench controls, deletion, ESI review and documents), including stale adjustment create/update conflicts and role restrictions. Two frontend logic test scripts passed (adjustment isolation and archive). TypeScript syntax transpilation and ZIP/SQL integrity checks recorded in `verification_payroll_adjustment_safety/`. No live MySQL, full frontend production build, browser interaction or full regression suite run in this release.

## Deploy
Back up production data, preserve existing environment settings, extract to staging and rebuild with START_DOCKER_FULL.bat. Test employee/month switches, adjustment saves, conflict responses, review/publication and document downloads before promotion. Do not reset the existing MySQL volume.
