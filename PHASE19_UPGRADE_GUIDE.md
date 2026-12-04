# Phase 19 — Atomic reminder delivery and personal delivery history

Incremental upgrade of Phase 18. Not a claim that every module is complete.

## Changes
- Workflow reminder dispatches now claim the existing unique (kind, record, employee, day) key before creating a notification. A duplicate-key conflict is only handled as already sent if the exact key exists. SQLite uses an immediate write transaction; MySQL uses its unique constraint and locking read on a collision.
- Notification and `notification_delivery_attempts` are written in the same transaction as the dispatch and audit event. Delivery is explicitly in-app only; it does not mean that the employee read the notification. No email, push, or automated retries are added. Prior notifications are not backfilled with invented receipts.
- Small batches select unsent eligible records by deadline priority, and acquire unique keys in consistent order. Concurrent requests may send fewer than the batch maximum; a subsequent explicit dispatch can process remaining records. Existing 500-per-category preview bounds remain. Reminder delivery requires an explicit HR action.
- Employees can view their own recorded delivery attempts through `/api/workflow/reminders/my-deliveries` and the Workflow reminders panel. Admins cannot use that endpoint to read someone else's history. The personal reminder view now reports whether its own eligible reminder has already been sent today. Deleted accounts are excluded from eligibility.
- Refreshed the SQL reference inventory, feature dependency map, and API catalog. All 380 MySQL tables and 40 original SQL files retained without modification.

## Verification
See `verification_phase19/summary.json`, `targeted_results.json`, and logs for actual results of this release. All 123 backend regression scripts completed successfully in isolated SQLite databases. All 26 targeted checks passed including corrective retests. All 73 frontend source syntax checks passed. Previous phase reports are historical evidence only. Targeted tests include concurrent duplicate dispatch, authorization, owner history, batch progress, and rollback after a forced audit failure. Two audit tests initially failed on stale foundation count expectations and passed on retest after correction. Frontend syntax transpilation is not a full production build or browser test.

## Run in staging
1. Extract to a clean test copy without deployment `.env` files. Install the Python server requirements.
2. Run `VERIFY_PHASE19_REGRESSIONS.bat` for isolated SQLite regression scripts.
3. Run `TEST_PHASE19_ISOLATED_MYSQL.bat` with Docker Desktop for disposable MySQL 8.4 tests, including the Phase 19 probe. The launcher creates separate test containers, not production databases.
4. Run `VERIFY_PHASE19_RELEASE.bat --install-frontend` for the consolidated automated gate. This requires network access for npm packages and Docker images. A blocked check is not a pass.
5. Back up production before any migration or deployment. Preserve your existing MySQL volume and configuration. Install missing schema if necessary through the established installer. Verify authenticated browser flows, actual MySQL read/write and concurrency, real AI/SMTP, and hardware separately in staging.

## Remaining scope
167 database foundation tables require further review or implementation; 166 tables lack detectable SQL references. No live MySQL server, full frontend build, browser operation, external AI/SMTP or physical biometric integration was verified here. Docker is unavailable and the offline npm install failed because Vite was not cached. Historical schema hash mismatches and expired-session cleanup are still unresolved. This release does not implement automated background dispatch or retries. No production database was contacted or changed.
