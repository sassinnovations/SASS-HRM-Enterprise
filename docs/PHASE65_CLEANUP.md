# Phase 65 — Targeted feature and database removal

Base: Phase 64 (professional profile alignment and borderless calendar retained). No full database reset, no global theme change, no core module deletion.

## Removed scope

- Excel Data Center: per-module export cards and the “Find any HRM feature” directory. These were views over existing core modules, not dedicated stored datasets. Removed the directory response and individual generic workbook endpoint; kept the curated combined workbook, master catalog management and approved import workflows.
- Versioned HRIS column mapping templates (not the existing Employee HRIS import).
- Work authorization review and evidence registers, personnel actions, transfer execution, transfer handover checklists, transfer job history, employment contract version and renewal registers, employment letter and verification registers, emergency contacts, probation and follow-up reviews, professional certifications, educational qualifications, license renewals, position history and contact change reviews.
- Skill gap assessments and assessment sessions, department cost centers, office work locations and business calendar rules (separate from existing departments and offices).
- Policy exception requests and revision fingerprints (the policies, revision counters and acknowledgements remain).
- Saved aggregate report definitions, dependent schedules and run histories (normal reports and data quality checks remain).
- Onboarding equipment and orientation, request satisfaction and SLA pause register, exit interviews, knowledge transfer and access revocation, and HR task dependency links. Core onboarding, assets, service requests, offboarding clearance and HR tasks stay available.

The exact 37 tables removed from Phase 64 are listed in [PHASE65_RETIRED_TABLES.json](../database/PHASE65_RETIRED_TABLES.json). The current canonical MySQL schema has 319 tables, 2,465 columns and 522 foreign-key relationships. The 74 retained page contracts are unchanged. 71 dedicated HTTP method/path pairs are removed; 14 dedicated kinds on the generic record endpoints are disabled. Shared audit records, current employee department and job assignments, existing policy bodies and payroll information are preserved; previously executed personnel changes are not reversed. No other database tables are deleted.

## New installation

Use the existing setup instructions and current bundled schema. No cleanup command is required for a new, empty MySQL database. Do not point a fresh-install procedure at an existing database if it resets data.

## Existing MySQL installation (preserve records)

1. Stop the API and every app/database writer; keep MySQL running.
2. Take a full backup of the existing database and verify a restore in a separate staging database. Keep the old application and encrypted backup separately. Do not remove Docker volumes.
3. Configure the new project with the original working database environment variables. Use a migration account with SELECT, DROP, ALTER and DELETE rights, not a broad everyday application account.
4. Run the read-only plan first, using your exact database name:

   ```powershell
   python scripts/cleanup-retired-features.py --expected-database sass_hrm
   ```

5. Review the allowlist. This migration is cumulative with the prior Phase 62 cleanup. It will remove only retired tables that still exist and the two prior feature-specific settings when present. It checks for foreign keys from retained tables and aborts if found. MySQL DDL commits individually; rollback is by restoring the verified backup, not by a transaction.
6. Use `CLEANUP_RETIRED_FEATURES.bat` or run:

   ```powershell
   python scripts/cleanup-retired-features.py --expected-database sass_hrm --apply --backup-file "C:\\Backups\\verified-full.sql"
   ```

7. Restart the new app using the existing configuration; verify employee, department, attendance, payroll, recruitment, policy and onboarding flows. Run the offline and live schema checks using the intended database name. A test on an independent disposable MySQL database is available in `scripts/test-phase65-mysql.py --old-schema PATH_TO_PHASE64_SCHEMA`. It is not a command to run on the production HRM schema.

## Verification

Offline schema consistency, foreign keys, inventory, route audit and a synthetic authenticated SQLite API test passed. The synthetic test includes retired routes/kinds, policy editing, workbook downloads, planner settings, training enrollments, goals, and product/project creation. The live installation was not accessed, and a MySQL migration was not executed here. Historical release docs and tests referring to the retired features are historical, not a contract for this release. Do not use old version migration or tests to recreate retired objects.

Additional release checks passed: all 319 retained table definitions are byte-for-byte identical to Phase 64; exactly 37 table definitions were removed. Source coverage and inventory checks passed. The production React/TypeScript build passed. Authenticated browser smoke checks passed on 12 affected screens at desktop (1440px) and mobile (390px) sizes (24 checks). The synthetic API regression also tested task completion, onboarding completion, asset return, Request Desk resolution and the remaining offboarding clearance protection. These are targeted tests, not certification of all production workflows or the live MySQL environment.
