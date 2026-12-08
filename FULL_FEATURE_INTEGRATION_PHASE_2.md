# SASS HRM Enterprise — Feature / MySQL integration, phase 2

## Scope and release status

This release extends the previous feature integration ZIP. The canonical MySQL 8.4 schema is unchanged: 380 tables, 2,968 columns, 492 named indexes and 650 foreign-key relationships. No production employee, candidate, document or payroll records were modified. The release is not a complete end-to-end certification.

- 75 registered screen contracts have a representative GET endpoint. 76 frontend URL/page registrations passed static checks.
- 529 API method/path registrations; no duplicate method/path found in the static inventory.
- 172 tables have detected static SQL references (including fixture/DDL references); 208 do not. A static reference is not proof of operational persistence.
- 12 explicitly implemented extension workflows, including the four from the previous release. 209 tables remain classified as foundations requiring domain-specific workflow review. Other legacy workflows also need full operational review; these numbers do not imply that all other tables work.

## Eight additional integrations

| Page | MySQL table | Function and constraints |
| --- | --- | --- |
| Company setup & import | organization_cost_centers | HR administrator CRUD, department parent, unique cost center code, active flag. |
| Company setup & import | organization_work_locations | HR administrator CRUD, office parent, unique location code within office, validated IANA timezone. |
| Organization settings | organization_business_calendar_rules | HR administrator CRUD, office parent, ISO weekdays (1 Monday–7 Sunday), effective date, duplicate prevention. |
| Project timesheets | project_timesheet_billing_codes | HR administrator CRUD, active project parent, unique billing code, billable/active flags. |
| Learning & training | training_course_learning_units | HR administrator CRUD, course parent, numbered units, required flag, estimated duration, protection against deleting or renumbering units with recorded progress. |
| Learning & training | training_enrollment_unit_progress | Employee self-reported progress for their own enrollment, HR-admin maintenance, course and enrollment scoping, percentage validation and timestamps; required-unit completion gate in the existing enrollment status API. Historical completed enrollments are not retroactively recalculated. |
| Products | product_version_release_checklists | HR administrator CRUD subject to release state. Pending/failed checks block transitioning an existing planned version to released; released/retired checklists are immutable. An existing waived check is preserved. Direct creation of a released version retains legacy behavior, and a planned version with no checklist can still be released. |
| Projects | project_milestone_dependency_links | HR administrator CRUD, same-project predecessor, cycle prevention, linked milestone deletion protection. No automatic scheduling or lag enforcement. |

All seven new register editors use fixed allowlisted SQL table/column names, parameterized values, parent scope, input validation, audited transactions and confirmed deletions. The progress workflow is not a generic CRUD editor: it uses enrollment-scoped read/update operations and retains its row on reset. Only the HR admin role may edit the seven registers. Progress may be edited by the enrollment owner or HR admin. A course without configured required units retains the previous completion behavior. Completion records are self-reported, not proof of professional certification. Office deletion now refuses linked work locations or calendar rules.

The cost center, work location, calendar and billing-code registers are not yet automatically consumed by payroll, employee assignment, leave/attendance or invoice calculation engines. Milestone dependencies are a register, not a scheduling engine. Existing records with nullable/orphaned parent IDs are not repaired or reassigned by this release. All 380 schema definitions are unchanged.

## Verification performed in the build environment

Passed: `feature_records_test.py`, `feature_records_extended_test.py`, `training_unit_progress_test.py`, `feature_screen_integrations_test.py`, `consolidated_catalog_crud_test.py`, `organization_settings_v26_test.py`, `database_workflow_integration_test.py`, `mysql_connection_audit_test.py`, `mysql_schema_status_test.py`, `mysql_sql_compat_test.py`, `route_audit_test.py`, `full_mysql_schema_test.py`, six unit tests in `module_mysql_provisioning_test`, `enterprise_feature_data_test`, `enterprise_workflow_data_test`, static page/routing/API inventory and database inventory checks. The route audit made 362 role-scoped calls across 181 legacy GET endpoints (expected forbidden responses permitted). The new parameterized endpoints were exercised by the dedicated feature tests. New workflows were tested against isolated SQLite, not a live MySQL instance. MySQL schema probes were simulated. Modified TSX files passed TypeScript transpilation syntax checks; complete type checking/bundling/browser validation was not possible because offline npm restoration failed (`ENOTCACHED` for Vite 5.4.21). No Docker/MySQL server or PyMySQL driver was available. Historical merge audit hash mismatches inherited from the previous package remain unresolved. The full repository test suite was not run.

## Deployment and verification

1. Back up the current MySQL database using `BACKUP_MYSQL.bat`. Verify the backup. Copy existing environment configuration securely to the extracted project; preserve the existing Docker named volume and Compose project name. Do not use `down -v` or reset the volume. Use a staging clone first.
2. Install backend dependencies in a local test environment using `python -m pip install -r server/requirements.txt`. Run `VERIFY_FULL_FEATURE_INTEGRATION.bat` from the project root. These tests use isolated test databases or fake MySQL metadata; they are not live checks.
3. If tables are missing from the existing schema, run `INSTALL_FULL_MYSQL_SCHEMA.bat` after reviewing its configuration and backup. No additional DDL is necessary if the previous 380-table schema is installed.
4. Run `START_DOCKER_FULL.bat` to rebuild/start the backend and frontend with the preserved MySQL volume.
5. Run `CHECK_ALL_DATABASE_CONNECTIONS.bat`. This is a read-only table-access and schema audit, not a write test. In the HR admin interface use Administration settings center → Full MySQL integration inventory → Audit live MySQL.
6. On staging, create parent records for each new register, add/edit/reload/delete test records and check that denied users cannot view or mutate them. Test the release gate, cycle detection, training completion gate and office deletion guard. Restart the staging API and verify records persist in MySQL. Run `npm ci` and `npm run build` from `web` and exercise the corresponding pages in a browser before production rollout.

Audit files: `docs/FULL_INTEGRATION_AUDIT.json`, `docs/FULL_FEATURE_INTEGRATION_AUDIT.csv`, `docs/FULL_TABLE_INTEGRATION_AUDIT.csv`, `docs/FULL_API_HANDLER_AUDIT.csv`, `database/FEATURE_TABLE_COVERAGE.csv`, `database/MODULE_MYSQL_PLAN.json`. Regenerate source-only inventories with `python scripts/audit_feature_links.py`, `python server/database_feature_coverage.py`, and `python scripts/refresh-full-integration-audit.py`.
