# Phase 48 – Management and settings upgrade

Base: Phase 47 verification edition. Existing colors, background, sidebar, routes, and business workflows preserved. Neither removed shared navigator has been reintroduced.

## What changed

- Interview Scheduling (HR administrator): search and paginate interviews and eligible reviewers; add, edit, delete pending panel assignments; record reported acceptance, decline or cancellation. No invitations sent. Recorded responses cannot be edited/deleted. Panel changes limited to scheduled interviews.
- Interview Scheduling (HR administrator): candidate/vacancy competency scorecards; select a matching vacancy after interview completion; add, edit, select, delete own drafts; finalize with evidence and a manual recommendation. Existing schema stores candidate/vacancy rather than interview-round keys. Finalized scores cannot be edited/deleted. No automated hiring decisions or stage changes. Candidate library deletion preflight and safeguards include scorecards.
- My settings: personal per-page compact/comfortable table and card spacing overrides; add/select/edit/delete, default fallback, owner isolation, optimistic change checks. Stored under a separate `page_display` key in `employee_service_view_settings`. The UI lists accessible pages, the API only accepts 74 canonical workspace page keys (assistant dock and helpdesk alias excluded). These are display preferences, not role grants or organization policy settings. Only shared card/table styles are affected; bespoke layouts may not visibly change.
- Existing 380 MySQL schema definitions and 40 SQL files remain unchanged. New API queries use the existing database adapter, parameter binding, transactional writes and audit records.

## Verification evidence

- New isolated SQLite API test: passed (74 canonical page settings keys, CRUD, validation, permissions, draft/finalized states, stale updates, candidate deletion preview, audit rollback).
- Earlier tests passed: management_phase46_test.py, feature_records_extended_test.py, mysql_connection_audit_test.py (mock), candidate_library_test.py, recruitment_quality_controls_test.py.
- Updated two previous inventory count assertions from 134/87 to 136/85, not business behavior assertions. Existing test suites subsequently passed.
- Static route checker: 76 URLs passed. Static API links inventory refreshed. TypeScript transpile-only checks on App.tsx and both new components passed; not a full type check or production bundle.
- Live MySQL / actual disposable container: blocked; no Docker or MySQL executable. Production build: blocked because pinned Vite 5.4.21 tarball unavailable in npm offline cache. Authenticated browser: not run. All-module business CRUD: not certified; refer to PHASE48_CRUD_GAPS.csv (prior route-prefix estimate plus new scope annotations, not runtime certification).
- Source audit: 380 tables, 297 detected references, 83 without references, 136 active extension tables, 85 foundation-only tables, 75 canonical feature contracts, 856 API registrations. Static references do not establish live connectivity. No automatic invitations, hardware integrations or candidate stage changes.

## Run locally

On a clean extracted staging test copy (no production server/.env), run `VERIFY_PHASE48.bat offline` and `VERIFY_PHASE48.bat disposable-mysql` after installing requirements and starting Docker Desktop. On a staging deployment run `VERIFY_PHASE48.bat build`, `VERIFY_PHASE48.bat mysql`, and `VERIFY_PHASE48.bat browser`. The latter needs Playwright Chromium and an authorized staging account. `VERIFY_PHASE48.bat all` attempts every gate; complete module CRUD remains not certified. Back up the existing database before deployment, restore configuration into a separate project directory, and rebuild using `START_DOCKER_FULL.bat`. Never reset a populated MySQL volume.
