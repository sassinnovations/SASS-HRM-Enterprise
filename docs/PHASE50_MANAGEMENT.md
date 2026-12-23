# Phase 50 — Workforce planning and recruitment requisition management

Base: Phase 49. Existing colour definitions, artwork, navigation, page URLs, original SQL schema files and payroll workflows are retained. No database reset or fresh-install migration is required by this source update, provided the existing schema is already complete.

## New controls

- **Organization**: HR administrators search/select a department, create monthly headcount plans, edit or delete their own drafts, cancel drafts while preserving history, and independently approve/reject another administrator's draft. Baseline approved positions are entered manually, not calculated from the staffing roster. Duplicate active department/month plans are prevented. A linked workforce plan prevents department deletion.
- **Recruitment ATS**: HR administrators search/select an existing vacancy or leave the link empty, create requisition drafts, edit or delete their own drafts, cancel drafts and independently approve/reject other administrators' drafts. Job titles, openings and justification are configurable. Records outside the Draft status are read-only in these controls; existing Pending records are preserved but cannot be acted on here.
- Both panels include paginated search, record selection, refresh, confirmation before deletion, validated fields, explicit parameterized queries, stale-record tokens, HR authorization, and audit-backed transactions. Rejected/cancelled records remain stored; approval never automatically changes a job's openings, employee assignments or the live workforce.

Existing tables: `workforce_headcount_plans`, `recruitment_requisition_requests`. New SQLite development/test tables match the relevant MySQL columns. MySQL uses the existing schema and centralized adapter. No SQL files changed. The implementation adds 12 method/path registrations.

## Verification

- New isolated SQLite management API test passed: both draft workflows, selectors, independent decisions, access control, duplicate headcount plans, stale edits, linked department protection, finalized records, input validation, audit rollback and unchanged staffing. Initial test request omitted the existing department deletion confirmation field; test fixture corrected and rerun successfully.
- Five earlier suites passed: Phase 49, Phase 48, organization workspace CRUD, extended feature records CRUD, mocked MySQL structural audit. Two old inventory assertions updated for changed counts.
- Static inventory: 380 declared tables, 302 with detected source SQL references, 78 without detected references, 140 implemented extension tables, 81 foundation-only tables, 877 runtime API method/path registrations, 75 canonical feature contracts and 76 registered page URLs. These figures are not end-to-end certification. Source-only literal decorator inventory is 597 endpoints (does not include all computed paths).
- Static route check and changed TSX transpile-only syntax checks passed. Full type checking, Vite production build and authenticated browser tests not run to completion. Offline npm dependency install failed because Vite 5.4.21 was not cached. No Docker or MySQL executable present; live MySQL and isolated MySQL write tests not run.
- Full CRUD across every module is not certified. `PHASE50_CRUD_GAPS.csv` is a route-prefix estimate with targeted implementation notes, not runtime acceptance coverage.

## Deployment and testing

Back up existing MySQL; extract into a separate source folder; restore the existing configuration and rebuild with `START_DOCKER_FULL.bat`. Never reset populated MySQL volumes. In a clean staging copy without production server/.env, use `VERIFY_PHASE50.bat offline` and `VERIFY_PHASE50.bat disposable-mysql`. Run `VERIFY_PHASE50.bat build`, `VERIFY_PHASE50.bat mysql` and `VERIFY_PHASE50.bat browser` on a staging system with dependencies, Docker and Playwright Chromium. Use an authorized staging login. `VERIFY_PHASE50.bat all` attempts all stages; it intentionally does not certify full module CRUD. Never run isolated write tests on production data.
