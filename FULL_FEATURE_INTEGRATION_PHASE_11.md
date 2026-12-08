# SASS HRM Enterprise — Phase 11 integration upgrade

Baseline: SASS_HRM_ENTERPRISE_UPGRADED_PHASE_10.zip. This is an incremental release, not complete production certification.

## Changes
- Project timesheets: owners can edit hours on draft entries only, within the original 60-day entry window. A reason is mandatory, hours must be 15-minute increments and the total for non-rejected records cannot exceed 16 hours/day. Creation, edits, submission and manager decisions write revision history in the same transaction. Owners, authorized direct-report managers and administrators can read the history; other employees cannot. Older records without history show an empty history, not fabricated events.
- Benefits: enrollment, re-enrollment and cancellation write change events. HR eligibility review updates the latest enrollment event's review status; the existing verification event log continues to retain each review. A cancellation is recorded as accepted by the application, not a provider or HR coverage decision. Only owners and administrators may read enrollment history; managers have no access to other employees' benefit histories. Historical enrollments without new lifecycle activity are not backfilled.
- Frontend: draft hours editing on the work log; role-scoped history panels in Timesheets and Benefits with manual and global refresh. The benefit history panel may require refresh after an HR review when the parent status does not change. Both history endpoints return at most 500 latest records. No unrestricted table editor or destructive migration.
- Database: activated timesheet_entry_revision_history and benefit_enrollment_change_events. All 40 SQL files from Phase 10 are byte-identical. Existing MySQL installation does not require a schema change if all tables are already installed.
- Transaction safeguards: SQLite uses BEGIN IMMEDIATE; MySQL uses row locking. Real MySQL concurrency and deadlock recovery are not verified. Do not deploy without staging verification.

## Source inventory
380 tables, 2,968 columns, 492 indexes, 650 foreign-key relationships; 75 representative screen GET contracts registered; 76 frontend URLs; 535 unique API method/path registrations; 206 tables with detectable backend SQL references (54.2%), 174 without; 46 active extension tables; 175 foundations still requiring implementation or review. Source references are not proof of complete CRUD or production behavior.

## Test evidence
- New phase11_workflow_test.py passed on isolated SQLite, including owner-only editing, manager history scope, 15-minute increments, daily cap, finalization, legacy records, cancellation/re-enrollment, HR review and duplicate protection.
- 13 targeted existing backend scripts passed (see docs/PHASE11_TEST_LOGS); 6 schema/provisioning unit tests passed; static frontend routing, screen and API inventory checks passed. 70 TypeScript/TSX files transpiled without syntax diagnostics. Test assertions for inventory totals were updated for the intentional addition of two active extension tables; existing workflow assertions were retained.
- Full backend regression suite not run in this release. No complete browser, live MySQL or external AI/SMTP/biometric integration test. Docker is absent. Offline npm restore failed because the Vite package is not cached. Historical merge hash mismatches inherited from Phase 10 were not repaired. No production data accessed or changed.

## Upgrade safely
1. Back up the existing database and configuration (`BACKUP_MYSQL.bat`). Retain your MySQL volume and Compose project identity.
2. Extract this source to a staging folder. Use `RESTORE_EXISTING_CONFIG.bat` as documented to restore configuration from a prior project without overwriting existing credentials; configure staging database credentials separately.
3. Run `VERIFY_FULL_FEATURE_INTEGRATION.bat` and `TEST_PHASE11_ISOLATED_MYSQL.bat` (Docker required). Install schema only if necessary after checking the live schema.
4. Build and exercise a staging instance before upgrading production. Verify browser operation and permissions, record persistence and concurrent writes; run `CHECK_ALL_DATABASE_CONNECTIONS.bat` and `VERIFY_BUILD_AND_LIVE_STACK.bat` against the intended environment. Never reset the production volume.
