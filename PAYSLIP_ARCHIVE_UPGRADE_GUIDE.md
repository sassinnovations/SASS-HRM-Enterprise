# Monthly & yearly payslip archive upgrade

Base: SASS_HRM_ENTERPRISE_PAYROLL_BRANDING_EDIT_DELETE.zip.

## Use
Open Compensation → Payslip archive, or Payroll Processing Workbench → Monthly & yearly payslip archive. HR administrators can search employees by name/code and choose any non-deleted employee, including employees without salary packages or published records. Former employees with published records remain available for historical access. Employees see only their own published records. Choose a calendar year and optionally filter the month. The annual summary always includes all published months in the selected year, even when the month filter is active. Missing months display Not published and no fabricated amounts. Earnings include reimbursements, matching the annual document.

Download individual monthly PDF or editable DOCX, annual PDF or DOCX, or a ZIP of all published monthly PDF and DOCX files for that employee/year. HR administrators can independently choose a published month or year and PDF, Word or both for company-wide ZIP exports (existing limit: 500 employees per export). New downloads use current payroll branding, including the uploaded original SASS logo by default; existing downloaded files are not changed.

## Persistence and security
Existing pay_runs_v2 and pay_items_v2 published snapshots are the archive source. No database migration or schema reset is required. No historical pay records are modified. The archive does not provide destructive edit/delete of published records; correct drafts through the existing workbench. Older legacy payroll rows remain in the separate Historical payslips view and are not silently included in published annual totals. Annual documents are calendar-year salary statements, not Form 16.

New routes: GET /api/payroll-v2/payslip-archive-periods (admin only); GET /api/payroll-v2/employee-payslip-bundle/{employee_id}/{year}/{kind} (owner or admin, pdf/docx/both). The existing archive index includes total_earnings, reimbursements and published_at with private no-store caching. The existing monthly and annual company-wide ZIP routes remain in use. Documents are generated on demand rather than stored as separate file blobs.

## Verification
Eight targeted isolated backend scripts passed (see verification_payroll_archive/), including multiple months, missing months, reimbursements, draft/review exclusion, employee isolation, logo preservation and archive ZIP formats. 74 TypeScript source files passed syntax transpilation. Static inventory refreshed: 380 tables, 75 representative feature contracts, 568 API registrations. No production MySQL, full frontend build, browser workflow, or complete regression suite was executed. Existing historical limitations remain. Test in staging first and preserve the MySQL volume.
