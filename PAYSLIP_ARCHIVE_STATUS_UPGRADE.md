# Monthly & yearly payslip archive — employee filters and lifecycle status

Based on SASS_HRM_ENTERPRISE_PAYSLIP_ARCHIVE_RELIABILITY.zip.

- HR roster now includes department, with department and active/inactive filters alongside name/code search. Selected employees stay visible when filters change; Clear employee filters resets all filters.
- HR-only GET /api/payroll-v2/payslip-archive-status/{employee_id} returns month, run status and employee inclusion only. No draft pay amounts are returned. An employee not available to the archive returns 404; non-admins receive 403.
- Monthly table distinguishes No payroll run, Draft, Reviewed, Not included (run status), and Published. A published status without a loaded snapshot shows Published — refresh required; never enables downloads. Status loading/error is independent of published salary retrieval; if unavailable the archive retains the published-only view.
- Calendar year options include historical payroll run years. Annual totals, downloads and ZIP exports still use only published snapshots; branding and correction protections retained. Employees see their own published salary archive only.
- All original SQL files unchanged. No production data access or modifications.

Verification: payroll_documents_test.py passed using isolated SQLite, including status transitions, no-package employee, missing employee, role and no-store header tests; frontend helper test passed; changed TS/TSX syntax transpilation passed; refreshed static audit reports 380 tables, 75 feature contracts, 569 API registrations. Full frontend production build, deployed browser, live MySQL and full regression suite not run. This is not a claim of production certification.

Deployment: back up database, keep existing configuration and MySQL volume, rebuild frontend and backend together in staging. Open Compensation > Payroll Processing Workbench > Monthly & yearly payslip archive. Refresh archive, filter and choose an employee, select year, check statuses and download published records. No schema migration required.
