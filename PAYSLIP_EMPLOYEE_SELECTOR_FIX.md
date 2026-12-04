# Payslip archive — employee selector fix

Base: SASS_HRM_ENTERPRISE_PAYSLIP_ARCHIVE_UPGRADE.zip.

## Root cause and changes
- The existing GET /api/payroll-v2/payslip-employees query joined only published pay runs, so the selector could be empty even when the HRIS employee directory contained employees.
- It now returns the employee roster including active and inactive non-deleted employees with or without salary packages or published payslips. Former deleted accounts remain listed only if they have published history (preserving the old archive behavior). The `has_published` and `active` flags describe availability; no salary amounts are included in the roster response. Admin-only authorization is unchanged. Responses are private/no-store.
- The shared PayslipArchive component loads the roster and company-wide export periods independently. It displays loading, failure, empty directory and no published salary messages; employees remain selectable if the period lookup fails. Existing selections survive roster refresh when still valid. The selector supports name/code search. Both the Payroll Workbench and standalone archive use this component.
- Draft/reviewed records remain unavailable for archive downloads. No fabricated salary records, changes to salary calculations, logo changes or schema migrations.

## Verify
1. Sign in as HR administrator in staging, open Compensation → Payslip Archive or Payroll Processing Workbench → Monthly & yearly payslip archive.
2. Refresh payslip archive and search or choose an existing employee even before creating a payroll run. If there are no employees, add an employee in Employee HRIS first.
3. If no published records exist, the screen explains how to create, review and publish a payroll run. Once published, refresh and choose the year/month and download PDF or Word.
4. Sign in as an employee: only personal published salary records are available; no company-wide employee selector.

## Results
Four targeted backend scripts passed using isolated synthetic SQLite data, including roster before payroll, during draft and after publication; no-package and inactive employees; exclusion of deleted accounts without history; authorization and the existing document/branding tests. 74 TypeScript source files transpiled with zero syntax errors. Full frontend build, live browser behavior, and live MySQL not verified. See verification_archive_selector/ for logs. No production data was accessed or changed.

## Deployment
Back up MySQL, preserve your environment configuration and existing volume, replace source in a staging copy and rebuild backend and frontend together using the existing deployment instructions. No database migration is required for this fix.
