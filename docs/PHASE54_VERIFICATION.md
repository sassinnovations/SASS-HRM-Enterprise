# Phase 54: feature, settings, and connection verification

Base: the supplied SASS HRM Enterprise Phase 53 source. This is a source update for staging, not a production deployment. It does not add or replace database migrations, change branding, or modify existing HR records.

## What changed

- **Workspace connection recovery:** an unavailable API or malformed identity response does not sign out a user on reload. Retry rechecks the existing session and keeps the original page URL. A confirmed 401 still clears the session. Gateway errors raise a shared outage notice and a successful API response clears it. Cancelling a request does not report an outage.
- **Personal display settings:** unexpected API data no longer enables writes. After a reload, a form based on an older setting asks the user to use the latest value instead of overwriting it. Saves verify the returned value. No organization policies were changed.
- **Payroll and payslips:** fixed production TypeScript build failures. Run deletion still requires a current matching run/status and review token; published-run protection remains in place.
- **Audit data:** refreshed references for three existing manual integration-evidence records. Updated historical test expectations to agree with the current audit, which shows 145 implemented extensions and 76 foundation tables. Workflow and access assertions remain intact. Manual evidence is not automated synchronization.

## Verification evidence

- Static registry: **76 URLs** including one legacy alias, **75 canonical features**, **620 declared API method/path combinations**, and **41 frontend modules using shared transport**.
- Packaged MySQL structure: **380 tables and 2,968 columns**. The audit detects direct SQL references for 307 tables. These totals do not establish production table access or write coverage.
- Isolated SQLite: **472 read-only calls across 236 static API endpoints** as HR admin and employee; **120 shared frontend data-source calls** across HR admin, manager, and employee; personal display settings CRUD and stale-write guards for **74 canonical pages**, with the assistant excluded. The per-feature matrix records 225 representative calls: 189 successful reads and 36 expected permission denials. See PHASE54_FEATURE_API_SMOKE.csv.
- Checked the five workspace pages’ **39 schema dependencies** against the bundled schema and a simulated read-only MySQL connection. Validated payroll deletion protections through isolated backend regression.
- The production frontend build passed at the locked Vite 5.4.21 and TypeScript 5.9.3 versions.
- Six frontend checks cover connection behavior, settings response validation, account visibility, and payroll/payslip behavior.

- Backend regression scripts: **162 of 162 passed** in the isolated run and focused reruns. See PHASE54_BACKEND_TEST_STATUS.csv for individual results.

## What still needs staging

A route or fixture passing does not certify every write, settings combination, or permission edge case. This workspace did not verify real MySQL credentials and grants, SMTP sending, AI responses, biometric devices, or authenticated browser flows. The local Chromium launcher was missing its browser binary. Nothing was deployed and no production data was used.

1. Extract the ZIP to a separate staging directory. Keep the existing project, configuration, backups, and MySQL volumes. Do not run fresh-install SQL, volume reset commands, or setup against a populated database.
2. Build frontend and backend from the same checkout. In web, run npm ci and npm run build. Configure staging credentials outside the ZIP.
3. On the running staging stack, run VERIFY_PHASE52.bat mysql for a read-only MySQL schema/access check. Review findings without auto-applying migration or reset actions.
4. In a clean copy with Chromium and Python Playwright installed, build the frontend and run python scripts/check-phase54-browser.py. This uses synthetic roles and SQLite. Rehearse sign-in, team leave settings, request shortcuts, inbox, calendar, security, HRIS, employee document upload, and payroll review on staging with test accounts.
5. Separately verify staging SMTP, AI, and biometric connectors with approved test destinations and synthetic data. Do not attach secrets or employee records to a support message.

To reproduce the per-feature matrix: python scripts/check-feature-runtime-phase54.py --csv docs/PHASE54_FEATURE_API_SMOKE.csv.
