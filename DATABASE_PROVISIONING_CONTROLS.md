# SASS HRM Enterprise: Database provisioning

SASS HRM uses **one MySQL database** for all modules, not a separate database per feature. This release carries the complete **290-table, 2,331-column** schema. It does not prepopulate employees, passwords, candidates, or payroll records. Some tables support future workflows and their presence does not establish that a screen or API exists.

## Pick the right installation path

| Situation | Use |
| --- | --- |
| New manual setup, default name `sass_hrm` | Run `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` in the MySQL client. It requires a **new** database name and must stop on any error. Do not use `--force`. |
| New manual setup, custom name | Generate a SQL file offline: `python scripts/prepare-mysql-install.py --database sass_hrm_staging --output sass_hrm_staging_fresh.sql`. Review it, then apply it to the intended MySQL server (without `--force`). Set `MYSQL_DATABASE` to the same name for the app. |
| New Docker Compose setup | Use the regular project setup so MySQL creates the configured database and the API initializes its schema. Do not also run the fresh SQL against that existing database. |
| Existing installation | Back up the intended database and verify the backup. Start with the read-only audit. In staging, use the guarded update path after reviewing the missing tables/columns. Never run the fresh-install file or reset an existing volume. |

## Existing database checks

- For manually configured MySQL, run `python server/schema_audit.py --live` in the backend Python environment. This loads `server/.env` if present; explicit environment variables take precedence. The file-only modes do not read `.env`.
- Docker/Windows users can use the existing `INSTALL_FULL_MYSQL_SCHEMA.bat` **only after backing up and staging**. The installer now prompts for the exact database name and for `APPLY`, and refuses a different database. It can add missing tables/indexes and only those legacy columns the startup installer already supports (including the document deletion marker and leave category controls). Unknown missing columns still stop the repair. The existing work-email normalization and duplicate preflight still apply. MySQL DDL is not transactional; check restoration before applying updates.
- **Administration settings → Feature-to-database health** includes the current dependency lists for the five workspace pages.
- `CHECK_WORKSPACE_MYSQL.bat` checks 39 dependencies of the five workspace pages, including the organization profile time zone used by Calendar and Coverage. It checks whether required columns can be selected with zero rows; it does not retrieve employee records.
- For the offline package check, run `python scripts/prepare-mysql-install.py` with no arguments. It verifies that the server, application SQL and fresh-install SQL describe the same tables and indexes.

## Verification boundary

This package was checked offline and with isolated API tests. No live MySQL schema was created or altered for this delivery. For real verification, use a disposable MySQL instance and the included `tests/workspace_mysql_schema_smoke.py` plus normal application workflow tests. Do not point synthetic fixtures at a live database.
