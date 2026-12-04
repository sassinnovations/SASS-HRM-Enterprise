# Payroll Workbench: salary package conflict protection

Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_ADJUSTMENT_SAFETY.zip.

- Salary package save now locks the employee and package and checks expected_updated_at when supplied. Empty version means create only; nonempty means edit the specific version. The updated workbench sends it on every save and updates its token after success. Reload saved salary package refreshes the form and discards unsaved changes.
- Salary package and adjustment deletes from the workbench send the displayed version and reject stale records. Adjustment deletion locks the pay run first, then the salary package and adjustment, and refuses reviewed/published periods. Historical pay items are not removed by these operations.
- Existing integrations that omit the optional version field remain backward compatible; conflict protection is not mandatory for those clients.
- Existing schema, monthly/yearly archives, company branding and PDF/DOCX generators retained. No migration required. This release does not implement post-publication amendments or statutory payroll payments.

Verification: five isolated SQLite payroll backend tests, two frontend logic scripts and TypeScript syntax transpilation. See verification_payroll_package_safety/. Live MySQL, full browser/build, and full backend suite not run. The new concurrency test exercises SQLite, not MySQL. Docker unavailable in this environment.

To test, use a clean staging copy without server/.env. Run `python payroll_package_version_test.py` from server/ or VERIFY_PAYROLL_PACKAGE_SAFETY.bat from the root. Preserve existing deployment configuration and MySQL volumes when upgrading; back up first and rebuild with START_DOCKER_FULL.bat after staging tests.
