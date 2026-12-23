# Phase 55: Coverage handover tasks

Open Workspace → Team leave planner → Coverage handover tasks as an HR administrator.

- Find a plan by its name, number, primary or backup employee name, or employee code. Browse results without losing the selected plan.
- See the plan’s date range, active primary/backup assignees, and open, overdue, completed and cancelled totals. Overdue uses the organization’s leave time zone.
- Add, edit or reassign an open task. The assignee must be an active primary or backup, the due date must fall within the plan, and duplicate open tasks are rejected. If another session changed the task, reload before editing or finalizing it.
- Complete or cancel tasks. Both actions preserve the record and its audit history. Cancel rather than deleting; finalized entries cannot be changed here.
- Find tasks by title, assignee or employee code. Filter by status and current assignee, sort by date or age, and navigate task pages.
- To keep your view, choose a status, sort order and page size, then open Personal view settings and select Save current view. Load or reset your own saved defaults at any time. These settings do not change the company’s coverage rules or another account’s view.

## Database and deployment

This release reuses the Phase 54 schema: the existing coverage plan and task tables hold the work; the per-account settings table holds each HR view; the audit table holds task events. It adds no tables, DDL, or data migration. Existing tasks and settings are preserved. The database-readiness inventory now explicitly checks the task and view-settings dependencies.

Extract into a separate staging folder, retaining your existing configuration, database volumes and backups. Build the frontend and backend together from this source. Do not run fresh-install SQL on an existing database. No live system was changed.

## Verification and staging checks

Passed: production frontend build, seven frontend checks, the new SQLite handover workflow test, the existing coverage/escalation/blackout regression, workspace schema readiness checks, and 225 representative API checks across 75 distinct features. Live MySQL and authenticated browser workflows remain unverified.

Use a clean source copy without server/.env for synthetic tests:

1. From server, run python coverage_handover_phase55_test.py and python coverage_service_controls_test.py.
2. From the root, run python server/workspace_database_readiness_test.py and node --test web/tests/coverage-handover.test.cjs.
3. From web, run npm ci and npm run build.
4. On authorized staging, perform the read-only MySQL readiness check. With HR and non-HR test accounts, check plan lookup, add/edit/reassign, filtering and view persistence, completion/cancellation, and history. The isolated API tests use SQLite; they do not verify a running MySQL server or authenticated browser interactions.
