# Payroll workbench – full-roster and rounding safeguards
Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_FULL_FIX.zip.

## Changes
- New runs created with Require salary packages for all active employees retain that selection in their existing creation audit event. No new tables or migrations. Recalculation, review and publication recheck the active non-deleted roster for missing packages. The workbench displays the blocker and disables recalculation/review until salary packages are configured. Existing runs without a recorded requirement retain their earlier partial-roster behavior; no retroactive policy is inferred.
- Estimated salary calculation rounds displayed earnings and deductions to the paise before summing. Gross earnings, reimbursements, employee deductions, net pay and employer cost reconcile from these rounded values. Previously published snapshots are not rewritten. Existing unpublished runs whose calculated amounts differ under the new rounding rule may require explicit recalculation and re-entry of manual corrections; review the current draft before doing so.
- Existing seven-column archive, HR-only draft PDF/DOCX previews, employee-specific official published downloads, annual documents, branding upload/replace/delete and prior edit safeguards are retained. The removed Restore original SASS logo button remains removed.

## Verification in this release
- Eight targeted payroll/compensation scripts passed; country tax calculator script also passed (nine backend scripts total). New isolated test covers 36 fractional calculation combinations, full-roster changes during Draft and Reviewed, no destructive change on a blocked recalculation, partial roster compatibility, permissions and published archive access.
- Both frontend logic scripts passed; 76 TypeScript source files transpiled with zero syntax errors. This is not a full build or browser interaction test.
- No live MySQL, concurrent MySQL, full backend regression suite or deployed browser test. Docker/MySQL executables unavailable in this environment; no production data accessed. Prior release documented missing Vite dependencies. No change to statutory rules, automatic deductions, post-publication amendments, payments or external filing.
- New logs: verification_payroll_roster_rounding/. Other logs refer to previous releases.

## Install
Back up existing database, extract in a separate staging copy, preserve existing environment settings and MySQL volume. Restart both backend and frontend (START_DOCKER_FULL.bat for Docker). Hard refresh with Ctrl+Shift+R. Test a saved draft, adjust the employee record if needed, and verify the seven archive columns and PDF/Word downloads before deploying. Never reset the MySQL volume. Review recalculations before discarding any saved manual corrections. Existing publication controls stay enabled/disabled according to your existing deployment configuration.
