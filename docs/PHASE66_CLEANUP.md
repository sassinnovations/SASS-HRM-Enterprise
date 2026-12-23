# SASS HRM Phase 66 — Targeted removal

Base: Phase 65. Remove only the eight screenshot add-ons, their records, dedicated routes, UI panels and schema declarations. The main screens, theme, profile layout, calendar and other functionality remain unchanged.

| Removed add-on | Dedicated MySQL table |
| --- | --- |
| Missing punch case register | attendance_missing_punch_cases |
| Manual punch approval register | attendance_manual_punch_approvals |
| Roster change review | attendance_roster_change_reviews |
| Employee availability windows | shift_employee_availability_windows |
| Historical payslip dispute register | payslip_employee_dispute_requests |
| Benefit eligibility rules | benefit_plan_eligibility_rules |
| Benefit enrollment history | benefit_enrollment_change_events |
| Internal mobility applications | employee_internal_mobility_applications |

The core Attendance Corrections approval workflow continues to write attendance records. Normal shift templates, assignments and shift request operations remain. The historical payslips themselves remain. Benefit plans, enrollments, cancellation, re-enrollment and HR verification (separate benefit_verification_events table) remain; only the supplemental enrollment-change event history is retired. Recruitment jobs, candidates, career plans and timesheet revision history remain. Core audit records are retained.

The cleaned canonical MySQL schema contains **311 tables, 2,394 columns and 500 foreign-key relationships**; exactly eight table definitions were removed from the Phase 65 schema. The other 311 table definitions are byte-for-byte identical. Nineteen dedicated method/path pairs were removed and two retired kinds on shared FeatureRecords endpoints are rejected. All CSS is unchanged.

## Existing MySQL installation: preserve core data

1. Stop the API and every app/database writer; keep MySQL running. Make and verify a full backup in a separate staging database. Keep the old app/configuration and encrypted backup. Never delete Docker volumes or reset the database.
2. Extract this project and configure it with the existing working database environment values. Use an authorized migration account for SELECT, DROP, ALTER and DELETE. Verify the exact database name.
3. Run the read-only migration plan, substituting your database name:

   ```powershell
   python scripts/cleanup-retired-features.py --expected-database sass_hrm
   ```

4. Review the allowlist. This migration is cumulative with Phase 62 and Phase 65 and only removes those previously approved feature tables/settings if still present plus the eight newly retired tables. It refuses unexpected cross-database or retained-table foreign keys, verifies counts of all retained tables, and uses normal foreign-key enforcement. MySQL DDL commits individually; a verified backup is essential.
5. Run `CLEANUP_RETIRED_FEATURES.bat` or explicitly apply the migration after reviewing the plan:

   ```powershell
   python scripts/cleanup-retired-features.py --expected-database sass_hrm --apply --backup-file "C:\\Backups\\verified-full.sql"
   ```

6. Restart the application with its existing configuration. Verify all core records and normal workflows in the intended installation. For a fresh installation, the cleaned schema already excludes the retired tables; no destructive cleanup is necessary.

## Release checks

- MySQL bundled schema, canonical definition parity, foreign keys, dependency maps and static source coverage passed.
- Production TypeScript/React build passed.
- Authenticated API tests using a temporary synthetic SQLite database passed: retired routes/kinds rejected; attendance correction and approval, overtime review, shift assignment, historical payslip reading, benefit enrollment/verification/cancellation/re-enrollment, recruitment jobs, career plan access, timesheet history, and prior Phase 65 regression checks passed.
- Authenticated browser smoke checks passed on nine pages (corrections, shifts, payroll archive, benefits, career, timesheets, attendance, payroll workbench, recruitment) on desktop and mobile (18 checks).
- Migration safety simulation using Phase 65 schema metadata passed: 311 identical retained definitions, read-only dry run, exact allowlist, wrong database and unexpected FK rejection, retained synthetic row count preservation, and idempotence.

No live MySQL database was accessed. These checks are not exhaustive production certification. An actual isolated MySQL upgrade/fresh install test is provided as `scripts/test-phase66-mysql.py --old-schema PATH_TO_PHASE65_MYSQL_SCHEMA`, to be run with an independent test MySQL server. Do not run it against the production HRM server. Some historical feature-specific tests and release guides refer to retired functionality and are retained for reference; the current Phase 66 regression checks supersede them.
