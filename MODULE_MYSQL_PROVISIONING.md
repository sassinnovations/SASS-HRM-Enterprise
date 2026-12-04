# Latest expansion

See [330-table upgrade](ENTERPRISE_MYSQL_330_UPGRADE.md). Counts in earlier release notes are historical.

# SASS HRM — module database provisioning

The original 290-table schema is retained. No speculative or duplicate tables have been added. The new tools create the complete relational schema for a new database and audit representative dependencies for 75 canonical screens. The CSV and JSON plans cover 115 distinct representative tables; the full schema inventory covers all 290. 131 tables are classified as foundations, and the offline source scanner finds 160 tables with direct SQL references (overlap is possible). These counts are not workflow certifications.

## Existing installation (recommended)
1. Back up and verify restoration using the existing backup workflow. Keep the existing Docker volume.
2. Run `CHECK_MODULE_MYSQL.bat` for the offline module plan, or `CHECK_MODULE_MYSQL.bat --live` from a configured backend Python environment for read-only live checks. Alternatively use `python server/module_mysql_provisioning.py --live --expected-database sass_hrm`.
3. If there are missing tables, stage the existing guarded `INSTALL_FULL_MYSQL_SCHEMA.bat` procedure. It refuses unreviewed missing columns and prompts for the expected database and APPLY. See DATABASE_PROVISIONING_CONTROLS.md. Do not run fresh-install SQL on a populated database.
4. Repeat the live check and test authorized API/UI workflows. No table-count check certifies CRUD or permissions.

## New installation
Use existing Docker setup, or use a privileged provisioning account with the new CLI. Install backend requirements first. Example dry run:

```shell
python scripts/create-module-mysql-database.py --database sass_hrm_staging --user root
```

To actually create a NEW database, append `--confirm CREATE`. A password is requested securely (or set SASS_MYSQL_PROVISION_PASSWORD in the process environment). Default host/port are local 127.0.0.1:3307; use explicit flags for other endpoints. Do not use a remote non-TLS connection for credentials. This CLI creates the schema, not MySQL accounts/grants. Configure the normal least-privilege application account and MYSQL_DATABASE separately, then start the app to perform normal initialization. Alternatively import `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` into a new database using the MySQL client; do not use --force.

MySQL DDL is nontransactional. A failed fresh install may leave a partially created database. The CLI never drops it automatically. Check errors and inspect the database before retrying. Existing databases are refused by CREATE DATABASE without IF NOT EXISTS.

## Files
- `database/MODULE_MYSQL_PLAN.csv` and `.json`: module dependency plan.
- `database/ALL_MYSQL_TABLES.csv`: complete existing inventory.
- `server/module_mysql_provisioning.py`: offline/live report; optional --csv and --json exports must use new filenames.
- `scripts/create-module-mysql-database.py`: explicitly confirmed fresh provisioning.
- `server/module_mysql_provisioning_test.py`: isolated plan tests.

The global tax calculator has no persistent table mapped in the original contract. No unnecessary table was added. The audit uses representative dependencies only, and does not claim full persistence for any feature. No live MySQL instance was available during package preparation.
