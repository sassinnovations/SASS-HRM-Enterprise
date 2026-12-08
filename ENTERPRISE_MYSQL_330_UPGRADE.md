# SASS HRM Enterprise | 330-table MySQL expansion

This release expands the previous 290-table project by 40 new feature-specific schema foundations. All previous table definitions are preserved. Total: 330 tables, 2,613 columns, 409 named indexes and 573 foreign-key column relationships as counted by the bundled schema audit. The canonical 75-screen feature registry is unchanged.

## Installation

**Existing installation:** Back up and verify the backup with `BACKUP_MYSQL.bat` before installation. Run `INSTALL_FULL_MYSQL_SCHEMA.bat`, which uses the existing installer/verification flow. Do not delete or reset a MySQL volume. The new migration is `database/32_ENTERPRISE_FEATURE_DATA_ADD_ONLY.sql`; for a DBA using the MySQL client, select the existing application schema explicitly and execute that file without `--force`. It contains only `CREATE TABLE IF NOT EXISTS` statements. MySQL DDL auto-commits; a failed upgrade can leave some new tables installed. Review errors and rerun after repair; no rollback of the full batch is implied. Existing tables must already have their expected column types and keys.

**New installation:** `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` creates a new `sass_hrm` database and deliberately fails if that name already exists. For a different new database name, use `python scripts/prepare-mysql-install.py --database sass_hrm_new --output fresh.sql`. Configure the app to use that database. Do not create separate databases for every module: the app uses a single configured schema with shared relational keys.

**Verification:** `CHECK_MODULE_MYSQL.bat --live` checks the configured database; the existing HR-admin database status and coverage endpoints include the expanded inventory. `python server/enterprise_feature_data_test.py` runs the offline regression tests. `python tests/workspace_mysql_schema_smoke.py` requires a local MySQL 8.4 executable and uses an isolated temporary database; it was prepared but not executed in this environment.

## Coverage and limits

- `database/ENTERPRISE_FEATURE_DATA_MAP.json` lists all 40 new tables with feature keys and FK parents.
- `database/ALL_MYSQL_TABLES.csv` and `database/MODULE_MYSQL_PLAN.csv` / `.json` are refreshed.
- The existing application startup schema installer uses the expanded canonical DDL. The new schema foundations are included in HR-admin schema audits and module reports.
- No operational CRUD endpoints, UI screens, document object storage, MFA security mechanisms, tax calculators, biometric workflows, AI execution, or grant enforcement were added for these 40 new tables. Do not populate or use them until purpose-specific authorization, validation, retention and workflow logic are implemented. Foreign keys default to restricting deletion when child rows exist; future deletion flows must handle those dependencies. Product/project catalog subtype validation and noncyclic dependency validation require service logic.
- Offline checks passed: schema parity, inventory, FK parent types, module mapping, read-only metadata mock tests, named database installer, and historical additive migration checks. No live MySQL 8.4 instance, browser build or production API was available to verify. Existing production data was not accessed or altered.
