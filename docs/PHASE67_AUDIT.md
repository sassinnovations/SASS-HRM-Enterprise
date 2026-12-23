# SASS HRM Main — Phase 67 verification, 22 December 2026

## Repairs
- Unified hosted/root and server Python requirements, including ReportLab and python-docx for payslip exports. Both lists are byte-identical.
- Aligned HRIS importer version detection and diagnostic messages with frontend package.json. Existing MySQL-only and signed-preview-before-commit safeguards stay intact.
- Removed an unused static candidate-role catalog (not production candidate records).
- Corrected stale tests after Phases 62, 65 and 66 removals. Retained cases continue exercising access control, validation, writes, audit, ownership and lifecycle protection. Twelve obsolete scripts were retired or consolidated into the current migration test; see PHASE67_RETIRED_TESTS.json for the exact list and reasons.
- Repaired verification commands referencing those obsolete tests, and added a clean-copy regression runner used by CI. Each backend test receives its own temporary database and isolated test environment.
- No design redesign, schema changes, employee deletions, production database reset, or new HR features. Phase 66 schema/fresh-install SQL byte-identical. Prior profile and borderless-calendar layouts remain.

## Final verified results
| Check | Result |
| --- | --- |
| All current backend regression scripts | 156/156 passed in final full rerun (PHASE67_BACKEND_RESULTS.json) |
| Frontend Node test suite | 13/13 passed |
| TypeScript and Vite production build | Passed |
| Role-scoped representative API GET requests | 222/222 expected results: 186 success, 36 permission denials (74 feature contracts × 3 roles) |
| Built UI route mounts | 150/150 passed (75 URLs × 1440px/390px) on final build, no uncaught browser errors or API 500 responses |
| Authentication recovery UI | Passed: transient outage, malformed identity, retry, 21 role-scoped page mounts, restricted page and 401 sign-out |
| Professional profile and calendar layout | Passed responsive controls, stacked/narrow layout, calendar navigation, add/edit/delete |
| Payroll layout | Passed at tested widths, exact seven columns |
| Shared UI display checks | 115 responsive fixtures plus 10 sign-in/dialog fixtures passed |
| Offline MySQL structural validation | 311 tables, 2,394 columns, 376 named indexes, 500 FKs (all linked column types), 30 additive migrations |
| Retired-table checks | 69 previously retired tables absent; old feature routes rejected |
| Cleanup plan simulation | Passed exact allowlist, dry-run without writes, wrong database and retained FK rejected, retained-row counts unchanged, idempotent execution |
| Package audit | No live .env, production database, cached node_modules, generated dist, or candidate seed records included |

### Verification limits
Tests used synthetic data, isolated SQLite, mocked metadata/MySQL connections, static MySQL DDL and a Chromium harness with real FastAPI requests. The user's live MySQL server, Windows/Docker launch, SMTP delivery, external generative AI provider and physical biometric hardware were not available and have not been certified. The frontend build emitted a non-fatal warning for a JavaScript bundle exceeding 500 kB; no application build error. No production data was opened or altered.

## Existing installation
1. Stop the existing application gracefully and back up the complete MySQL database and current configuration. Keep the existing MySQL volume, credentials and core HR records.
2. Extract this release into a new project directory. Use the existing secure configuration, not a newly seeded database.
3. If upgrading from before Phase 66, review docs/PHASE66_CLEANUP.md and the earlier cleanup guides. Use the explicitly allowlisted cleanup tool after backup; inspect dry-run results. **Never use a full database reset or delete the MySQL volume.** Phase 67 itself needs no additional schema migration.
4. Start the application as instructed in START_HERE.bat and verify the existing database using DIAGNOSE_CONNECTION.bat. Use the documented live, read-only MySQL checks as applicable.
5. Verify actual employee, attendance, payroll, and recruitment records and external service configurations in a staging copy before deployment.

## Re-run on a clean extraction (no production .env)

    python scripts/run-release-regression.py --workers 4
    python server/current_release_migrations_test.py
    cd web
    npm ci
    npm run build
    node --test tests/*.cjs

For browser smoke tests with Python Playwright and Chromium installed, from the project root run python scripts/check-phase67-browser.py. The package omits downloaded dependencies and built artifacts; rebuild after extraction.
