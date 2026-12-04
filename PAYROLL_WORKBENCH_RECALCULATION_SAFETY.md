# Payroll workbench — correction-preserving recalculation

Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_LAYOUT_FIX.zip.

## What changed
- Recalculation previously deleted and recreated every pay item, discarding all manual corrections. Unchanged source snapshots now retain their complete corrected record, including the pay date, earnings, deductions, manual verification and reason. Existing included employees retain pay-item IDs. New employees receive new items; removed employees are deleted from the draft only.
- When a corrected employee's underlying salary/adjustments differ, or that employee is no longer included, the HR run details show the affected employee(s). Default recalculation rejects those conflicts without modifying any items. Explicitly typing `DISCARD CORRECTIONS` in the new client permits those specific corrections to be discarded, after validating both the current review token and a token binding the calculated inputs and saved records. The affected employees must be rechecked before review. Previously published runs remain immutable. No automatic reconciliation of changed manual values is attempted.
- HR run history records the counts and affected IDs; prior correction audit records remain. No new amounts are put in the general audit log. Manual-only verified entries survive recalculation when their source remains unchanged.
- Run details and history load independently; a history request failure does not hide the salary records or payslip controls. Reload payroll run is available; old overlapping list reads are ignored. Existing archive layout, logo management, and PDF/DOCX endpoints are unchanged.

## Verification for this release
- Nine targeted isolated SQLite backend scripts passed, including new correction-preservation, changed/removed employee, stale token, authorization, audit and manual-only tests. Existing salary item IDs and unaffected correction JSON are asserted in the new test. Two existing frontend logic scripts passed; all 76 source TS/TSX files passed syntax transpilation. Four viewport Chromium CSS fixture checks passed (360/768/1024/1440); not a deployed React browser test. Logs in verification_payroll_recalculation/.
- Full frontend build blocked by offline npm cache missing Vite 5.4.21. No Docker or MySQL executable available; live MySQL/concurrent transactions and complete browser interactions not verified. Full repository regression not rerun. New frontend confirmation behavior inspected and syntax-checked, not end-to-end browser tested.
- No schema migration, no changes to 40 existing SQL files, no changes to production salary records. Existing post-publication amendment and automatic attendance deduction gaps remain.

## Deploy and verify
Back up MySQL and extract into a separate directory. Preserve your deployment configuration and existing volume. Do not reset MySQL. Run VERIFY_PAYROLL_RECALCULATION.bat in a clean test copy (without server/.env) with backend dependencies installed. Rebuild using START_DOCKER_FULL.bat (or restart both backend and frontend in local development); hard refresh the browser. Inspect a draft run, reload it and review the new Recalculation impact panel. Verify with synthetic payroll data in staging before production.
