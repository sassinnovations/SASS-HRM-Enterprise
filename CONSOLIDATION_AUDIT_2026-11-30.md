# SASS HRM: consolidation and regression audit, 30 November 2026

This full package builds on the Employee Code Order release and retains permanent sign-in deletion, employee-code sorting, leave settings and upload-readiness checks.

## One place to do each job

| Workflow | Where to go now | What was retained |
|---|---|---|
| Edit company name, registered details, HR email and organization timezone | **Organization settings → Company identity** | Company setup links to this editor; the original MySQL/version safeguard added to the canonical editor. Existing stored profile and workspace defaults are unchanged. |
| Preview and commit employee CSV imports | **Company setup & HRIS import** | The data-quality page links to the same guarded importer and still owns quality findings, thresholds, and reviews. |
| Send invites, suspend/reactivate access and manage sign-in accounts | **Account provisioning** | Employee HRIS links there. HRIS still shows and sorts employee codes, and administrators can still edit HR records there. |
| Change your password | **My account security** | My settings links to it. The password-confirmation field and all-session sign-out are retained. |
| Support tickets and service requests | **HR Service Center** | Old Helpdesk bookmarks open the same queue. The two case types, tables, and permission checks remain distinct. |

Payroll processing and payslip history, document metadata and encrypted files, task templates and assigned tasks, and recruiting profiles and applications remain separate. They have different retention or access rules.

## Errors corrected

- Setup previously reported employee invitation email as ready with only an SMTP host and sender. Invitations, password resets and readiness now share validation and TLS delivery settings. A green readiness check confirms configuration is present, not that a message was delivered. Configure SMTP host, port, user, password, sender and `PUBLIC_APP_URL` (HTTPS in production) and test with a staging mailbox.
- My Profile once again reports the stored access tier, including HR Sub-Admin, without changing authorization. The data-quality assignment picker no longer offers inactive or deleted admin accounts.
- A late refresh from a previous session no longer updates the current workspace’s lists. Blank company identity values are rejected before saving.
- Refreshed the source inventories and the schema checker for the existing account deletion column: 288 tables and 2,323 columns. Restored Excel & module data center, Products and Projects to the shared feature inventory with the existing admin restrictions. The source inventory contains 76 known URLs (including one legacy Helpdesk alias), 75 canonical features, and 513 unique API method/path declarations.
- Removed an unused 29-title legacy candidate suggestions file from the ZIP. The dropdown still reads job roles from existing candidate records. No candidate or job data was removed.

## Rerun and deploy

- Use `CHECK_FULL_SYSTEM_AUDIT.bat` on Windows or `python scripts/test-consolidation.py` from the project root for source and isolated regression checks.
- Install the web dependencies, then run `npm --prefix web run build`, `node tests/consolidation_review.mjs`, and `node tests/employee_hris_code_order.mjs`.
- This consolidation adds no new migration beyond those already in the previous release. Before staging or production deployment, back up the existing MySQL data and preserve the volume and environment files. Do not reset volumes. Check the app with a live staging browser, MySQL, and test SMTP. The automated test suite uses disposable SQLite and mocked MySQL/SMTP; no live data or deployment was changed.
