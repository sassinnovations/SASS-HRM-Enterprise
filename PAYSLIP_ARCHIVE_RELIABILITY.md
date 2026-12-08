# Monthly & yearly payslip archive — reliability update

Base: SASS_HRM_ENTERPRISE_PAYSLIP_EMPLOYEE_SELECTOR_FIX.zip.
- Replaced the payroll-workbench component remount on run changes with a refresh trigger, retaining employee, search, year and month selection when the employee remains available.
- Roster reload failures retain the selected ID for retry, but hide salary details until the roster is successfully verified. Download errors are separate from archive-loading errors.
- After selecting an employee, the archive offers current year, previous five years, next year, and any older/newer published years. All 12 months are available even when no published salary exists. Empty totals display a dash instead of implying zero salary; downloads are disabled for empty years.
- Search accepts multiple name/code terms, keeps the selected employee visible, and has a clear-search action.
- Existing HR-only roster and published-only document APIs, logo settings, salary correction controls and all SQL definitions are unchanged.

Verification: `server/payroll_documents_test.py` passed in isolated SQLite; `node web/tests/payslip-archive-view.test.cjs` passed; frontend syntax results are in verification_archive_reliability. The helper tests do not exercise React rendering or browser interaction. Live MySQL, frontend production build, and deployed browser tests not run. No production data changed.

Deploy in staging: back up MySQL, retain deployment configuration and existing MySQL volume, rebuild backend/frontend together, open Payroll Workbench or Payslip Archive as administrator. Select an employee without a published run, choose a year, confirm empty months and disabled downloads, then publish a verified payroll run and confirm that selection remains and downloads become available. No schema migration is required.
