# Phase 49 — Compensation management and settings

Base: Phase 48. The existing white/blue theme, background, sidebar, removed shared navigators, SQL schema files and existing payroll calculation workflow are preserved.

## New functionality

In **Compensation settings**, HR administrators can manage a searchable, paginated component catalog (earning, deduction, employer contribution). Add, select, edit, activate, retire and delete eligible unused inactive components. Code uniqueness is case-insensitive for newly entered codes. Linked catalog metadata is protected; create a replacement rather than rewriting historical definitions. Taxable is a planning flag only.

Select an employee by name/code and manage future-dated component planning assignments, including amount, three-letter currency code and effective date range. Add, select, edit and delete future records, with duplicate/overlap prevention and no changes to current or historical records. Inactive accounts cannot receive new assignments. Current organization date controls eligibility. Existing records can be viewed by HR only. Optimistic edit tokens, parameter binding, transactional writes and audit events are used. These planning records are **not** incorporated into the existing payroll calculation, salary package, tax calculation, funding or payslip generation process. No automatic money movement. A linked run-total record prevents deletion of a catalog item, but run-total generation itself is not implemented here.

New workflows use the existing `payroll_component_catalog` and `payroll_employee_components` tables. `payroll_run_component_totals` is referenced only for metadata/deletion protection. No SQL migrations added or changed.

## Verification

- Isolated SQLite API tests passed: catalog/assignment CRUD, search, HR-only access, active-employee validation, date and amount validation, overlap detection, stale updates, linked totals protection, historical protection, audit rollback, unchanged payroll run count.
- Four prior regression suites passed: Phase 48, Phase 46, extended feature-record CRUD, mocked MySQL structural audit. Two old count assertions were adjusted for the expanded inventory, not for changes to business behavior.
- Static page route check: 76 URLs. Static API/source inventories regenerated. Changed TypeScript files passed transpile-only syntax check, not full type checking or browser execution.
- Source inventory: 380 tables, 300 with detectable references, 80 without references; 138 implemented extension tables, 83 foundation-only tables, 865 API method/path registrations, 75 canonical feature contracts. Static references are not live database certification. One additional reference is deletion protection only.
- Live MySQL: not verified; no Docker or MySQL executable available. Production build: offline npm install failed (Vite 5.4.21 tarball not cached). Authenticated browser: not run. Full business CRUD across all modules: not certified. `PHASE49_CRUD_GAPS.csv` is a route-prefix estimate with targeted scope notes, not a runtime acceptance report.

## Local verification and upgrade

Back up existing MySQL and restore configuration into a separate extracted project. Never reset a populated volume. Use `START_DOCKER_FULL.bat` to rebuild. In a clean staging test copy without production server/.env, run `VERIFY_PHASE49.bat offline` and `VERIFY_PHASE49.bat disposable-mysql` (Docker Desktop and test dependencies needed). Run `VERIFY_PHASE49.bat build`, `VERIFY_PHASE49.bat mysql` and `VERIFY_PHASE49.bat browser` on a staging deployment. The browser check requires Playwright Chromium and an authorized staging account. `VERIFY_PHASE49.bat all` attempts all gates; full module CRUD remains uncertified. Only run isolated write tests on a disposable database.
