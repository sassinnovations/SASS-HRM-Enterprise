# Monthly payroll snapshot and payslip archive upgrade

Base: PAYROLL_WORKBENCH_PACKAGE_SAFETY release.

- The readiness API returns a SHA-256 preview token covering the month, mode, require-all option, computed salary snapshots and excluded active employee identities. The updated workbench supplies this token when creating a draft; changed preview inputs cause HTTP 409 without creating a run. Older API and scheduler clients may omit the token for compatibility. This is a preview consistency check, not proof of MySQL transaction isolation.
- Snapshot creation displays counts and totals, asks for confirmation when missing packages are allowed, opens the saved run on success, and provides a direct existing-run control. Readiness errors are displayed and global refresh refreshes the preview.
- The archive defaults to the latest year with a published record or an included HR-visible payroll run, including draft-only years. Explicit year selections are retained. HR sees annual month-status counts. Published-only document access and existing PDF/DOCX/ZIP export routes remain unchanged.
- No SQL files changed; no schema migration or reset is required. Existing published salaries are not modified. The underlying estimate engine still covers April 2026–March 2027; manual-only mode requires verified entries for other years.

## Verification
Five payroll backend regression scripts passed using isolated SQLite test databases. Two frontend helper test scripts passed. TypeScript transpilation checked all source files (not a production build or typecheck). See verification_payroll_snapshot_archive/ for logs. Live MySQL transactions, concurrent MySQL transactions, complete browser functionality, production build and the full repository regression suite were not run. Automatic scheduling and post-publication amendment workflows are unchanged.

## Deploy
Back up your MySQL database, retain existing deployment configuration and Docker volumes, extract to a staging copy, run targeted tests and build, then use START_DOCKER_FULL.bat according to the existing deployment guide. Do not reset the MySQL volume.
