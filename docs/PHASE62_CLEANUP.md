# SASS HRM Main — Phase 62 targeted cleanup and reset

## Scope

This is a separate update of Phase 61. The request is to remove only the screenshot features and their dedicated database data, not to erase the organization or start over with empty employee records. The original background, theme and unified UI have not been replaced.

| Area | Removed | Retained |
| --- | --- | --- |
| Team leave planner | Department selector, Jump to month, Go, Current month and saved department preference | Previous/next month, coverage plans, holiday and assignment preferences, authorized coverage visibility |
| My workspace | Personal page display settings, per-page density overrides | Other account and workspace settings and shared UI sizing |
| Projects | Milestones, team allocations, milestone dependencies and billing code registers | Project catalog and timesheets |
| Products | Product versions and release checklist | Product catalog |
| Employee voice | Confidential resolution milestones | Voice cases and existing confidential case management |
| Training | Course units, learning unit progress, compliance reviews, certificate renewal reviews and prerequisites | Courses, enrollment and course completion |
| Performance | 1:1 conversation history and agenda, manual appraisal criterion notes, cycle rating labels, goal dependencies | Goals, goal progress journals, review cycles, appraisals and other retained performance functions |
| Payroll | Published payroll reconciliation, payment exceptions, deduction reviews, tax residency declarations, payroll tax document reviews, PF/ESI eligibility review registers | Salary packages, existing payroll calculations and published payslips |

The retired 1:1 page is removed. Goal-specific progress check-ins remain a different, retained feature. The legacy read-only department query for the planner remains API-compatible, but is not a UI filter or saved preference. Existing payroll protections, statutory calculation logic, access control and the shared audit log are not removed. Historical audit event metadata is retained.

## Database impact

The current fresh schema has **356 tables, 2,780 columns and 602 foreign-key relationships**. The exact 24 retired tables are recorded in [PHASE62_RETIRED_TABLES.json](../database/PHASE62_RETIRED_TABLES.json). They are no longer created by the current application or fresh installation SQL.

The explicit migration tool drops those dedicated tables in dependency order, removes the single saved planner department column, and deletes only the `page_display` module rows from the shared employee service view-settings table. No core employee, attendance, leave, payslip, recruitment, course or enrollment tables are dropped or cleared. The tool refuses an unexpected database or unexpected retained FK referencing a retired table. MySQL DDL commits individually; a backup is essential. The tool does not automatically run on app startup, so old data is not silently deleted.

## Upgrade an existing installation (Windows/Docker or native MySQL)

1. Keep the original Phase 61 ZIP and working files. Extract Phase 62 into a separate folder.
2. Stop the API and any other processes that write to the HRM database. Keep MySQL running. Do **not** run `docker compose down -v`, delete a MySQL volume, or run a full reset. Keep the original database connection details and Docker volume/project identity.
3. Create a **full** MySQL database backup, with routines and triggers if applicable. For the existing Docker installation, run `BACKUP_MYSQL.bat` from the original configured project directory. For native MySQL, use its normal full database backup procedure. Keep backups encrypted and out of the web directory. Validate a restore in an independent staging database and retain a copy of the original application/configuration for recovery.
4. Install the new backend's dependencies and configure the same existing database using the original working `.env` values (host, port, database, user and password). Existing explicit environment variables override .env values; verify they point to the intended database. The cleanup connection requires SELECT, DELETE, ALTER and DROP permissions on the target database. Use an authorized migration account rather than extending everyday application-account permissions.
5. From the Phase 62 project folder run the **read-only** plan first, replacing the example database name with the actual database name:

    ```powershell
    python scripts/cleanup-retired-features.py --expected-database sass_hrm
    ```

   Inspect the listed table names and settings. Test the plan and apply on a restored staging copy before applying to the existing database.
6. After reviewing the plan and verifying the full backup, explicitly apply the targeted cleanup:

    ```powershell
    python scripts/cleanup-retired-features.py --expected-database sass_hrm --apply --backup-file "C:\\HRM-backups\\your-verified-backup.sql"
    ```

   Alternatively run `CLEANUP_RETIRED_FEATURES.bat`, which offers the same read-only plan and requests explicit confirmation. The tool verifies the backup path is nonempty, **not** that the supplied file is restorable. That is the operator's responsibility. If the migration fails, stop and inspect the error. It can be rerun for partially retired objects once the issue is resolved, or the verified full backup can be restored using the original app.
7. Restart the Phase 62 backend/frontend against the existing MySQL volume. Verify your employee count, attendance, pay history and recruitment records. Check the 11 affected pages no longer show the retired controls or panels.

For a genuinely new database, use the standard setup scripts or cleaned SQL installer. Do not run the targeted destructive upgrade against an unrelated or empty database.

## Verification scripts

- `python server/mysql_feature_schema_integrity.py` checks current schema/fresh installer/inventory parity.
- `python scripts/check-feature-pages.py --csv` checks retained navigation.
- `python scripts/check-phase62-api.py` tests actual authentication, removed routes, cleaned SQLite schema and retained related CRUD on synthetic isolated data.
- After `npm ci` and `npm run build` in web, `python scripts/check-phase62-browser.py` runs the authenticated browser test (Playwright/Chromium required) on affected pages at desktop/mobile widths.
- `python scripts/test-phase62-mysql.py --old-schema PATH_TO_PHASE61/server/mysql_schema.sql` tests migration using **randomly named synthetic databases only** on an authorized test MySQL server specified by MYSQL_HOST, MYSQL_PORT, MYSQL_USER and MYSQL_PASSWORD. It compares all retained table contents before and after cleanup and checks a new installation. Do not use production credentials for test databases.

Older historical phase-specific tests and documents describe earlier feature sets. Tests of retired behavior or table totals are not current Phase 62 acceptance checks. Full CRUD regression for every retained module, external integrations, and your production MySQL deployment still require separate verification.

## Phase 62 verification results

Executed in an isolated development environment using synthetic data:

| Check | Result |
| --- | --- |
| TypeScript and Vite production build | Passed; Vite reports a large bundle warning |
| Frontend test files | Passed 13 tests |
| Current navigation and schema/inventory validation | Passed; 75 routes (including alias), 74 canonical features, 356 tables, 2,780 columns and 602 foreign keys |
| Authenticated browser tests | Passed all 22 page/viewport combinations (11 affected pages at 1440px and 390px); no uncaught UI or API 5xx errors |
| Authenticated API smoke | Passed removed-route, retained planner settings, course enrollment and completion, goal completion, project and product catalog tests |
| MySQL 8.4.13 upgrade on isolated synthetic Phase 61 data | Passed read-only planning, targeting 24 tables, retention of all nonretired table contents, repeated cleanup and reapplication of the current schema |
| MySQL 8.4.13 fresh schema | Passed creation of all 356 tables |
| Original backgrounds | No background/theme asset changes compared with Phase 61 |

No production database or real employee records were connected to or modified in these tests.
