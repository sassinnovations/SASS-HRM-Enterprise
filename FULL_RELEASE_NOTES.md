# SASS HRM Enterprise White and Blue | Full checked release

This cumulative package adds [Employee Services view settings](EMPLOYEE_SERVICES_VIEW_SETTINGS.md) for Asset management, Products, Projects, Employee documents, Secure document vault, and Approval inbox. It retains the Workspace Workflows release, first-admin launcher, and visual fix for the **Create your account** page.

- All 290 MySQL table definitions, additive migrations, role-scoped workspace controls, Overview, Products and Projects, and the floating AI assistant remain included.
- Company Setup now hides HRIS import until it verifies MySQL and the matching API release.
- The signup form no longer has an inner outline or shadow. The outer panel, account-type cards, fields and approval requirements are unchanged.
- `CREATE_ADMIN.bat` checks the running full Docker stack and MySQL before prompting. It is only for the first administrator on an empty employee table. The password is entered privately and developer diagnostics are not granted by default.

## Update your existing installation

Back up your project and MySQL first. Extract this ZIP separately and merge its files into your configured project while keeping the existing `.env` files and database volume. **Do not rerun setup or reset MySQL.** Restart with the normal launcher for your installation. Read [Database provisioning controls](DATABASE_PROVISIONING_CONTROLS.md) before applying add-only schema changes. The new settings table is in migration 30.

Open `http://localhost:8000/api/ready` and run `CHECK_WORKSPACE_MYSQL.bat` for the read-only workspace data check. Open `http://localhost:5173` and refresh the page after rebuilding. If you already have an administrator, skip first-admin creation. If Windows still blocks the batch, leave Smart App Control enabled and follow your approved review process.

The source ZIP contains no production database, live configuration, credentials, or pre-created admin account. OpenAI chat and drafting are optional and still need a correctly configured server-side API key.

## What was checked

For this update, the production frontend build, isolated Python tests, frontend render checks, and offline MySQL schema comparisons were run. Live browser and MySQL behavior were not verified for the Employee Services settings update.
