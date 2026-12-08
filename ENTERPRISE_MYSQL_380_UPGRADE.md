# SASS HRM Enterprise — 380-table MySQL expansion

Migration 33 adds 50 purpose-specific workflow storage foundations to the existing 330-table schema. All 330 prior table definitions are byte-for-byte preserved. The canonical schema, manual installer, fresh installer, feature mapping and HR administrator database diagnostics now cover 380 tables, 2,968 columns, 492 named indexes and 650 foreign-key column relationships. The 75-screen registry remains unchanged.

## Installation

1. Back up the configured database with `BACKUP_MYSQL.bat` and verify the backup independently.
2. Run `INSTALL_FULL_MYSQL_SCHEMA.bat` and enter the exact existing database name at the confirmation prompt. Do not reset or remove MySQL volumes. The installer creates missing tables and may apply reviewed earlier additive repairs. For a database already at the 330-table release, a DBA may instead explicitly select the application database and execute `database/33_ENTERPRISE_WORKFLOW_DATA_ADD_ONLY.sql` without `--force`. The migration contains only `CREATE TABLE IF NOT EXISTS` statements. DDL auto-commits, so a failure can leave a partial installation; inspect and retry after correcting the problem.
3. Run `CHECK_MODULE_MYSQL.bat --live` and `CHECK_FULL_MYSQL_SCHEMA.bat` against the configured database.
4. Start the application using `START_DOCKER_FULL.bat` if needed.

For a new database, `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` creates a new `sass_hrm` database and refuses an occupied name. For a different new name use `python scripts/prepare-mysql-install.py --database sass_hrm_new --output fresh.sql`. The application continues to use one configured MySQL database.

## Data model and limitations

`database/ENTERPRISE_WORKFLOW_DATA_MAP.json` contains the 50 new tables and feature/parent mapping. The full table inventory, module plans and static SQL-reference coverage report have been regenerated. New parent links are nullable with `ON DELETE SET NULL` to avoid introducing new restrictive parent deletion constraints; this does not change existing foreign keys. Application-level cleanup, privacy and retention policies are required for detached records. Composite uniqueness applies to non-null linked keys; ownership and active-link requirements must be enforced by future workflows. The new tables contain no seeded rows, credential material or raw biometric templates. File metadata does not implement file upload, scanning or storage; audit and confirmation records do not implement authentication or authorization. Scheduling, payroll rules, reporting, AI and other operations require their own service logic and tests before use. Do not populate the new foundations in production until those workflows are implemented.

## Verification

Offline checks passed for schema/install parity, original 330-table preservation, dependency order, parent-column types, new add-only migration, full inventory, module mapping, named fresh database installer, simulated read-only MySQL metadata checks and historical additive migrations. Run `python server/enterprise_workflow_data_test.py` and `python server/enterprise_feature_data_test.py` for the new and previous expansion tests. No live MySQL, API, browser, or Windows Docker execution was performed. Existing production records were not accessed or modified.

Known inherited issue: `scripts/verify-saritha-merge.py` fails its historical 105-table baseline hash assertion at `documents` in both the 330-table input and the 380-table output. Direct comparison also identifies pre-existing hash differences for `employees` and `leave_entitlements`. The historical hash file is not rewritten to hide this mismatch; the old document definition is unchanged by migration 33. The earlier total-table coverage assertion was refreshed, but the historical hash mismatches remain unresolved. Review historical merge evidence separately before relying on that audit.
