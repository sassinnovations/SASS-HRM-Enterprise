# Payroll Processing Workbench – readiness and review upgrade

Based on SASS_HRM_ENTERPRISE_PAYSLIP_ARCHIVE_STATUS_UPGRADE.zip.

## Changes
- Readiness API accepts `manual_only` and `require_all`. Manual-only previews can use years 1900–9999; reference estimates retain April 2026–March 2027. Missing salary packages block readiness when require-all is selected. Manual preview totals are placeholders, not verified net amounts.
- Workbench requests the matching readiness mode and blocks draft creation until readiness passes. Stale readiness responses are ignored.
- Switching payroll runs clears previous review checks and notes. Stale run-detail responses are ignored. The updated UI sends a snapshot review token, which is checked against the current snapshot and run status before review/publication; stale tokens return HTTP 409. Older API clients may omit the token for compatibility.
- Salary-package search, payroll-run status filters, and pending manual employee verification count. The review button remains disabled while verified manual amounts are missing. Initial adjustment day fields reflect the current calendar month.
- Existing archive, logo management, document downloads and manual draft corrections retained. No new schema or migration. No post-publication amendment feature.

## Verification
Four isolated SQLite backend tests passed: payroll_workbench_controls_test.py, payroll_documents_test.py, payroll_delete_test.py, payroll_esi_review_test.py. Archive view logic tests passed. Syntax-only TypeScript transpilation: 75 files, zero errors. Logs: verification_payroll_workbench_next/. Live MySQL, concurrent MySQL behavior, browser operation, full production frontend build and complete backend regression suite not verified. Existing automatic tax-estimate period and publication/dual-approval configuration safeguards unchanged.

## Deployment
Back up the existing database and retain deployment configuration. Test in staging, rebuild the frontend/backend using START_DOCKER_FULL.bat, then verify payroll creation, correction, review and document downloads. Do not delete the MySQL volume. No SQL changes are required.
