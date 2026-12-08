# SASS HRM Enterprise — feature/MySQL integration phase 4

## Scope and changes
This release extends phase 3, preserves all 40 existing SQL files byte-for-byte, and uses the existing 380-table MySQL 8.4 schema. The new six HR-admin-only record workflows reuse the reviewed, fixed-table feature-record API; there is no arbitrary database editor. All inserts, edits and eligible deletions are parameterized, parent-scoped and audited. Parent selection, pagination, error handling and forms are added to the corresponding React pages.

| Page | Table | Implemented rules and limits |
| --- | --- | --- |
| Employee directory | `employee_position_history` | Effective-date validation, no overlapping intervals; history does not update the current official designation. |
| Skills & competencies | `skill_assessment_sessions` | Manual assessment name, optional result/date/note, score from 0–100; no automated scoring. |
| Shifts & schedules | `shift_employee_availability_windows` | UTC start/end, IANA timezone context, active employee and no overlapping windows; not an automatic scheduling restriction. |
| Onboarding | `onboarding_equipment_requests` | Assigned in-service asset required for allocation/delivery; no duplicate allocation; requested/allocated records block completion; allocated assets cannot be returned, transferred, reassigned or sent for repair through the existing lifecycle endpoint. Delivered/cancelled records retained. Manual register, not automatic asset custody transfer. |
| Leave management | `leave_request_handover_items` | Approved leave only, other active employee, due date no later than leave end, completion timestamp, completed records protected; no change to entitlement calculations or automatic reminders. |
| 1:1 check-ins | `performance_checkin_agenda_items` | Ordered agenda and planned/discussed/deferred states; duplicate order rejected, discussed items protected. HR-only, not an employee/manager agenda view. |

## Audit (source/static and isolated tests, not production certification)
- 380 tables, 2,968 columns, 492 named indexes, 650 foreign-key relationships; 40 unchanged SQL files.
- 75 representative screen API contracts, 76 registered frontend URLs, 529 unique method/path registrations, 205 tables mapped to representative feature dependencies.
- 184 tables with detectable backend SQL references; 196 without; 197 designated database foundations (distinct classification). 24 extension workflows including earlier enrollment-progress workflow. No end-to-end live workflow certification.
- Refreshed `docs/FULL_INTEGRATION_AUDIT.json`, `docs/FULL_TABLE_INTEGRATION_AUDIT.csv`, `docs/FULL_FEATURE_INTEGRATION_AUDIT.csv`, `docs/FULL_API_HANDLER_AUDIT.csv`, route inventory, feature coverage and database module mappings.

## Tests run during packaging
Passed: phase 1–4 record tests, training unit progress, consolidated catalog CRUD, feature screen integrations, simulated MySQL connection/schema-status tests, module provisioning and enterprise data unit tests, full MySQL schema comparison, MySQL SQL compatibility tests, employee services v20, leave management/policy/category tests, page routing, feature pages, API inventory checks, modified TSX transpilation. These are selected isolated tests and static checks, not every repository test or a full browser build.

Known failures/blockers: inherited historical `scripts/verify-saritha-merge.py` table hash mismatch (`documents` is first reported); unchanged SQL verified against the phase 3 archive. Docker/MySQL unavailable in packaging environment; no live database writes tested. Offline `npm ci` fails with ENOTCACHED for Vite 5.4.21; full typecheck/build and browser tests were not performed. 197 foundations remain for workflow-specific review/implementation. Do not interpret a table reference or registered route as proof that every business operation works.

## Install and verify (Windows)
1. Extract into a separate folder, retain your environment configuration. Run `BACKUP_MYSQL.bat` before deploying. Do not reset/remove the existing MySQL data volume.
2. Run `VERIFY_FULL_FEATURE_INTEGRATION.bat` with the server Python requirements installed. This uses isolated SQLite tests only.
3. If any of the existing 380 schema tables are missing, use `INSTALL_FULL_MYSQL_SCHEMA.bat`. No new schema migration is required for phase 4.
4. Optional: `TEST_PHASE4_ISOLATED_MYSQL.bat` launches a NEW MySQL 8.4 Docker container, with a random database name and credentials, an ephemeral local port, no production volume, and deletes only that disposable container/anonymous volumes on completion. Requires running Docker Desktop and Python server dependencies. This runner was not executed against MySQL during packaging; a failure is a real outstanding compatibility issue, not a pass. The API tests refuse a non-local/non-test/nonempty database. Do not point the test at production.
5. Run `START_DOCKER_FULL.bat` to rebuild/start the app. Run `CHECK_ALL_DATABASE_CONNECTIONS.bat` for read-only production schema/privilege diagnostics, then test workflows using authorized accounts and approved test records in a staging environment.
6. In `Administration settings center → Full MySQL integration inventory`, review table classifications, API registrations and live schema results; use the CSVs to prioritize remaining workflows.
