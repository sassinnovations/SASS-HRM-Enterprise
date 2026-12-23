# Phase 58: data-export reviews and advisory retention registers

Open **People Management → HR data quality center** as an HR administrator.

## Employee data-export reviews

- Record an employee ID, scope and purpose. The requester can edit the purpose or cancel while pending. The employee and scope are fixed; cancel and create a new request if either was wrong.
- A different HR administrator can approve or reject the review with a reason. The API checks the employee, scope and purpose against what was shown before recording the decision. If the request changed, the reviewer must reload it.
- Search by request ID (use # followed by the ID), employee ID, purpose or HR requester/reviewer. Filter by scope, status, review queue and recorded-date range, and view the independent decision and audit history.
- Save or reset the view for your own HR account. Search text is not stored in view preferences.
- The register never generates files or links, releases data, or changes permissions. Do not paste employee record contents, credentials or personal documents into the form.

## Advisory retention rules and hold requests

- Retention rules show the last-reviewed timestamp and counts of enabled, disabled and protected-flag rules. Totals apply to the selected resource and ignore search, status filters and paging. An existing recorded hold flag still cannot be cleared, even when the rule is disabled.
- Hold requests add a saved recorded-date range (matching the date stored by the database), alongside the Phase 57 filters and independent review queue. The review workflow continues to preserve history and reject decisions on an outdated snapshot. Approval does not enforce a deletion hold or change a retention rule.

## Verification

The production frontend build passed. Ten frontend checks and the final focused render checks passed, along with isolated export-review and earlier advisory/privacy workflow regressions. A role check exercised 225 representative API calls across 75 distinct features. No export metadata, permission, subject record or hold data changed during the synthetic approval tests. Live MySQL and authenticated browser interactions were not verified.

## Database and staging

Phase 58 uses the existing Phase 57 review, retention, view-settings and audit tables. No new migration is needed when upgrading from Phase 57. Upgrade frontend and backend together: an export review decision now requires the employee, scope and purpose snapshot shown to the reviewer. No deployment or live changes were made.

Use a separate staging copy and preserve credentials, database backups and volumes. Do not run a fresh-install/reset command on a populated database. Rehearse the workflow with two independent HR test accounts and a non-HR account. Check that source records and permissions do not change and no export reference is generated. Test against staging MySQL and a signed-in browser before deploying.

To reproduce the isolated coverage in a clean copy without server/.env:

- python server/export_review_phase58_test.py
- python server/advisory_retention_phase57_test.py
- python server/import_privacy_controls_test.py
- node --test web/tests/*.test.cjs (install web dependencies first)
- From web: npm run build
