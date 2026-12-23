# SASS HRM – consolidated release history

Historical source documentation retained for reference. Counts, instructions and verification claims belong to their original releases and may be obsolete. For current setup and verification use [the main guide](../README.md). Historical batch commands moved to `scripts/windows` can be run from that folder. Historical generated test logs were removed; they are not evidence of a current run.

## Document index

- [ACCOUNT_DELETION_VISIBILITY_FIX.md](#guide-account-deletion-visibility-fix)

- [ACCOUNT_PROVISIONING_PERMANENT_DELETE.md](#guide-account-provisioning-permanent-delete)

- [ACCOUNT_SECURITY_CONTROLS.md](#guide-account-security-controls)

- [ADMIN_SIGNIN_ADVANCED_REPORTING.md](#guide-admin-signin-advanced-reporting)

- [ADMIN_SIGNIN_REVIEW_UPGRADE.md](#guide-admin-signin-review-upgrade)

- [AI_ASSISTANT_V5_FUNCTION_UPGRADE_GUIDE.md](#guide-ai-assistant-v5-function-upgrade-guide)

- [AI_BOT_V7_PENDING_WORK_AND_RAG_IMPORT_GUIDE.md](#guide-ai-bot-v7-pending-work-and-rag-import-guide)

- [AI_BOT_V8_ALL_FEATURE_WORKFLOW_GUIDE.md](#guide-ai-bot-v8-all-feature-workflow-guide)

- [AI_BOT_V9_FEATURE_CONTROLS_RELEASE_GUIDE.md](#guide-ai-bot-v9-feature-controls-release-guide)

- [AI_FLOATING_WINDOW_RELEASE_GUIDE.md](#guide-ai-floating-window-release-guide)

- [ALL_MODULE_SETTINGS_AND_WORKFLOWS.md](#guide-all-module-settings-and-workflows)

- [ASSET_INVENTORY_MYSQL_CONNECTIVITY_PHASE33.md](#guide-asset-inventory-mysql-connectivity-phase33)

- [ASSET_MANAGEMENT_UPGRADE_GUIDE.md](#guide-asset-management-upgrade-guide)

- [ATTENDANCE_BIOMETRIC_INSTALL_GUIDE.md](#guide-attendance-biometric-install-guide)

- [ATTENDANCE_DEVICE_OPERATIONS_MYSQL_CONNECTIVITY_PHASE39.md](#guide-attendance-device-operations-mysql-connectivity-phase39)

- [ATTENDANCE_EVIDENCE_MYSQL_CONNECTIVITY_PHASE30.md](#guide-attendance-evidence-mysql-connectivity-phase30)

- [CANDIDATE_SEARCH_ZERO_ROLES_RELEASE_GUIDE.md](#guide-candidate-search-zero-roles-release-guide)

- [CAREER_PRIVACY_MYSQL_CONNECTIVITY_PHASE28.md](#guide-career-privacy-mysql-connectivity-phase28)

- [COMPANY_HRIS_COMPLETE_MANAGEMENT_UPGRADE.md](#guide-company-hris-complete-management-upgrade)

- [COMPANY_HRIS_IMPORT_SAFETY_UPGRADE.md](#guide-company-hris-import-safety-upgrade)

- [COMPANY_HRIS_SETUP_UPDATE_GUIDE.md](#guide-company-hris-setup-update-guide)

- [CONSOLIDATION_AUDIT_2026-11-30.md](#guide-consolidation-audit-2026-11-30)

- [CONSOLIDATION_RELEASE_NOTES.md](#guide-consolidation-release-notes)

- [COUNTRY_TAX_CALCULATOR_INSTALL_GUIDE.md](#guide-country-tax-calculator-install-guide)

- [COUNTRY_TAX_REFERENCE_HISTORY_UPGRADE.md](#guide-country-tax-reference-history-upgrade)

- [COVERAGE_PLANNER_CONTROLS.md](#guide-coverage-planner-controls)

- [COVERAGE_SERVICE_MYSQL_CONNECTIVITY_PHASE32.md](#guide-coverage-service-mysql-connectivity-phase32)

- [DATABASE_266_FEATURE_CONNECTIVITY_GUIDE.md](#guide-database-266-feature-connectivity-guide)

- [DATABASE_266_INTEGRATION_REPORT.md](#guide-database-266-integration-report)

- [DATABASE_CONNECTION_AUDIT_REPORT.md](#guide-database-connection-audit-report)

- [DATABASE_CONNECTION_VERIFICATION_GUIDE.md](#guide-database-connection-verification-guide)

- [DATABASE_PROVISIONING_CONTROLS.md](#guide-database-provisioning-controls)

- [DOCUMENT_PAYROLL_MYSQL_CONNECTIVITY_PHASE29.md](#guide-document-payroll-mysql-connectivity-phase29)

- [EMPLOYEE_DIRECTORY_CODE_EDIT_GUIDE.md](#guide-employee-directory-code-edit-guide)

- [EMPLOYEE_DOCUMENTS_EDIT_DELETE.md](#guide-employee-documents-edit-delete)

- [EMPLOYEE_DOCUMENTS_LAYOUT_UPDATE.md](#guide-employee-documents-layout-update)

- [EMPLOYEE_DOCUMENT_ATTACHMENTS.md](#guide-employee-document-attachments)

- [EMPLOYEE_HRIS_CODE_ORDER.md](#guide-employee-hris-code-order)

- [EMPLOYEE_SERVICES_VIEW_SETTINGS.md](#guide-employee-services-view-settings)

- [ENTERPRISE_MYSQL_330_UPGRADE.md](#guide-enterprise-mysql-330-upgrade)

- [ENTERPRISE_MYSQL_380_UPGRADE.md](#guide-enterprise-mysql-380-upgrade)

- [ENTERPRISE_WHITE_RELEASE_NOTES.md](#guide-enterprise-white-release-notes)

- [EXCEL_MODULE_DATA_CENTER_RELEASE_GUIDE.md](#guide-excel-module-data-center-release-guide)

- [EXPENSES_CLAIMS_RELEASE_REPORT.md](#guide-expenses-claims-release-report)

- [EXPENSES_CLAIMS_UPGRADE_GUIDE.md](#guide-expenses-claims-upgrade-guide)

- [FEATURES_DATABASE_UNIFICATION_REPORT_2026-11-24.md](#guide-features-database-unification-report-2026-11-24)

- [FEATURE_AUDIT_AND_CONSOLIDATION_REPORT.md](#guide-feature-audit-and-consolidation-report)

- [FEATURE_CONSOLIDATION_DEPLOYMENT_GUIDE.md](#guide-feature-consolidation-deployment-guide)

- [FINANCIAL_EXIT_MYSQL_CONNECTIVITY_PHASE25.md](#guide-financial-exit-mysql-connectivity-phase25)

- [FOLLOWUP_MYSQL_CONNECTIVITY_PHASE21.md](#guide-followup-mysql-connectivity-phase21)

- [FRONTEND_BUILD_VERIFICATION_README.md](#guide-frontend-build-verification-readme)

- [FRONTEND_LAYOUT_UPDATE.md](#guide-frontend-layout-update)

- [FRONTEND_MYSQL_BROWSER_VERIFICATION_README.md](#guide-frontend-mysql-browser-verification-readme)

- [FRONTEND_UPLOAD_MERGE_NOTES.md](#guide-frontend-upload-merge-notes)

- [FULL_FEATURE_INTEGRATION_PHASE_10.md](#guide-full-feature-integration-phase-10)

- [FULL_FEATURE_INTEGRATION_PHASE_11.md](#guide-full-feature-integration-phase-11)

- [FULL_FEATURE_INTEGRATION_PHASE_2.md](#guide-full-feature-integration-phase-2)

- [FULL_FEATURE_INTEGRATION_PHASE_3.md](#guide-full-feature-integration-phase-3)

- [FULL_FEATURE_INTEGRATION_PHASE_4.md](#guide-full-feature-integration-phase-4)

- [FULL_FEATURE_INTEGRATION_PHASE_5.md](#guide-full-feature-integration-phase-5)

- [FULL_FEATURE_INTEGRATION_PHASE_6.md](#guide-full-feature-integration-phase-6)

- [FULL_FEATURE_INTEGRATION_PHASE_7.md](#guide-full-feature-integration-phase-7)

- [FULL_FEATURE_INTEGRATION_PHASE_8.md](#guide-full-feature-integration-phase-8)

- [FULL_FEATURE_INTEGRATION_PHASE_9.md](#guide-full-feature-integration-phase-9)

- [FULL_FEATURE_INTEGRATION_UPGRADE.md](#guide-full-feature-integration-upgrade)

- [FULL_RELEASE_NOTES.md](#guide-full-release-notes)

- [GLASSY_DASHBOARD_RELEASE_NOTES.md](#guide-glassy-dashboard-release-notes)

- [GOVERNANCE_CONTROLS_MYSQL_CONNECTIVITY_PHASE37.md](#guide-governance-controls-mysql-connectivity-phase37)

- [HR_DATA_QUALITY_IMPORT_UPGRADE_GUIDE.md](#guide-hr-data-quality-import-upgrade-guide)

- [HTTP_500_TROUBLESHOOTING_GUIDE.md](#guide-http-500-troubleshooting-guide)

- [IMPORT_PRIVACY_CONTROLS_MYSQL_CONNECTIVITY_PHASE38.md](#guide-import-privacy-controls-mysql-connectivity-phase38)

- [INBOX_CONTROLS.md](#guide-inbox-controls)

- [JD_ATS_FEATURE_AND_TEST_REPORT.md](#guide-jd-ats-feature-and-test-report)

- [JD_IMPORT_AND_ATS_MATCHING_UPGRADE_GUIDE.md](#guide-jd-import-and-ats-matching-upgrade-guide)

- [LEARNING_POLICY_MYSQL_CONNECTIVITY_PHASE27.md](#guide-learning-policy-mysql-connectivity-phase27)

- [LEAVE_AND_SIGNIN_MYSQL_REPORTING.md](#guide-leave-and-signin-mysql-reporting)

- [LEAVE_CATEGORY_RELEASE_NOTES.md](#guide-leave-category-release-notes)

- [LEAVE_MANAGEMENT_RELEASE_NOTES.md](#guide-leave-management-release-notes)

- [LEAVE_POLICY_CONTROLS.md](#guide-leave-policy-controls)

- [LIFECYCLE_COMPLIANCE_MYSQL_CONNECTIVITY_PHASE23.md](#guide-lifecycle-compliance-mysql-connectivity-phase23)

- [MODULE_CONTROLS_RELEASE.md](#guide-module-controls-release)

- [MODULE_MYSQL_PROVISIONING.md](#guide-module-mysql-provisioning)

- [MODULE_SETTINGS_RELEASE.md](#guide-module-settings-release)

- [MYSQL_237_TABLE_RELEASE_REPORT.md](#guide-mysql-237-table-release-report)

- [MYSQL_237_TABLE_UPGRADE_GUIDE.md](#guide-mysql-237-table-upgrade-guide)

- [MYSQL_263_TABLES_RELEASE_REPORT.md](#guide-mysql-263-tables-release-report)

- [MYSQL_263_TABLES_UPGRADE_GUIDE.md](#guide-mysql-263-tables-upgrade-guide)

- [MY_CALENDAR_CONTROLS.md](#guide-my-calendar-controls)

- [OFFICIAL_DETAILS_ALL_ROLES_RELEASE_GUIDE.md](#guide-official-details-all-roles-release-guide)

- [OFFICIAL_WORK_DETAIL_REQUEST_DELETE.md](#guide-official-work-detail-request-delete)

- [OPERATIONAL_EVIDENCE_MYSQL_CONNECTIVITY_PHASE26.md](#guide-operational-evidence-mysql-connectivity-phase26)

- [OPERATIONAL_LIFECYCLE_MYSQL_CONNECTIVITY_PHASE24.md](#guide-operational-lifecycle-mysql-connectivity-phase24)

- [ORGANIZATION_CONTROLS_RELEASE.md](#guide-organization-controls-release)

- [OUR_ORGANIZATION_UPGRADE_GUIDE.md](#guide-our-organization-upgrade-guide)

- [PAYROLL_ATTENDANCE_MYSQL_CONNECTIVITY_PHASE22.md](#guide-payroll-attendance-mysql-connectivity-phase22)

- [PAYROLL_BRANDING_AND_CORRECTIONS_GUIDE.md](#guide-payroll-branding-and-corrections-guide)

- [PAYROLL_CONNECTED_WORKFLOW_AUDIT.md](#guide-payroll-connected-workflow-audit)

- [PAYROLL_MONTHLY_YEARLY_DOCUMENTS_GUIDE.md](#guide-payroll-monthly-yearly-documents-guide)

- [PAYROLL_SNAPSHOT_ARCHIVE_UPGRADE.md](#guide-payroll-snapshot-archive-upgrade)

- [PAYROLL_WORKBENCH_ADJUSTMENT_SAFETY.md](#guide-payroll-workbench-adjustment-safety)

- [PAYROLL_WORKBENCH_FIX_REPORT.md](#guide-payroll-workbench-fix-report)

- [PAYROLL_WORKBENCH_LAYOUT_UPGRADE.md](#guide-payroll-workbench-layout-upgrade)

- [PAYROLL_WORKBENCH_PACKAGE_SAFETY.md](#guide-payroll-workbench-package-safety)

- [PAYROLL_WORKBENCH_READINESS_UPGRADE.md](#guide-payroll-workbench-readiness-upgrade)

- [PAYROLL_WORKBENCH_RECALCULATION_SAFETY.md](#guide-payroll-workbench-recalculation-safety)

- [PAYROLL_WORKBENCH_ROSTER_ROUNDING_FIX.md](#guide-payroll-workbench-roster-rounding-fix)

- [PAYROLL_WORKBENCH_UPGRADE_GUIDE.md](#guide-payroll-workbench-upgrade-guide)

- [PAYSLIP_ARCHIVE_PREVIEW_FIX.md](#guide-payslip-archive-preview-fix)

- [PAYSLIP_ARCHIVE_RELIABILITY.md](#guide-payslip-archive-reliability)

- [PAYSLIP_ARCHIVE_STATUS_UPGRADE.md](#guide-payslip-archive-status-upgrade)

- [PAYSLIP_ARCHIVE_UPGRADE_GUIDE.md](#guide-payslip-archive-upgrade-guide)

- [PAYSLIP_EMPLOYEE_SELECTOR_FIX.md](#guide-payslip-employee-selector-fix)

- [PAYSLIP_OFFICIAL_LOGO_UPDATE.md](#guide-payslip-official-logo-update)

- [PEOPLE_CONTROLS_RELEASE.md](#guide-people-controls-release)

- [PERSONNEL_MYSQL_CONNECTIVITY_UPGRADE.md](#guide-personnel-mysql-connectivity-upgrade)

- [PHASE12_VERIFICATION_GUIDE.md](#guide-phase12-verification-guide)

- [PHASE13_UPGRADE_GUIDE.md](#guide-phase13-upgrade-guide)

- [PHASE14_UPGRADE_GUIDE.md](#guide-phase14-upgrade-guide)

- [PHASE15_UPGRADE_GUIDE.md](#guide-phase15-upgrade-guide)

- [PHASE16_UPGRADE_GUIDE.md](#guide-phase16-upgrade-guide)

- [PHASE17_UPGRADE_GUIDE.md](#guide-phase17-upgrade-guide)

- [PHASE18_UPGRADE_GUIDE.md](#guide-phase18-upgrade-guide)

- [PHASE19_UPGRADE_GUIDE.md](#guide-phase19-upgrade-guide)

- [PRODUCTS_PROJECTS_RELEASE_NOTES.md](#guide-products-projects-release-notes)

- [README.md](#guide-readme)

- [RECRUITMENT_QUALITY_MYSQL_CONNECTIVITY_PHASE34.md](#guide-recruitment-quality-mysql-connectivity-phase34)

- [REPORT_QUALITY_MYSQL_CONNECTIVITY_PHASE35.md](#guide-report-quality-mysql-connectivity-phase35)

- [REPORT_SCHEDULE_REMEDIATION_MYSQL_CONNECTIVITY_PHASE36.md](#guide-report-schedule-remediation-mysql-connectivity-phase36)

- [ROSTER_BREAK_MYSQL_CONNECTIVITY_PHASE31.md](#guide-roster-break-mysql-connectivity-phase31)

- [SALARY_PACKAGE_DELETE_FIX.md](#guide-salary-package-delete-fix)

- [SARITHA_105_TO_241_DATABASE_UPGRADE_CHECKLIST.md](#guide-saritha-105-to-241-database-upgrade-checklist)

- [SARITHA_MERGE_COMPARISON_REPORT.md](#guide-saritha-merge-comparison-report)

- [SARITHA_MERGE_DEPLOYMENT_GUIDE.md](#guide-saritha-merge-deployment-guide)

- [SARITHA_MERGE_VERIFICATION_REPORT.md](#guide-saritha-merge-verification-report)

- [SASS_AI_BOT_V6_RELEASE_GUIDE.md](#guide-sass-ai-bot-v6-release-guide)

- [SASS_AI_CONVERSATION_RELEASE_NOTES.md](#guide-sass-ai-conversation-release-notes)

- [SASS_AI_COPILOT_V3_SETUP_GUIDE.md](#guide-sass-ai-copilot-v3-setup-guide)

- [SASS_AI_COPILOT_V3_TEST_REPORT.md](#guide-sass-ai-copilot-v3-test-report)

- [SASS_INNOVATIONS_ENTERPRISE_BRANDING_CHANGELOG.md](#guide-sass-innovations-enterprise-branding-changelog)

- [SECOND_PASS_AUDIT_2026-11-30.md](#guide-second-pass-audit-2026-11-30)

- [SELF_SERVICE_CONTROLS.md](#guide-self-service-controls)

- [SERVICE_CENTER_PLUS_RELEASE_NOTES.md](#guide-service-center-plus-release-notes)

- [SHIFT_REQUEST_OPERATIONS_MYSQL_CONNECTIVITY_PHASE40.md](#guide-shift-request-operations-mysql-connectivity-phase40)

- [SIGNUP_INSTALL_GUIDE.md](#guide-signup-install-guide)

- [UPLOAD_AUDIT_RELEASE_NOTES.md](#guide-upload-audit-release-notes)

- [WORKSPACE_INTEGRATION_CONTROLS.md](#guide-workspace-integration-controls)

- [WORKSPACE_MANUAL_CONTROLS_RELEASE_NOTES.md](#guide-workspace-manual-controls-release-notes)

- [WORKSPACE_PERSISTENT_SETTINGS_RELEASE_NOTES.md](#guide-workspace-persistent-settings-release-notes)

- [WORKSPACE_WORKFLOWS_RELEASE_NOTES.md](#guide-workspace-workflows-release-notes)

- [WORLD_TIME_ZONES_RELEASE_NOTES.md](#guide-world-time-zones-release-notes)


---


<a id="guide-account-deletion-visibility-fix"></a>

## Source: `ACCOUNT_DELETION_VISIBILITY_FIX.md`

# Deleted account visibility — December 2026

## Root cause
`DELETE /api/admin/accounts/{employee_id}` intentionally retains the employee row, sets `account_deleted_at`, sets `account_active=0`, revokes sessions, removes grants and invalidates credentials. Previously the main employee directory and other current lists did not consistently filter that marker. This was a soft-retirement of the employee profile, not a physical deletion of all employee history.

## Changes
- `/api/employees` excludes permanently deleted accounts for all roles. Shared HRIS/employee choices, including frontend selectors that consume this source, inherit the filter. Suspended and not-yet-activated employees remain visible where permitted.
- `/api/admin/accounts` excludes deleted accounts by default. The admin UI explicitly requests historical rows and displays them only when Account status is set to Permanently deleted. Successful deletion immediately removes the employee from the cached current roster, resets the account filter, and refreshes shared data. Sign-in review has a separate deleted-history filter.
- Current profile directory and HR profile overview, organization chart, global people search, employee directory Excel export, office employee counts, dashboard employee counts, and department headcount reports exclude deleted employees. HR data quality employee scan excludes them, while retaining historical work items.
- Current salary-package and monthly-adjustment lists exclude deleted employees by default; authorized HR can explicitly request `include_deleted=true` for retained records. Payslip archive employee selector excludes deleted employees by default and offers an HR-only checkbox for deleted employees with published salary history. Historical published PDF/DOCX exports remain available to HR. Deleted employees cannot sign in.
- Selected new-assignment and employee-edit routes reject deleted employees (including HRIS edits, manager selection, onboarding, goals, reviews, asset/document registration where covered by the existing employee checks, career plans and template assignment). Existing employee references and actual historical HR transactions are not destroyed.

## Scope and operational limits
This is not a universal filter for every HR transaction register. Historical attendance, leave, assets, tasks, documents, payroll and audit records, including unresolved obligations, can still appear in the corresponding registers so HR can review or close them. Historical payroll run items and company-wide published exports retain their original roster. Existing manager relationships remain in the database; the organization chart suppresses unavailable managers. Reassign affected reports and close outstanding obligations via HR workflows. No physical employee deletion, schema migration, automated reassignment, or live production data changes are included.

## Verification
Nine isolated backend scripts passed: account_permanent_deletion_test.py, account_identity_v43_test.py, payroll_documents_test.py, payroll_roster_rounding_test.py, profile_v29_test.py, security_center_v45_test.py, module_excel_center_test.py, global_search_v37_test.py, workspace_sources_contract_test.py. Three frontend logic scripts passed, including new deleted-account-visibility.test.cjs. All 76 TS/TSX source files passed syntax transpilation. No live MySQL, full production frontend build, deployed browser testing, or complete regression suite was performed for this release.

## Deployment
Back up MySQL and deploy matching backend and web source through the existing hosting pipeline. Rebuild and redeploy both services, then sign in again or hard refresh. Already-deleted employees are excluded based on their existing marker; there is no need to delete them again. Never reset production volumes or remove employee rows manually. For Account provisioning history, select Account status > Permanently deleted. For published salary history, enable the archive checkbox. The default lists remain clean.



---


<a id="guide-account-provisioning-permanent-delete"></a>

## Source: `ACCOUNT_PROVISIONING_PERMANENT_DELETE.md`

# Permanently delete a sign-in account

In SASS HRM, go to **Account provisioning → Sign-in accounts and access**. On the employee's row, choose **Delete account permanently**. Check the name and sign-in email, then type the exact employee code. Use **Suspend** if access might need to be restored later.

Only an HR Administrator (including a Developer Administrator with the administrator role) can perform this action. Administrators cannot delete their own account, and simultaneous deletions cannot remove the last active administrator.

- Permanently removes the saved password hash, invitation/reset tokens and access grants. All previous sessions lose access. Reactivate, Set password, and Email invitation cannot restore the account.
- Keeps the employee ID, HR profile, work-contact information, reporting links, leave, attendance, payroll and audit history. The sign-in address stays reserved on the retained employee record; deleting it does not free the same address for a new account.
- The row remains visible to administrators marked **Permanently deleted**, with no sign-in actions. The employee cannot use self-service and, like a suspended account, is not selectable in workflows restricted to active accounts. This is not a delete-employee or general-purpose data-erasure action.
- The audit trail records who performed the deletion and the employee ID. It does not log passwords, tokens or confirmation text.

## Upgrade

Back up your existing MySQL database and keep its volume. Deploy the matching server and web files together. The server adds a nullable `employees.account_deleted_at` column at startup. It does not update or delete any existing accounts during migration. If your database account cannot make schema changes, have the database administrator add the column before startup (`ALTER TABLE employees ADD COLUMN account_deleted_at VARCHAR(64) NULL;`, only when the column does not already exist). Do not downgrade to server code that predates the deletion feature; older sign-in administration paths do not honor the deletion marker.

## Verification

Run `python server/account_permanent_deletion_test.py` to test role checks, exact-code confirmation, transaction rollback, orphan prevention, revoked sign-in/reset/invite access, and protection against concurrent admin deletions. It uses a disposable SQLite database. Always verify on a disposable staging MySQL database before using this feature on real accounts.



---


<a id="guide-account-security-controls"></a>

## Source: `ACCOUNT_SECURITY_CONTROLS.md`

# SASS HRM Enterprise: My Account Security controls

This cumulative package builds on My Requests & Shortcuts Controls. It adds no database migration and keeps the existing session lifetime, password rules and account permissions.

- **Session controls** shows when the current authenticated session expires, in the time zone selected for sign-in history. It is not a list of active sessions, and a session can end earlier if revoked. The API returns only the authenticated session's expiration and marks the response private and non-cacheable. It never returns the token itself in this view.
- **Change password** and **Sign out all sessions** cannot be run at the same time from the same page. Both still sign out all sessions when successful.
- Sign-in history and Administrator Sign-in Review distinguish loading, errors and genuinely empty results. You can retry a failed activity request. Administrator Review no longer shows a previous filter's results when the filter changes.
- Sign-in display settings have a **Discard display changes** button. Changing these preferences does not change session duration, sign-in retention or CSV time zone. Sign-in CSV exports remain in UTC.

## Staging checks

Use a disposable account and a separate database. Do not reset live MySQL volumes.

1. Sign in and confirm **This session expires** appears under Session controls. Change only the display time zone and verify the timestamp displays in the selected zone without changing the session expiration or UTC report.
2. Test with two signed-in browser contexts on the same synthetic account. Sign out all sessions in one, then refresh the other. Both must require sign-in.
3. Verify the exact timestamp is absent from Administrator Sign-in Review. Simulate a failed activity read and verify **Retry sign-in activity** restores it without saving or discarding display edits.

Automated checks: `python scripts/test-consolidation.py --jobs 8`, `node tests/security_controls_review.mjs`, and `npm run build` in `web`. Browser and live MySQL behavior are not covered by these checks.



---


<a id="guide-admin-signin-advanced-reporting"></a>

## Source: `ADMIN_SIGNIN_ADVANCED_REPORTING.md`

# Administrator Sign-in Review — Advanced reporting

Baseline: SASS_HRM_ENTERPRISE_ADMIN_SIGNIN_REVIEW_UPGRADE.zip.

## Features
- Select rolling 7-, 30-, 90- or 180-day review windows (default 180). Role filter and server-side sorting by account ID, employee name, latest sign-in, sign-in count or open findings. Account status, search and review filters remain available.
- Summary cards calculate matching accounts, total successful sign-ins, open findings and accounts without sign-ins across all matching accounts, not just the visible page. Open findings are restricted to sign-ins in the selected period. No activity in the selected period is not a lifetime inactivity claim.
- Per-account investigation list includes opening reviewer name, opening time and finalized time, category filtering and total matching records. The opening reviewer is not necessarily the closing administrator; the audit trail retains the latter's actions. UTC times are used for consistency.
- Two HR-only CSV download endpoints: `/api/security/admin/activity/export.csv` and `/api/security/admin/accounts/{employee_id}/login-review/export.csv`. Exports honor the current filters across all pages, with a maximum of 10,000 matching rows per file; an oversized report returns a clear error instead of silently truncating. CSV cells are protected against common spreadsheet formula injection. Export actions are audit-logged and responses use private/no-store. No password, token, device identifier, IP or location is exported. Treat downloads as confidential personnel reports.
- Existing investigation open/resolve/dismiss controls, role restrictions, current-session revocation and deleted-account filtering are retained. The per-account investigation endpoint continues to exclude permanently deleted accounts; administrators can export the deleted-account summary by explicitly selecting that status.

## Verification
Six isolated SQLite backend scripts passed: `admin_signin_reporting_test.py`, `admin_signin_pagination_test.py`, `phase18_login_review_test.py`, `security_center_v45_test.py`, `phase17_session_revocation_test.py`, `account_permanent_deletion_test.py`. The new test covers rolling windows, role filtering, count accuracy across pages, category filters, reviewer details, CSV filtering, formula safety, cap rejection, authentication/authorization and audited exports. The reporting test uses synthetic data. The modified TSX was syntax-transpiled.

The regenerated source inventory contains 75 feature contracts, 574 API method/path registrations and 380 MySQL tables. The schema files are unchanged. Live MySQL, a complete frontend build, deployed browser functionality and full repository regression remain unverified. Reports cover successful sign-ins only. Failed-login logging, automated threat detection and live session/device tracking are not added. Offset pagination and filtered totals can change as records are added or accounts updated; refresh for current data. Existing login-triggered retention behavior is unchanged.

## Deployment
Back up your database, retain environment configuration and volumes, deploy both frontend and backend, and hard-refresh the browser. No schema migration is required. Run `VERIFY_ADMIN_SIGNIN_REVIEW.bat` in an isolated test environment.



---


<a id="guide-admin-signin-review-upgrade"></a>

## Source: `ADMIN_SIGNIN_REVIEW_UPGRADE.md`

# Administrator Sign-in Review upgrade

Baseline: SASS_HRM_ENTERPRISE_OFFICIAL_REQUEST_DELETE.zip. This release changes the existing account activity and per-account login review routes and the AccountSecurityCenter UI, without adding tables or changing SQL files.

- Accounts and individual sign-in events now have server-side pagination (UI: 25 per page; API defaults remain 100). Both return `has_more`, `offset` and `limit`. Account list has an open-findings count and filters for open, resolved or dismissed findings. Detail list supports unreviewed as well. Search treats percent and underscore as literal text. Clear filters and refresh controls are available.
- Last sign-in and counts use the same 180-day window as investigations. `status=never` now means no recorded sign-in in the last 180 days, not a lifetime claim. Old records are not deleted by read/filter requests. Existing login-time retention behavior is unchanged.
- Current accounts exclude permanently deleted identities by default; the explicit deleted-account history filter remains. Deleted accounts cannot be investigated through the per-account review endpoint. Existing investigation open/resolve/dismiss, audit and permissions are retained. Results are private/no-store.
- Manual investigations do not automatically detect threats, track failed login attempts, reveal devices or locations, or list all active sessions. Finalized records remain protected. Offset pagination can shift if accounts or events change while browsing; refresh to obtain current results.

Verification in isolated SQLite: admin_signin_pagination_test.py, phase18_login_review_test.py, security_center_v45_test.py, phase17_session_revocation_test.py and account_permanent_deletion_test.py all exited zero. The new test exercises more than 100 accounts and sign-ins, filters, permissions, retention and read-only behavior. Modified TSX was syntax-transpiled. Live MySQL, full frontend build, production deployment and complete browser operation were not tested. No production data has been changed.

Deployment: back up the existing database, preserve environment configuration and volumes, deploy both frontend and backend, and refresh the browser. No schema migration is required.



---


<a id="guide-ai-assistant-v5-function-upgrade-guide"></a>

## Source: `AI_ASSISTANT_V5_FUNCTION_UPGRADE_GUIDE.md`

# SASS HRM Enterprise — SASS AI Copilot v5 functional upgrade

**Release:** 25 November 2026  
**Base:** `SASS_HRM_ENTERPRISE_HTTP_500_DIAGNOSTIC_UPDATE_2026-11-25.zip`  
**Scope:** Floating AI chatbot functionality only; no database migration.

## Function improvements delivered

1. **Context-aware general chat** — The chat includes up to three prior *general GenAI question-and-answer pairs* so that natural follow-ups such as “Give me another example” can use earlier context. Context is ephemeral: the browser sends it with the next question, and the API does not store it in MySQL.
2. **Private and company-specific boundaries** — Previous company-policy answers, personal HRM records, and restricted RAG results are excluded from the general-chat history sent to a configured external model. The backend independently checks recent turns for sensitive content and excludes the entire context if any turn is disallowed. Current company questions still require approved sources.
3. **Feature-aware suggestions** — New permission-filtered `GET /api/ai/copilot/suggestions?feature_key=<key>` returns relevant help and action-guide prompts for the active HRM feature; admin-only features return `404` to unauthorized users.
4. **Faster RAG retrieval** — Lexical search precomputes document frequencies instead of recalculating them for every candidate chunk. Alias expansion now matches whole terms/phrases to avoid accidental feature matches.
5. **Better request recovery** — A failed chat request restores the user's question to the input instead of silently losing it. API HTTP 500 and HTTP 503 failures display actionable, sanitized troubleshooting advice. No backend secrets are included.
6. **Interface quality** — Added Copy Answer, auto-scroll to the most recent message, clearer GenAI-provider status, contextual suggested questions, and a reduced-motion-friendly copy control. The existing movable, resizable floating robot and window remain unchanged.
7. **Configuration visibility** — `GET /api/ai/copilot/capabilities` now reports `provider_status` (`ready`, `missing-key`, or `disabled`) and `recent_general_context`, without exposing credentials. "Ready" means configured, **not** a successful live provider call.

## Existing features preserved

- Role-aware navigation and guided workflows for the registered HRM screens.
- Existing 16 confirmed, allowlisted assisted actions, still subject to existing HRM permissions and manual confirmation.
- RAG over published policies, approved knowledge and feature guides; published article scope/audience restrictions.
- Owner-scoped personal record lookups, administrator knowledge studio and database diagnostics.
- The non-modal, draggable/resizable right-side floating bot, with conversation state preserved while minimized.
- The HTTP 500 diagnostic improvement with `/api/live`, `/api/health`, `/api/ready`, and its read-only troubleshooting script.

## Setup and verification

1. **Back up** the deployed source and MySQL database. Do not reset, truncate, or delete tables.
2. Extract the ZIP in staging. Configure `.env` for the backend (use `.env.example` as reference). The optional general GenAI function needs `AI_COPILOT_GENERATION=1`, a server-side `AI_API_KEY`, `AI_BASE_URL`, and `AI_MODEL`. Never expose the key as `VITE_...`, in frontend code, or in public logs.
3. In the project root on Windows, run `CHECK_AI_ASSISTANT_V5.bat`. On macOS/Linux run `python server/ai_copilot_v5_test.py`, `python server/ai_assistant_v4_test.py`, and `python scripts/check-ai-right-dock.py`.
4. With network access, run `cd web && npm ci && npm run build`. The environment used to package this ZIP did not have the complete frontend npm dependencies, so this build remains to be verified.
5. Test in staging with Employee, HR Sub-Admin, and HR Administrator accounts. Open features, check new suggestions, ask a general question and follow up, ask a company policy question with and without approved evidence, and verify a confirmed action requires deliberate review.
6. Check `/api/live`, `/api/health` and `/api/ready` on the deployed backend. These are separate from actual external AI provider connectivity. For unresolved HTTP 500 errors, review the backend stack trace for the failing request.

## Test evidence and limitations

- `server/ai_copilot_v5_test.py`: isolated API test passed for limited general follow-up context, sensitive-context suppression, permission-filtered suggestions, request validation and RAG ranking.
- `server/ai_assistant_v4_test.py` and `server/ai_copilot_test.py`: selected prior GenAI/RAG/privacy/16-action and 73-feature-contract tests passed.
- `server/http_500_health_test.py`, `server/official_work_details_all_roles_test.py`, `server/module_excel_center_test.py`: selected regressions passed.
- `scripts/check-ai-right-dock.py`: 22 source checks passed. `scripts/check-empty-candidate-bundle.py`: no seed candidate records/job roles reintroduced.
- TypeScript transpile-based **syntax parsing** passed for modified frontend files, but it is not a complete `tsc` type check or real browser test.
- The 1,200-document lexical ranking performance check passed in an isolated local run. It is not a production performance guarantee.
- **Not verified:** live external AI provider request, production MySQL, full frontend build, end-to-end browser UX, all feature CRUD, or deployment to the hosted domain.

## Important boundaries

The copilot can guide users across registered HRM features, but it does **not** autonomously execute all possible create/edit/delete actions. Payroll changes, approvals, hiring decisions, admin account changes, and deleting employee data remain in their authorized workflows. An external GenAI provider is optional; without it the bot provides source-grounded HRM guidance and limited offline explanations, not arbitrary open-ended GenAI answers.



---


<a id="guide-ai-bot-v7-pending-work-and-rag-import-guide"></a>

## Source: `AI_BOT_V7_PENDING_WORK_AND_RAG_IMPORT_GUIDE.md`

# SASS HRM Enterprise — Floating AI Bot v7

**Release:** 25 November 2026  
**Basis:** Floating AI Bot v6 source package  
**Scope:** Two practical function upgrades; no changes to 16 confirmed action types, feature navigation, or live database schema.

## 1. My pending work — owner-scoped HR snapshot

Employee and HR users can ask the bot **“Show my pending HR requests and tasks”**, **“My pending items”**, or **“What needs my attention?”**. A button appears in Chat → Suggested questions. The server reads counts directly from the authenticated user's six connected HRM workflows:

| Workflow | Counted items |
|---|---|
| Leave Management | Pending leave requests |
| Request Desk | Requests not closed, resolved, cancelled, or rejected |
| HR tasks | Assigned tasks not completed or cancelled |
| Expenses & Claims | Pending expense claims |
| Attendance Corrections | Pending correction requests |
| Work Arrangements | Pending requests |

The response is **read-only** and includes source links back to the relevant HRM screens. Each query uses the employee ID from the verified login session, never an ID supplied by the browser. This is a snapshot, not a universal pending-work inbox and not proof that all other HRM modules have no pending records. The result is **not sent to an external GenAI provider** or added to RAG training material.

**Endpoint:** `GET /api/ai/copilot/my-pending` (authenticated). Chat also handles these queries with `POST /api/ai/copilot/ask`.

## 2. Bulk RAG Knowledge Studio import

The HR Administrator's Knowledge Studio now offers **Download CSV template**, **Choose knowledge CSV**, a **server-validated preview**, and **Confirm import drafts**. This provides a faster way to add guidance relevant to multiple HRM modules.

Required CSV headers (in any order):

```csv
title,category,content,feature_key,audience
```

- `title`: 4–190 characters.
- `category`: 2–100 characters.
- `content`: 20–24,000 characters (CSV quoting supports commas and newlines).
- `feature_key`: optional, or a valid feature key in the 73-feature registry.
- `audience`: `All`, `Manager`, or `Admin`.
- Max **50 articles per batch**, **250 KB file size in browser**, and **180,000 total content characters** on server.
- Restricted feature guidance cannot be imported with an audience of `All`.
- A duplicate `(title, feature_key, audience)` is rejected, both within the upload and against existing knowledge.
- Every imported article is a **Draft**, regardless of CSV contents. Admin must inspect and publish each one individually.
- Preview signatures expire after ten minutes, are tied to the administrator and exact reviewed row values, and are validated again at import time.
- Import runs transactionally: if validation or insertion fails, the batch rolls back rather than partially saving.
- Audit records log import count and actor without logging the article content.

Endpoints (HR Administrator only):

- `POST /api/ai/copilot/knowledge/bulk/preview` — `{ "rows": [...] }`.
- `POST /api/ai/copilot/knowledge/bulk/import` — `{ "rows": [...], "preview_token": "...", "confirm": "IMPORT_DRAFTS" }`.

**Important:** Avoid uploading resumes, financial data, passwords, or confidential employee records into HR knowledge articles. Audience restrictions are retrieval controls, not a substitute for content classification. If a knowledge item needs updates, edit it from Knowledge Studio after import.

## 3. Preserved behavior

- Right-bottom floating robot icon; movable/resizable chat window.
- 73 feature pages for role-scoped navigation/guidance.
- 16 permission-checked action types with explicit prepare → review → confirm.
- General GenAI answers only when `AI_API_KEY` and `AI_COPILOT_GENERATION=1` are configured; approved RAG still uses existing source controls.
- No arbitrary SQL access, no automated payroll changes, approvals, recruitment decisions, or employee deletion.

## 4. Installation and checks

1. Back up the current deployed application and database; apply this update to a **staging** environment first.
2. Extract the project ZIP over a **separate staging copy** of SASS HRM v6. Do not replace your production deployment without testing.
3. Install the existing Python and web dependencies following `README.md` (this release adds no new external dependencies or database tables).
4. Run `CHECK_AI_ASSISTANT_V7.bat` on a Windows development machine, or execute `PYTHONPATH=server python server/ai_copilot_v7_test.py` and `PYTHONPATH=server python server/ai_copilot_v6_test.py`.
5. Sign in as Employee → ask **“What needs my attention?”** → verify counts against the user's own HRM records. Sign in as another user → confirm separate counts.
6. Sign in as HR Administrator → Knowledge Studio → download template → import one or more test articles → confirm they are drafts and invisible to regular employee RAG queries until published.
7. Verify duplicate rows, restricted feature scope, expired preview, and unauthorized import are rejected.
8. Check live backend `/api/live`, `/api/health`, and `/api/ready` after deployment; do not infer live MySQL status from unit tests.
9. Complete a full `npm` frontend build and interactive desktop/mobile browser check in staging; these were not completed in the local tool environment.

## 5. Verification and limitations

**Passed in isolated test environment**

- AI v7: own-record pending counts, authentication, manager/employee isolation, bulk import preview/confirm, altered preview rejection, expiry, duplicate prevention, draft-only publication, and audit logging.
- AI v6, v5, v4, and v3 regression suites.
- HTTP 500/503 health-check regression, Excel Data Center regression, and official-work-details approval regression.
- 73 feature source/API contract test and the MySQL schema integrity simulation (270 tables).
- TypeScript syntax parsing: 45 `.ts`/`.tsx` files; modified AI component compiled with `transpileModule` successfully.
- CSV parser smoke test for quoted commas/newlines and invalid input.

**Not verified:** Full frontend production build, real external LLM response, hosted MySQL connectivity, browser drag/resize behavior, and production deployment. The historical HTTP 500 observed earlier cannot be diagnosed conclusively without the failing live request and server logs.

**Schema:** No new MySQL migrations; existing 270-table schema retained.



---


<a id="guide-ai-bot-v8-all-feature-workflow-guide"></a>

## Source: `AI_BOT_V8_ALL_FEATURE_WORKFLOW_GUIDE.md`

# SASS HRM Enterprise — AI Bot v8: All-Feature Command & Workflow Center

Release date: 2026-11-25

## Purpose

The AI bot remains a bottom-right floating robot icon with a movable chat window. Version 8 adds **feature-wide command planning** and **cross-module guided workflows** on top of the previous GenAI, RAG, personal record queries, and 16 allowlisted review-and-confirm actions.

The project contains **73 registered feature screens**. They are available for planning and navigation **only when the signed-in account has access**. An HR Administrator ordinarily sees 72; the developer-only screen requires a separate grant. A staff account sees a smaller set, based on permission policy.

## New UI: Workflow Center

Open the floating SASS AI bot → **Workflow center**. Enter commands such as:

- `Edit Employee HRIS`
- `Settings for Payroll workbench`
- `View Recruitment ATS`
- `Delete a candidate` (suggests an existing authorized screen; no deletion is executed)
- `Create HR tasks`

The server identifies one or more permitted features, shows a screen shortcut, the declared source API method inventory, and the exact allowlisted AI actions available. Commands never call an arbitrary API, never run SQL, and never override a feature's own validation or authorization. A source-declared API method is **not** proof that CRUD works end-to-end.

Seven read-only workflow guides cover recruitment/onboarding, employee setup, time/payroll, self-service, performance, offboarding, and administration. Each step links to its HRM feature; restricted steps are omitted. The checkbox progress is local to the bot window, not a change to task, payroll, employee, or other HRM records.

The same command routing is available in **Chat** for explicit queries such as `Edit Employee HRIS` and `Settings for Employee HRIS`. Natural-language requests for already approved personal operations still route to their existing **Assisted actions** forms. All changes require a separate server-generated preview and a user's explicit confirmation.

## New API endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/ai/copilot/commands/preview` | Preview a role-filtered feature operation. Body `{"command":"Edit Employee HRIS", "feature_key":""}`. Returns candidates and no-op plans. |
| GET | `/api/ai/copilot/workflows` | Return role-filtered multi-module workflow guides. Never performs an operation. |

These endpoints use the existing JWT session, role model, feature inventory, action allowlist, and existing protected workflows. No new MySQL tables or migrations are required.

## Existing capabilities retained

- General GenAI conversation when an external provider is configured
- Approved RAG policy and feature knowledge with audience scoping
- Employee-specific personal record queries and pending work summary
- Admin Knowledge Studio and draft-only CSV knowledge imports
- 16 confirmation-protected action types (unchanged in v8)
- Right-bottom floating bot icon and movable/resizable window
- Existing HTTP 500/503 backend diagnostics and `/api/live`, `/api/health`, `/api/ready`

**Not implemented:** full autonomous Add/Edit/Delete/Settings across all 73 screens. The application has workflow-specific rules and sensitive operations that must stay in the main authorized HRM screens (payroll, hiring decisions, salary updates, employee deletion, audit history, etc.).

## Installation

1. Back up the production project and MySQL database before any deployment.
2. Extract the ZIP into a **staging** copy. Do not copy over a running production environment.
3. Install the existing backend and frontend dependencies according to the project README.
4. Keep existing `.env` database/JWT settings and configure a GenAI provider separately if general AI answers are required. Never store provider keys in frontend source.
5. Run `CHECK_AI_ASSISTANT_V8.bat` (Windows) or `python server/ai_copilot_v8_test.py` (from project root) in a test environment. This test uses isolated SQLite only and creates no production records.
6. Build the frontend, open the floating bot, select **Workflow center**, preview commands for employee and administrator accounts, and confirm that restricted modules are hidden.
7. Check `/api/live`, `/api/health`, and `/api/ready` on staging; test key workflows against staging MySQL and verify database backups before production deployment.

## Verification summary

- PASS: v8 isolated backend test across all 73 features when the correct grants are present, including protection of developer-only module.
- PASS: role-scoped workflow recipes, unrecognized command handling, no automatic writes, review-flow preservation.
- PASS: AI v3–v7 regression tests and official work details approval regression test.
- PASS: HTTP 500 health regression and runtime diagnostics tests.
- PASS: source parsing for 45 TypeScript/TSX files.
- NOT VERIFIED: full frontend build (missing local npm dependencies), interactive browser layout, external GenAI responses, or live production MySQL/HTTP 500 root cause.

**Note:** This ZIP is a source-code update, not a live deployment. Existing MySQL data is not modified simply by downloading it.



---


<a id="guide-ai-bot-v9-feature-controls-release-guide"></a>

## Source: `AI_BOT_V9_FEATURE_CONTROLS_RELEASE_GUIDE.md`

# SASS HRM Enterprise — AI Bot v9: Expanded Confirmed Feature Controls

Release date: 2026-11-25. Source base: AI Bot v8 floating-window project.

## Coverage at a glance

- **73 registered HRM feature screens**: all retain role-filtered navigation, current-page guidance, feature workflow planning, and source-only API/table diagnostics.
- **31 allowlisted confirmed AI operations** across existing modules (16 retained from v8, 15 newly connected in v9).
- **3 admin-managed catalogs newly actionable**: Office Locations, Request Desk Categories, HR Task Templates. Each now offers Create/Edit, and module-specific Activate/Deactivate or Archive/Restore and protected Delete.
- **270 existing MySQL table definitions** retained; no additive schema migration required in this release.
- **Self-only action history**: `/api/ai/copilot/actions/history` returns at most 25 entries for the signed-in account, with operation, state, and date only. It does not expose parameters, personnel records or another user's history.
- The floating robot icon and non-modal, draggable/resizable chat window are preserved, as are GenAI, approved RAG, specialist modes, bulk draft knowledge imports, and the previous self-service workflows.

## What is genuinely executable via AI?

All 31 operations are in a **server-owned allowlist**, visible only when the authenticated user can access the relevant feature and, for the new admin catalog operations, has the `admin` role. Changes follow Prepare → Preview → Confirm, require a live session, record the actor and audit event, and dispatch through the **existing HRM handler**.

The 15 new actions:

| Feature | Added AI actions | Rules |
|---|---|---|
| Organization Settings — Offices | Create, Edit, Deactivate, Activate, Delete | Unique office code/name; valid timezone; linked location records block unsafe rename/deactivation/deletion; deletion reason required |
| Request Desk — Categories | Create, Edit, Archive, Restore, Delete | Duplicate validation; only archived and unreferenced categories can be deleted |
| HR task templates | Create, Edit, Archive, Restore, Delete | Duplicate validation; existing assigned tasks remain unchanged; only archived templates without assignments can be deleted |

Each existing record is fingerprinted during preview and checked again on confirmation. If a record changes after preview, confirmation returns HTTP 409 and requires a fresh review. No deletion can be triggered by chat text alone. Archive and restore remain reversible; a permitted deletion may not be.

## Remaining restrictions

This **does not implement autonomous CRUD on all 73 modules**. Most modules still provide safe planning and links to their existing UI. Critical changes (payroll processing/salary, hiring decisions, approvals, employee deletion, audit retention, security settings) remain in their original permission-protected screens. The bot never issues arbitrary SQL or HTTP operations at the request of a user or LLM. `GET` and `DELETE` entries in the route catalog do not guarantee user permission or working CRUD.

The v9 backend feature-link matrix is at `docs/AI_BOT_V9_FEATURE_CONTROL_MATRIX.csv`. It lists every one of the 73 feature routes, settings connections and genuinely executable actions.

## How to use in the UI

1. Open SASS HRM and click the floating AI robot icon at bottom right.
2. In **All features**, search for a feature and select **Guide** or open the authorized HRM screen.
3. In **Workflow center**, ask for an operation such as `Edit Employee HRIS`, `Settings for Payroll workbench`, or `Add office`.
4. In **Assisted actions**, select an available option. HR Administrators additionally see office, Request Desk category and task-template editing controls. For existing records, choose the record; for deletion, enter a reason.
5. Read the generated preview before pressing **Confirm action**. To see your own last 25 proposals, click **My recent AI actions**.
6. The page stays accessible while the floating window is open; the window can be moved or minimized.

## Install and verify

1. Back up the production source and MySQL database. Unpack this ZIP to a staging environment, not directly over the live application.
2. Configure the existing JWT and database environment as described in the project README. GenAI requires `AI_COPILOT_GENERATION=1` and a server-only `AI_API_KEY`; RAG works with approved knowledge when the external provider is disabled.
3. Run `CHECK_AI_ASSISTANT_V9.bat` (Windows) or `./CHECK_AI_ASSISTANT_V9.sh` (Linux/macOS). All v9 tests use temporary SQLite, not production MySQL.
4. Install frontend dependencies and run `npm run build` from `web`. A successful parser-only test is **not** a replacement for the complete build.
5. Verify admin vs employee actions, stale confirmations, linked-record delete guards, RAG publication/retrieval, floating chat layout and API `/api/live`, `/api/health`, `/api/ready` on staging.
6. Exercise add/edit/delete with disposable records in a staging **MySQL** database; then deploy only after backups and role checks pass.

## Verification completed for this release

- PASS: new isolated SQLite integration test for 31 allowed operations, role restrictions, duplicate confirmation rejection, office/category/template CRUD and action history.
- PASS: source-level planning test for all 73 registered feature screens, with separate developer grant.
- PASS: earlier v4/v5/v6/v7 GenAI/RAG, confirmation and knowledge-security regression checks (selected tests).
- PASS: parser-only check for 45 TS/TSX source files and Python syntax checks.
- NOT VERIFIED: `npm run build`, real-browser interactions, real external GenAI calls, live production MySQL connectivity, or full end-to-end CRUD across all HRM modules.

This is a downloadable source-code update. It does not change or delete production database records and is not a live deployment.



---


<a id="guide-ai-floating-window-release-guide"></a>

## Source: `AI_FLOATING_WINDOW_RELEASE_GUIDE.md`

# SASS HRM Enterprise — Floating AI Bot release

**Release:** 25 November 2026  
**Source:** `SASS_HRM_CANDIDATE_SEARCH_ZERO_JOB_ROLES_2026-11-24.zip` (the latest supplied project)

## What changed

- Replaced the full-height right-hand dock/rail with a **floating robot icon** at the bottom-right of the HRM page.
- Clicking the icon opens or minimizes the **floating SASS AI chat window**. The window is not a modal and adds **no dark backdrop, scroll lock, or layout reservation**.
- On desktop, drag the window by its title bar, or focus the title bar and use arrow keys (Shift+arrow for larger steps). The window can be resized from the corner and expanded/restored with the header control.
- On phones/tablets, the window is anchored within the available screen and is minimized with the bot icon or header button. Move/resize is limited on small screens for reachability.
- The AI component remains mounted while closed, preserving conversation state and unfinished approved-action forms across HRM page navigation.
- Existing dashboard and policy links to AI still open the floating window.
- The sidebar AI entry remains removed.

## Functional scope preserved

No GenAI/RAG server, action approval, feature catalog, authentication, database schema, MySQL migration, candidate search, or import/export behavior was changed by this UI release. The existing role-aware 73-feature navigation and approved AI operations remain subject to the same server-side permissions and confirmation requirements as before.

## Test results

- `python scripts/check-ai-right-dock.py`: **22 static regression checks passed** for floating presentation, chat lifecycle, navigation, non-modal behavior, responsiveness, and existing AI integration.
- TypeScript 5 source transpilation syntax: **44 TS/TSX source files parsed without syntax errors**. This is not a full typecheck.
- Existing `scripts/check-empty-candidate-bundle.py`: passed; no preloaded candidates/job roles were reintroduced.
- ZIP integrity, original-file preservation, and package manifest: verified during packaging.
- **Not completed:** `npm ci --offline` could not find the cached Vite package. Thus full `tsc -b && vite build`, real interactive browser/device testing, live GenAI access, and MySQL connectivity are **not certified** here.

## Deployment steps

1. Back up the current deployed source and MySQL data; do **not** reset or recreate the production database.
2. Extract the ZIP and open the `web` folder. With npm registry access, run `npm ci` then `npm run build`.
3. Run `CHECK_AI_FLOATING_BOT.bat` (or `python scripts/check-ai-right-dock.py`).
4. Test the floating icon/window and existing HRM forms in a staging site at desktop, tablet, and phone widths. Test dragging, window resizing, keyboard focus, mobile navigation, opening from dashboard/policies, minimizing, and retaining chat state when switching features.
5. Deploy the updated frontend after staging verification; unchanged backend and SQL files do not require new migrations for this release.

**Important:** The window itself occupies its own visible rectangle while open, like any floating chat. It can temporarily cover elements behind that rectangle; users can drag, resize, expand, or minimize it. The rest of the page remains usable and is not dimmed or disabled.

**Production status:** No changes have been deployed to `hrms.sassinnovations.com` by this ZIP.



---


<a id="guide-all-module-settings-and-workflows"></a>

## Source: `ALL_MODULE_SETTINGS_AND_WORKFLOWS.md`

# SASS HRM Enterprise: all-module settings and workflow review

Open **Settings → Modules & settings directory**, or **Administration settings
center → Modules & settings directory** if you are an administrator. Use the
directory to find the original setting or workflow rather than a second copy of
it. The six sections and 71 primary modules follow the sidebar. The legacy
Helpdesk URL still opens HR Service Center; Candidate Search and Interview
scheduling remain available from Recruitment Workspace.

### What changed across the six sections

| Section | Changes |
|---|---|
| Workspace | Search matches feature names and control descriptions. Retry only failed shared data sources without reloading the page. Invalid responses are not mistaken for empty records. |
| People Management | The directory and sidebar use the same access checks as direct links. Shared data discarded after access is denied is not displayed from cache. |
| Talent Management | HR Service Center prevents duplicate sends while a case action is still saving. Offboarding review actions follow the existing sequence. |
| Compensation | Expense approval and rejection request a review reason. A claim cannot be reviewed twice after its pending status is changed. The workflow does not send a payment. |
| Culture | The performance goal form offers only the signed-in employee or eligible reporting relationships. Existing server checks remain authoritative. |
| Employee Services | Requests in Approval inbox require confirmation. Your own leave and expenses are omitted from your review queue. An offboarding request must be marked under review before approval. The six saved view settings from the Employee Services release are retained. |

The common workflow submit handler ignores duplicate submissions already in
flight and does not update a new session using a previous session's result.
Temporary data failures can retain a last known working view with a visible
warning; permission failures clear the affected data. This does not create new
approval roles, finance policies, or edit/delete controls for read-only
records such as audit events and historical payslips.

### Install and test

This update does not add a new migration. The full MySQL bundle retains the
same 289 tables and includes the previous additive migration 30 for
Employee Services view settings. If you are upgrading an older copy, verify a
backup and test on a separate copy before using the existing upgrade
instructions. Do not apply fresh-install SQL to an existing database.

Tests for this release use a disposable SQLite database and offline MySQL
schema checks. The production frontend build and rendered UI checks exercise
the packaged code, not a live browser or a live company database.

### Primary module index

#### Workspace

| Module | Where to find its controls |
| --- | --- |
| Overview | View workspace summaries and launch the original modules. |
| Action center | Review alerts and pending actions. Administrators manage the shared notice in Workflow settings. |
| Global HR search | Search records allowed for your role. Use a result to open its original module. |
| Workflow reminders | View or manage reminders; administrators configure shared reminder windows in Workflow settings. |
| Team leave planner | Open Coverage settings for planner defaults, reminders and availability controls. |
| My requests & shortcuts | Open History settings, Drafts or Shortcuts to manage your personal workspace. |
| Notification inbox | Open Inbox settings for notification display, reminder defaults and saved views. |
| My profile | Update your profile and submit official work detail changes where allowed. |
| My calendar | Open Calendar settings to manage personal views, categories and export defaults. |
| My account security | Manage password, sessions, sign-in history and security checklist defaults. |

#### People Management

| Module | Where to find its controls |
| --- | --- |
| HR data quality center | Review data quality issues, import history and controls for reviewing corrections. |
| Excel & module data center | Find module templates, import previews and exports where supported. |
| Workflow settings | Edit organization-wide reminder settings and Action center notice. |
| Employee HRIS | Search and sort by employee code; authorized administrators can add and edit HR records. |
| Organization chart | Review reporting lines. Update managers in Employee HRIS. |
| Skills & competencies | Manage catalog skills and update your own proficiency records. |
| Private contact profile | Manage your private contact and emergency details. |
| Profile management | Review employee profile requests and official detail changes. |
| Policy acknowledgements | Read and acknowledge published policies. Administrators can review coverage. |
| Account provisioning | Manage access roles, invitations, accounts, passwords and sessions. |
| Company setup & import | Validate HRIS files, check database readiness and review import settings. |
| Organization settings | Manage company details, worldwide IANA time zones, preferences and offices. |
| Administration settings center | Review system configuration, database readiness and related settings. |
| Talent & service settings | Manage organization-wide hiring, employee services and review guidance. |
| Organization | Manage departments, holidays and announcements where authorized. |
| Policies & handbook | Read published policies. Administrators can publish or edit policy content. |
| Reports & analytics | Review authorized workforce reports and export department totals. |
| Audit trail | Read audit history. Existing records cannot be edited from this page. |
| HR operations center | Review data quality and operational checks. Follow findings to the relevant module. |
| Developer console | Authorized diagnostics and database verification; not an employee-data editor. |
| Account sign-in review | Review sign-in events and operational security settings where authorized. |

#### Talent Management

| Module | Where to find its controls |
| --- | --- |
| Recruitment Workspace | Use Stage settings to configure pipeline stages. Find candidates, job descriptions and interviews inside Recruitment Workspace. |
| Onboarding | Assign or complete onboarding tasks using your existing permissions. |
| HR Service Center | Manage support tickets and employee service requests in the combined queue. |
| Offboarding | Submit exit requests or review existing requests as authorized. |
| HR tasks | Assign or update HR tasks and track progress. |
| HR task templates | Open the template manager for reusable task definitions. |

#### Compensation

| Module | Where to find its controls |
| --- | --- |
| Time & attendance | Check in or out, download your attendance report and manage permitted capture options. |
| Attendance corrections | Request attendance corrections or review direct reports where permitted. |
| Shifts & schedules | Manage shift definitions and assignments where authorized. |
| Project timesheets | Submit time entries and review permitted project timesheets. |
| Leave management | Manage leave requests, categories and entitlements. Date rules use Organization settings. |
| Payroll workbench | Review and process pay runs with the controls and approvals on this page. |
| Compensation settings | Organization-wide compensation guidance. Rules for individual workflows live in their modules. |
| Payslip archive | Read historical payslips. Pay-run changes belong in Payroll workbench. |
| Tax calculator · Global | Enter calculation inputs. This estimator does not change payroll or employee tax records. |
| Expenses & claims | Submit and track claims. Administrators manage limits, categories and receipts in Expense policy settings. |
| Benefits & programs | Manage plan and enrollment workflows where authorized. |

#### Culture

| Module | Where to find its controls |
| --- | --- |
| Work arrangement requests | Submit or review work arrangement requests. |
| Performance & goals | Track goals and performance reviews within your reporting scope. |
| Performance review cycles | Manage authorized review cycles and their dates. |
| Employee appraisals | Complete or review appraisals in the permitted workflow. |
| 1:1 check-ins | Record and review one-to-one check-ins in your scope. |
| Individual development plans | Manage development plans and milestones where permitted. |
| Manager feedback requests | Request, respond to or track permitted feedback. |
| Performance action tracker | Assign and track performance follow-up actions where authorized. |
| Review cycle progress | Read cycle progress. Make review changes in the original appraisal module. |
| Performance evidence portfolio | Add or review evidence attached to the permitted performance workflow. |
| Goal check-in journal | Record goal check-ins and view related progress history. |
| Learning & training | Browse course offerings, enroll and review training verification. |
| Career development | Manage career development activities and milestones where authorized. |
| Employee Voice | Create or review employee voice cases within the existing confidentiality rules. |
| Discipline & conduct | Review authorized conduct cases and responses. |
| Recognition wall | Recognize colleagues and engage with existing awards. |
| Employee pulse | Participate in employee surveys and review results where available. |

#### Employee Services

| Module | Where to find its controls |
| --- | --- |
| Asset management | Open Asset management view settings for default status or warranty order; HR manages custody and records. |
| Products | Product settings manages shared categories and default status. Product view settings saves personal filters. |
| Projects | Project settings manages shared categories and default status. Project view settings saves personal filters. |
| Employee documents | Open Employee documents view settings for document type, review status and sort order. |
| Secure document vault | Open Secure document vault view settings for file list and upload defaults; encryption and scanning stay enforced. |
| Approval inbox | Open Approval inbox view settings for request type and date order; review permitted requests here. |



---


<a id="guide-asset-inventory-mysql-connectivity-phase33"></a>

## Source: `ASSET_INVENTORY_MYSQL_CONNECTIVITY_PHASE33.md`

# Phase 33 — stocktake observations and disposal decisions

Base: Phase 32. Asset Management now includes an HR-only stocktake and disposal panel. Existing schema and all 40 SQL files are unchanged.

- Stocktake sessions: create a labeled session for a location; browse sessions and observations with pagination; independent HR confirmation or cancellation. A session must have at least one observation and no unverified observations before confirmation. The reviewer must differ from the session creator. The scope is manually selected assets, not a complete automated reconciliation against all inventory.
- Observations: select an existing asset by name or serial; record condition, location and variance reason; correct draft observations; reject duplicate assets per session; prevent changes after finalization. No stock balance, assigned employee or asset status is changed.
- Disposal decisions: select asset, record reason, independent approval/rejection or cancellation; reject another request if a pending/approved request exists. Approval is evidence only and does not authorize an automated disposal, accounting posting or asset deletion. No external notifications are sent.

| Metric | Phase 32 | Phase 33 |
|---|---:|---:|
| MySQL tables | 380 | 380 |
| Static SQL references | 268 | 271 |
| Without detected reference | 112 | 109 |
| Foundation-only tables | 113 | 110 |
| Implemented extension tables | 108 | 111 |
| API registrations | 760 | 770 |
| Feature contracts | 75 | 75 |

Verification: isolated SQLite API test, Phase 32 regression, extended CRUD regression, mocked MySQL structural audit, modified TSX syntax transpilation, source audit regeneration. Live MySQL and production frontend build/browser tests not executed. Static reference detection is not evidence of full workflow verification.

Run VERIFY_ASSET_INVENTORY.bat in a clean extracted test copy without server/.env. TEST_ASSET_INVENTORY_ISOLATED_MYSQL.bat requires Docker and runs against a newly created disposable database. Before deployment, back up existing configuration and MySQL; never reset an existing volume. Validate in staging first.



---


<a id="guide-asset-management-upgrade-guide"></a>

## Source: `ASSET_MANAGEMENT_UPGRADE_GUIDE.md`

# SASS HRM — Asset Management requirements and upgrade guide

This release extends **Employee Services → Asset management**. It is additive and
**does not delete, reset, or replace employee, candidate, payroll, or asset data**.

## What is available

- Required on *new comprehensive registration*: active employee, asset name, unique
  serial number, category, detailed **Asset description** (10–1,500 characters),
  condition, and office/storage location.
- Optional fields: brand/manufacturer, model, internal asset tag (unique when entered),
  purchase date, purchase price in INR, warranty expiry, supplier, invoice reference,
  accessories issued, and internal HR/IT notes.
- Search and status filters; export current visible inventory as CSV (formula-safe).
- Edit details with required reason and audit trail; serial number remains immutable.
- HR inspections with functional/accessory/security checks and recorded condition.
- Maintenance requests and HR-only state changes (Open → In Progress → Resolved/Cancelled).
- Existing custody history, transfer, return, reassign and send-for-repair remain available
  below the new register.
- Admin-only purchase amounts, supplier, invoice and internal notes. Employees see
  only equipment assigned to them; HR can see the full inventory.
- Warranty alerts for items expiring within the next 30 days.

This application does not install tracking software, verify delivery signatures,
process purchases, upload receipts, or contact vendors automatically.

## Database changes

New canonical schema: **215 tables**, **1,764 columns**, **230 named indexes**,
**381 foreign-key relationships**. Two new tables:

- `asset_profiles`: required description, classification, condition, location,
  optional purchase/warranty/accessory metadata, edited-by and time.
- `asset_inspections`: inspection checklist and evidence/condition history.

The existing `asset_maintenance_requests` table is now used by the API, and
`asset_lifecycle_events` continues to record assignment and changes. The installation
does not seed any candidates or other application records.

## Safe upgrade of an existing 213-table installation

1. Back up the configured MySQL database with `BACKUP_MYSQL.bat` or your approved backup
   process and **test that the backup can be restored**.
2. Check that `database/15_ADDITIONAL_CONTROL_TABLES_ADD_ONLY.sql` was already applied,
   and the current deployment includes `asset_maintenance_requests`.
3. Apply **only** `database/16_ASSET_MANAGEMENT_PROFILES_INSPECTIONS_ADD_ONLY.sql`
   to the intended existing database using an authorized MySQL administrator.
4. Deploy the updated frontend and backend, install frontend dependencies, and run
   `npm run build` inside `web/` before publishing.
5. Run `CHECK_ASSET_MANAGEMENT.bat` for isolated tests and schema checks.
   Use `CHECK_ALL_DATABASE_CONNECTIONS.bat` for a read-only live schema audit.
6. In Asset Management, inspect older records. Older assignments remain intact and may
   not yet have an `asset_profiles` row; HR can open **Edit** and enter required details.

**Never run the fresh-install SQL over a live HRM database. Never run `docker compose down -v`
or delete/reset MySQL volumes.** MySQL `CREATE TABLE` DDL is not transactional;
reconcile any partial migration before retrying.

## New installation

Use `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` only on a fresh empty database,
then run normal SASS HRM account setup. No candidates or sample assets are preloaded.

## Security and verification limits

The API validates required fields, protects HR edits, scopes employee reads, records
inspection and maintenance actions, and logs privileged changes. All isolated
Asset Management regression tests and schema checks pass.

The frontend source has passed TSX syntax parsing, but the complete `npm run build`
was **not executed successfully** because the required Vite dependencies are absent
in this environment. A running MySQL/Docker stack, live web deployment and full
browser click-through have **not** been verified here.



---


<a id="guide-attendance-biometric-install-guide"></a>

## Source: `ATTENDANCE_BIOMETRIC_INSTALL_GUIDE.md`

# SASS HRM — Time & Attendance: manual / photo / fingerprint / iris

This is an additive release based on the 16 November **Zero Candidates** HRM package. Candidate library stays empty by default, while all recruiting/payroll/profile modules remain in place.

## Capabilities

- **Manual:** Existing employee check-in/out continues to work. Authorized HR administrators can now create a missing day manually by selecting employee, date, HH:MM times and audit reason. Existing entries cannot be overwritten; use Attendance Corrections.
- **Photo:** An employee can start the browser camera, choose check-in or check-out, explicitly consent, and record encrypted, EXIF-stripped JPEG evidence. This is **not facial recognition**, identity matching, or automatic biometric identification. The owner and HR admins can preview/delete that evidence; event metadata remains. Photos expire in 30 days and are purged when capture history or new photos are accessed.
- **Fingerprint and iris:** Integration endpoint for a **compatible device gateway**. A trusted scanner performs enrollment/matching and sends a signed attendance event; SASS HRM saves only a method, time, device ID and employee link, **never fingerprint/iris images or templates**. There is no browser-only fingerprint/iris scanning, built-in device driver, or vendor enrollment screen.
- **Logs:** Both manual and device/photo submissions generate auditable capture events. Existing attendance records/exports remain supported.

## Deployment — preserve existing MySQL data

1. Back up MySQL and your old application configuration. Never delete MySQL volumes; **do not run `docker compose down -v`**.
2. Extract the full ZIP as your updated SASS HRM source. Preserve your existing `.env` values and secrets.
3. The `server/mysql_schema.sql` and `database/01_application_schema.sql` add three new tables using only `CREATE TABLE IF NOT EXISTS`: `attendance_capture_events`, `attendance_photo_evidence`, and `attendance_device_nonces`. The API schema installer applies them at startup. Do not drop existing attendance tables.
4. On the HRM server, edit `server/.env` with `ATTENDANCE_TIMEZONE=Asia/Kolkata`. Set `ATTENDANCE_PHOTO_ENABLED=1` only when ready to use the privacy-controlled photo workflow.
5. Generate a **new secret** on the HRM server (never publish it):

   ```powershell
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

   Save the output as `ATTENDANCE_PHOTO_FERNET_KEY=` in `server/.env`. **Back up this key securely**, because losing it makes existing photos unreadable. Do not rotate without a ciphertext migration.
6. For fingerprint/iris, supply `ATTENDANCE_DEVICE_ENABLED=1` and a private mapping `ATTENDANCE_DEVICE_SECRETS_JSON` in `server/.env` for your actual scanner gateway IDs and 32+ character random unique secrets. **Do not enable this until the vendor gateway is integrated.** The default is disabled.
7. In the deployment directory with Docker Desktop running:

   ```powershell
   docker compose -f docker-compose.full.yml up -d --build
   docker compose -f docker-compose.full.yml ps
   ```

   The existing named MySQL volume is reused. Use `CHECK_BIOMETRIC_ATTENDANCE.bat` to run the isolated regression test first.
8. Open **Compensation → Time & attendance**. Employee check-in/out buttons remain. New panels show camera and device status; HR administrators also see **HR manual attendance entry**.
9. Verify that normal check-in/out, manual entry, photo capture, protected photo retrieval, and signed scanner gateway events work on real Chrome and live MySQL. None of those live checks were possible inside the build environment.

## Device gateway contract

`POST /api/attendance/biometric/device-event` accepts **a trusted device gateway**, not an employee browser. The gateway must use HTTPS, verify biometric matching and liveness on the device, and send JSON with:

```json
{
  "device_id": "registered-device-id",
  "employee_code": "employee-code",
  "modality": "fingerprint",
  "action": "check-in",
  "matched": true,
  "observed_at": "2026-11-16T09:30:00+05:30",
  "nonce": "unique-random-value-at-least-16-chars"
}
```

It sends header `X-SASS-Device-Signature: <lowercase hex HMAC-SHA256>` calculated over the **exact bytes of the JSON body**, using that registered device's secret. Device and server timestamps must differ by no more than three minutes. Each `(device_id, nonce)` may only be used once; duplicate punches are rejected. The server takes its own recorded time using `ATTENDANCE_TIMEZONE` rather than trusting a device-supplied attendance date. Tested gateway events are available via authenticated `/api/attendance/capture-events`.

**Security:** Protect the gateway in a trusted local network, rate-limit the public ingress, and never expose its HMAC secrets in frontend code. Coordinate employee notices, retention, alternatives, access policies and local legal requirements with HR/security/privacy specialists before biometric rollout.

## Important limitations

- Fingerprint and iris scanning need compatible vendor hardware, SDK/gateway, supported server driver and on-device enrollment/matching. This source provides the **secure API integration**, not those device drivers or biometric template storage.
- Photos are evidence only, **not proof that the correct employee is pictured**. Attendance policies should retain an accessible non-biometric alternative.
- Photo recording needs camera permission and HTTPS (or localhost).
- Full Vite production build, Docker/MySQL connectivity and live hardware checks must be completed on your installation; this release only includes isolated API tests and static frontend checks.



---


<a id="guide-attendance-device-operations-mysql-connectivity-phase39"></a>

## Source: `ATTENDANCE_DEVICE_OPERATIONS_MYSQL_CONNECTIVITY_PHASE39.md`

# Phase 39 — Administrative attendance device operations

Baseline: Phase 38. Existing 380-table MySQL schema is preserved. Time & attendance now includes an HR-only administrative device panel and nine API method/path registrations:

- Device inventory: register, search, edit metadata and administrative status with stale-edit checks; unique immutable code. No key reference returned or accepted. Active is an administrative state, not hardware connectivity.
- Maintenance: open a case against a registered device, select severity, prevent duplicate active faults, self-assign, resolve as assignee, or cancel an unassigned case as reporter. Resolution history and audit are retained.
- Clock observation: manually record signed drift and threshold with timezone-aware input normalized to UTC, reject duplicate device/timestamp observations, require investigation for out-of-threshold observations, finalize review with audit note.
- All mutations use parameter binding, transactional audit, and row locks on relevant records in MySQL; SQLite isolated test mode uses write locks. There is no hardware connection, biometric processing, attendance ingestion, automated clock adjustment, or payroll mutation. No automatic reassignment of unresolved cases.

## Verification and deployment
- New isolated SQLite API tests passed, including permissions, case-insensitive code uniqueness, secret-field rejection, literal search, stale edits, device validation, duplicate faults and observations, maintenance assignment/cancellation, rollback, timezone conversion, threshold enforcement and final reviews.
- Phase 38 and extended CRUD regression tests passed. Mocked MySQL structural audit passed; two prior tests' inventory expectations updated from 125/96 to 128/93.
- Static source audit regenerated: 288/380 referenced tables (92 without detected references), 128 implemented extensions, 93 foundation tables, 823 API registrations, 75 feature contracts. Source references do not prove live MySQL access or end-to-end workflow coverage.
- Modified TSX syntax transpilation passed; full frontend type check, production build and browser tests not performed. Docker/MySQL not available in this environment. Device hardware not tested.
- Run VERIFY_ATTENDANCE_DEVICE_OPERATIONS.bat in a clean extracted copy without server/.env. Run TEST_ATTENDANCE_DEVICE_OPERATIONS_ISOLATED_MYSQL.bat only in a disposable test environment with Docker. Back up the existing database and configuration; use staging before production. Never reset the existing MySQL volume.



---


<a id="guide-attendance-evidence-mysql-connectivity-phase30"></a>

## Source: `ATTENDANCE_EVIDENCE_MYSQL_CONNECTIVITY_PHASE30.md`

# Phase 30 — attendance exception and punch evidence reviews

Base: Phase 29. Adds ten registered FastAPI routes (three list/create/review groups and an attendance parent picker). Three HR-only panels on Attendance and Attendance corrections use the existing database adapter and existing tables.

- Attendance exception review: select a recorded attendance day, open an exception by category, record the decision note, resolve or dismiss. Employee ownership and final-state checks apply. The reviewer cannot be the subject employee. The existing table has no requester column, so creator/reviewer separation beyond the subject employee is not enforced for this register.
- Location exception review: select an existing attendance record, record a site reference and reason, approve/reject with independent HR reviewer or cancel. This is not geofencing or location-permission enforcement.
- Manual punch approval: record proposed local work-day check-in or checkout time, reason reference, and approval/rejection with an independent HR reviewer or cancellation. Historical days only (today permitted); time must be HH:MM. The local time is evidence without timezone conversion. The linked attendance row is optional and must belong to the employee if present. This workflow does not create or modify actual punches, attendance totals, or payroll. Use existing attendance corrections for actual changes.

Transactions, duplicate-open-record checks, employee scope, final-state checks, and audit events are enforced. Existing MySQL definitions are unchanged; no destructive migrations or live employee data accessed.

| Metric | Phase 29 | Phase 30 |
|---|---:|---:|
| MySQL tables | 380 | 380 |
| Tables with detected SQL references | 260 | 263 |
| Without detected references | 120 | 117 |
| Foundation tables | 121 | 118 |
| Implemented extension tables | 100 | 103 |
| API registrations | 732 | 742 |
| Feature contracts | 75 | 75 |

Verification: isolated SQLite Phase 30 API integration, Phase 29 regression, extended CRUD regression, mocked MySQL structural audit, TypeScript syntax transpilation, regenerated source audit. Live MySQL, full TypeScript typecheck/build and browser end-to-end tests have not been executed. Counts represent source evidence, not live functionality certification. Older inventory assertions updated but not all old tests run.

Use a clean test copy with no server/.env to run VERIFY_ATTENDANCE_EVIDENCE.bat. Run TEST_ATTENDANCE_EVIDENCE_ISOLATED_MYSQL.bat on a Docker-enabled host for disposable MySQL testing. Back up existing database and configuration; restore configuration in a separate extracted directory and verify schema/readiness and frontend build in staging before deploying. Do not reset MySQL volumes or apply fresh-install SQL to a populated database.



---


<a id="guide-candidate-search-zero-roles-release-guide"></a>

## Source: `CANDIDATE_SEARCH_ZERO_ROLES_RELEASE_GUIDE.md`

# SASS HRM — Candidate Search & Database: zero candidates / zero job roles

## Changes in this source release (24 November 2026)

- Removed the bundled `imports/candidate_role_catalog.json`, which contained 29 static job-title suggestions.
- The `GET /api/candidate-library/options` endpoint now returns only **distinct job roles present in the current `candidates` table**. With no candidate records it responds with `roles: []`, `role_counts: {}`, and `total: 0`. No role list is hard-coded or hidden.
- The filter displays **Job role (all 0 available)** / **All job roles (0)** when the database has no candidates.
- The existing administrator-only **Clear all candidates** feature is retained: preview, backup reminder, typed confirmation, reason, database transaction, protected interviews and recruiting notes, and audit logging. It deletes candidate rows, stored profiles, uploaded candidate Excel archives and draft hiring-stage records when there are no blocking dependencies.
- Candidate entry and Excel import remain enabled, so adding future candidates will repopulate the job-role options from MySQL.
- **Job Descriptions, job openings, employees, recruitment permissions, payroll, HRM settings, and the AI assistant have not been deleted or reset.**

## Important distinction: source changes vs. live MySQL

This ZIP contains no applicant data seed and the old 29-label catalog is removed. **No production database has been accessed or deleted.** If the live MySQL database contains candidate records, the role filter will continue to show their distinct job roles until an authorized administrator clears those candidates.

To actually empty an existing database, back up MySQL, deploy to staging first, sign in as an HR **Administrator**, open **Talent Management → Candidate Search & Database → Clear all candidates**, review its deletion preview and dependencies, provide a reason (10+ characters), type exactly `CLEAR ALL CANDIDATES`, and confirm. If interviews or recruitment activity reference a candidate, resolve them through approved HR workflows; never force-delete with foreign-key checks disabled.

After deployment/clear, run `VERIFY_ZERO_CANDIDATES.bat` with MySQL configured. This read-only script now checks candidate tables, import archives, stage records and distinct job roles are all zero. For a quick offline source check, run `python scripts/check-empty-candidate-bundle.py` and `CHECK_CANDIDATE_LIBRARY.bat`.

## Test evidence

- Offline candidate library integration test uses an isolated SQLite database and synthetic candidate rows. It checks roles are 0 before import; roles are derived from the four distinct imported titles; and roles return to 0 after an authorized, confirmed clear.
- The bundle test ensures the 29-role catalog and candidate preloads are absent.
- The actual production database and end-to-end browser deployment remain unverified.



---


<a id="guide-career-privacy-mysql-connectivity-phase28"></a>

## Source: `CAREER_PRIVACY_MYSQL_CONNECTIVITY_PHASE28.md`

# Phase 28 — certificate renewals, internal mobility and data correction request reviews

Base: SASS_HRM_ENTERPRISE_MYSQL_CONNECTIVITY_PHASE_27.zip. Adds three HR-admin-only list/create/finalize workflows and two paginated selectors (11 API method/path registrations) using existing MySQL schema and the shared transactional DB adapter. No SQL migration files changed.

- Learning & training: records renewal due date and category for a completed course enrollment. Verifies, rejects or cancels a renewal record. Verification requires continued completed enrollment and a reviewer other than the subject. Does not issue a certificate or automatically renew one.
- Career development: records an internal application for an existing open job, with motivation. Shortlist, reject or withdraw. Rechecks the job is open before shortlisting and prevents self-shortlisting. Does not hire, transfer, or change the job. Shortlisting is the final disposition in this register; any hiring proceeds through existing recruitment workflows.
- HR data quality center: records employee data correction requests and an assigned HR administrator. Records resolution with an evidence reference and a different HR administrator (not the subject); can reject/cancel. This is a manual request register, not an automatic privacy compliance system or a data correction mechanism. Keep sensitive personal values out of free text and evidence references.

All three validate linked records, employee ownership, role permissions, duplicate active records and final-state immutability. Writes and audit entries share transactions. No generic database editor, live data changes or automatic parent updates. HR admin is the permission boundary; forms are hidden from other roles and APIs enforce access independently.

## Source inventory (not live certification)

| Metric | Phase 27 | Phase 28 |
|---|---:|---:|
| MySQL schema tables | 380 | 380 |
| Tables with detected SQL references | 254 | 257 |
| Tables without detected SQL references | 126 | 123 |
| Foundation tables | 127 | 124 |
| Implemented extension tables | 94 | 97 |
| API registrations | 711 | 722 |
| Feature contracts | 75 | 75 |

Audit artifacts regenerated: docs/FULL_INTEGRATION_AUDIT.json, docs/REMAINING_CONNECTIVITY_TABLES.csv, database/FEATURE_TABLE_COVERAGE.csv, module plans and dependency maps. Foundation count is not the same metric as unreferenced table count.

## Verification
Passed new isolated SQLite test career_privacy_reviews_test.py, Phase 27 learning_policy_reviews_test.py, mysql_connection_audit_test.py (mocked read-only MySQL structural checks), mysql_schema_status_test.py (mocked), feature_records_extended_test.py (SQLite), source audit regeneration and TypeScript syntax transpilation of modified React components. Updated inventory assertions in older tests, but did not execute all of them. Live MySQL execution, complete production frontend build and browser end-to-end tests not run. No production database was accessed.

## Deployment
Back up the existing MySQL database and preserve configuration, volumes and encryption keys. Extract the ZIP in a separate folder and restore existing configuration where applicable. Run VERIFY_CAREER_PRIVACY.bat on a clean test copy without server/.env. With Docker available run TEST_CAREER_PRIVACY_ISOLATED_MYSQL.bat for a fresh disposable MySQL database. In staging, run CHECK_ALL_DATABASE_CONNECTIONS.bat, CHECK_MODULE_MYSQL.bat --live, VERIFY_FRONTEND_BUILD.bat and rebuild with START_DOCKER_FULL.bat. Do not reset existing volumes or apply fresh-install SQL to a populated database. Review the remaining 123 unreferenced tables according to their intended workflows rather than treating reference counts as proof of completion.



---


<a id="guide-company-hris-complete-management-upgrade"></a>

## Source: `COMPANY_HRIS_COMPLETE_MANAGEMENT_UPGRADE.md`

# Company Setup & HRIS Import — management upgrade

Base: SASS_HRM_ENTERPRISE_COMPANY_HRIS_IMPORT_UPGRADE.zip. This release is scoped to Company Setup & HRIS Import, including the shared importer in HR Data Quality. Other modules remain as in the base release. No destructive update, new SQL schema, database reset, automatic invitations or automatic account activation is introduced.

## Changes
- Discover XLSX worksheet names using an HR-only endpoint and the existing upload size and archive limits. Select a sheet before inspecting columns; invalid XLSX files and CSV worksheet discovery are rejected.
- Reject whitespace-only or too-short normalized names, designations and locations via the shared employee import validator. Normalize known department names to the stored organization's department spelling in both file and legacy JSON import commits. Retain signed preview/atomic import/duplicate protections.
- Reject control characters in file names, and reject declared Excel worksheet widths beyond 100 columns.
- Search committed import history by filename or administrator name, filter by presence of skipped duplicate records, page older matching batches, and show summary totals for all matches. Display administrator names and IDs. Export matching history to Excel-compatible CSV (up to 10,000 records; larger reports must be narrowed). Protect spreadsheet cells against formula injection and log exports in the audit trail. History does not retain the uploaded workbook or individual salary data.
- Company readiness now shows current, active, inactive and permanently deleted employee counts separately. Report a database/schema read failure as HTTP 503 rather than a misleading zero count. The HR policy check indicates existence of policy records, not publication certification.

## API additions
POST /api/admin/data-quality/import/worksheets
GET /api/admin/data-quality/import/history/summary
GET /api/admin/data-quality/import/history/export.csv
Existing GET /api/admin/data-quality/import/history accepts optional search, outcome and before_id parameters. Existing GET /api/admin/setup/overview adds inactive_accounts and deleted_accounts counts. All endpoints use centralized db() and existing HR authorization. The same existing MySQL tables are used: employees, departments, hr_data_quality_import_history, hr_data_quality_import_settings, audit_events, organization_profile, organization_offices and organization_preferences.

## Verification
Passed isolated SQLite scripts: hris_import_management_test.py, hris_import_safety_upgrade_test.py, data_quality_import_test.py, data_quality_import_schema_test.py, organization_setup_test.py, organization_settings_v26_test.py, data_quality_v38_test.py, mysql_sql_compat_test.py. CHECK_COMPANY_HRIS_SETUP.py passed. All 77 non-declaration TypeScript sources had zero transpilation syntax diagnostics. Full frontend build failed because React, lucide-react, Vite types/dependencies are not installed here. Docker unavailable; live MySQL and deployed browser not verified. Static inventory is not proof of working end-to-end features.

## Deployment
Back up MySQL using BACKUP_MYSQL.bat and preserve existing .env configuration and Docker volumes. Deploy frontend and backend together. Run VERIFY_COMPANY_HRIS_UPGRADE.bat, then TEST_HRIS_IMPORT_ISOLATED_MYSQL.bat (requires Docker and installed dependencies; runs tests in fresh disposable databases) and VERIFY_FRONTEND_BUILD.bat. Verify against a staging MySQL deployment with synthetic records before production. Do not reset data or delete volumes. All existing schemas are retained. Import remains create-only, up to 5,000 rows/10 MiB per upload; rollback of committed batches, employee overwrites, date-filtered history, live SMTP and automatic activation are outside this release.



---


<a id="guide-company-hris-import-safety-upgrade"></a>

## Source: `COMPANY_HRIS_IMPORT_SAFETY_UPGRADE.md`

# Company setup & HRIS import — upgrade

Baseline: SASS_HRM_ENTERPRISE_COUNTRY_TAX_CALCULATOR_UPGRADE.zip. No database definitions, existing employee records, or production configuration are changed.

## Improvements
- Employee HRIS import preview signs the actor, file, settings, expiry and exact accepted employee rows plus skipped duplicate row numbers. Commit revalidates the selection, rejects changes with HTTP 409 and requires a fresh preview. No partial imports on validation errors. Existing preview tokens from before the upgrade must be refreshed.
- Reject duplicate resolved column indexes (including auto-alias collisions), mapping header formula prefixes, invalid Excel sheet names and data beyond the header. Blank optional mappings use defaults. Duplicate checks normalize whitespace consistently with writes.
- Download saved CSV or formatted XLSX template. The workbook uses the configured worksheet, freezes headings, and sets columns to text format. No sample employee data.
- Download CSV validation report of all returned issues and skipped duplicate row numbers. Error details remain in the preview, not a persistent file store. The first 20 issues are displayed on screen.
- Import history can load older batches, 50 at a time, using a cursor; displays administrator ID and UTC timestamp. Existing default history API response shape is unchanged.
- Prevent overlapping local UI import operations and clear stale previews on retries. Readiness refresh ignores stale responses; successful imports refresh readiness and employee data. Current workforce counts exclude permanently deleted accounts.
- Existing company profile, organization settings, offices, cost centers, departments, provisioning, data-quality and audit modules remain connected via their existing APIs. Imported accounts are inactive; no existing employee is overwritten. No automatic invitation or payroll changes.

## API and tables
New GET /api/admin/data-quality/import/template.xlsx. Existing GET /api/admin/data-quality/import/history accepts optional before_id. Preview, commit and settings routes are unchanged in path. HR permissions remain enforced. Tables: employees, departments, hr_data_quality_import_settings, hr_data_quality_import_history, organization_profile, organization_offices, organization_preferences, audit_events.

## Verification
Passed: hris_import_safety_upgrade_test.py, data_quality_import_test.py, data_quality_import_schema_test.py, organization_setup_test.py, organization_settings_v26_test.py, data_quality_v38_test.py, mysql_sql_compat_test.py; CHECK_COMPANY_HRIS_SETUP.py and scripts/check-feature-pages.py. All 77 frontend TypeScript/TSX files passed syntax transpilation (not full type checking or production build). Source inventory: 380 tables, 75 feature contracts, 582 API registrations; 215 tables with detectable SQL references, 166 database foundations. Existing SQL files unchanged. Live MySQL blocked: Docker unavailable. Full browser, Vite production build and complete regression suite not run. Shared global import settings remain administrator-managed; concurrent operations must preview again when configuration or accepted rows change. History is retained; no history deletion is introduced.

## Deployment
Back up MySQL and application. Deploy updated backend and frontend together; run VERIFY_COMPANY_HRIS_UPGRADE.bat in a clean test copy. TEST_HRIS_IMPORT_ISOLATED_MYSQL.bat is provided for a separate temporary MySQL 8.4 Docker container; not executed here. Rebuild frontend and verify small synthetic CSV/XLSX imports in staging. Keep existing .env and MySQL volumes. No new schema migration required if existing full schema is installed. Do not delete or reset database volumes.



---


<a id="guide-company-hris-setup-update-guide"></a>

## Source: `COMPANY_HRIS_SETUP_UPDATE_GUIDE.md`

# Company Setup & HRIS Import — update

This release integrates the existing administrator-only, database-backed CSV/XLSX HRIS importer into **People Management → Company Setup & HRIS Import**. The older fixed-column CSV-only importer has been replaced on that page, avoiding two competing import workflows. The same importer remains available in HR Data Quality Center.

## Settings and workflow

- Configure duplicate handling (reject/skip), date format, worksheet, default role/work mode, trimming, blank-row skipping, maximum rows and column mapping.
- Download a template, choose CSV/XLSX, inspect columns, preview errors and confirm the import. Backend validation and role permissions remain enforced.
- View import history. Imported accounts are inactive and existing employees are not overwritten.
- Access organization settings, account provisioning, data-quality reviews and audit history from the setup page.
- After import, refresh workspace employee data.

## Deployment

1. Back up MySQL and the deployed application.
2. Apply the updated frontend source and rebuild (`cd web && npm ci && npm run build`).
3. Deploy the new frontend, retaining the existing backend and MySQL database.
4. Verify with an administrator using a **small, non-production test workbook**: inspect, preview, commit, verify directory and history; verify a non-admin cannot access import APIs.
5. Run `python CHECK_COMPANY_HRIS_SETUP.py` and `python scripts/check-feature-pages.py`.

No new MySQL migration is needed **if** the existing HR Data Quality import migration (`database/17_HR_DATA_QUALITY_IMPORT_ADD_ONLY.sql`) was already applied. Otherwise apply that migration safely after backup. Do not reset MySQL volumes. No candidate data is preloaded.

## Limitations

Static TypeScript syntax and navigation checks passed. Existing importer backend tests and schema checks passed. Full Vite production build, live MySQL execution and real browser import were **not** verified in this environment. This release does not change live HR data or deploy to your website.



---


<a id="guide-consolidation-audit-2026-11-30"></a>

## Source: `CONSOLIDATION_AUDIT_2026-11-30.md`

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



---


<a id="guide-consolidation-release-notes"></a>

## Source: `CONSOLIDATION_RELEASE_NOTES.md`

# SASS HRM Enterprise — Consolidation release

This is a separate copy of the supplied V9 package. The original archive and any live tenant/database were not modified.

## Audit decisions

| Overlapping screens or records | What changed |
| --- | --- |
| Employee Request Desk and HR Helpdesk | One **HR Service Center** sidebar entry, two workflow tabs, and a combined SQL-backed case queue. The queue shows role-authorized case summaries, supports type filtering and bounded pagination, and refreshes after writes. Existing service-request and helpdesk URLs still work. |
| Recruitment ATS, Candidate Search & Database, and Interviews | One **Recruitment Workspace** sidebar entry and three workflow views. Existing job descriptions, candidate matching, and interview tracking stay available through their original links and API contracts. |
| Candidate core records and imported profile data | Already linked by candidate ID. The ATS query joins candidate profiles to candidate records. The separate profile table and hiring/application history were not flattened or deduplicated by name or email. |
| Request approvals, ticket triage, and conversation history | Kept source tables and write endpoints. The queue reads tickets and service requests in one SQL statement. Source type is part of the case identity, so a ticket and request can have the same numeric ID without colliding. Existing statuses, ownership rules, category configuration, and messages remain distinct. |
| Employee HRIS vs account administration; payroll workbench vs payslip history; employee documents vs secure vault; assigned work vs reusable templates | Kept distinct. Differences in authorization, retention or lifecycle make destructive table or workflow merges inappropriate. |

The combined queue is a **read integration**, not a physical merge. It adds no database tables and requires no schema migration. Employee and manager visibility remains limited to their own cases, while the HR Administrator role has cross-employee visibility, matching the original case endpoints. The queue does not expose message content or case descriptions.

Also fixed inherited TypeScript build errors in the floating AI integration, spreadsheet request headers, organization forms, and assistant tabs. Configuration, existing endpoints, and supported deployment paths remain compatible.

## Before installing

1. Back up MySQL and uploaded files. Test this ZIP against a **staging copy** using the normal configuration and the setup instructions in `README.md`; do not run a fresh database installer over an existing database.
2. Deploy the backend and frontend together. The new frontend calls `GET /api/service-center/cases`; old frontend versions still work with the updated API.
3. For a frontend build, run `npm ci` then `npm run build` from `web`.
4. Sign in to staging as an employee and an HR Administrator. In **Talent Management → HR Service Center**, create a synthetic service request and support ticket, check both appear, change status with the authorized HR account, and refresh. Confirm a second employee cannot see those cases.
5. Open **Recruitment Workspace** and check Candidate Search, the ATS and interviews with authorized test accounts. Before going live, verify any other production integrations that your deployment depends on.

## Tests and limits

- Run `python service_center_test.py` from `server` with backend requirements installed. It starts an isolated SQLite instance and tests authentication, permissions, filtering, pagination, independent IDs, and recorded status and conversations.
- The frontend type check and Vite production build passed. A Chromium smoke test against that built frontend and an isolated SQLite backend passed sign-in, creating both case types, filtering the combined queue, reload persistence, cross-account privacy, and recruitment navigation. The browser regression is in `tests/consolidated_browser_smoke.cjs`. It is only for disposable test instances.
- Nine backend suites passed: service center, catalog management, culture suite, talent operations, candidate import/library, hiring pipeline, feature integration, route audit, and MySQL SQL compatibility. The read-only route audit exercised 332 role-scoped calls.
- The new route and table references are reflected in the generated inventory files. Static schema coverage does not verify a deployed MySQL instance.
- This release does not certify every HRM workflow, a live MySQL deployment, or an external AI provider.



---


<a id="guide-country-tax-calculator-install-guide"></a>

## Source: `COUNTRY_TAX_CALCULATOR_INSTALL_GUIDE.md`

# SASS HRM — Country Tax Calculator update (16 Nov 2026)

## What changed

`Compensation → Tax calculator · Global` now offers reference salary-income-tax estimates for:

| Country | Currency | Rule year | Available options |
| --- | --- | --- | --- |
| India | INR | FY 2026–27 | New or old regime (old: under 60) |
| United Kingdom | GBP | 2026–27 | England/Wales/Northern Ireland or Scotland |
| United States | USD | 2026 | Single, married filing jointly, head of household, married filing separately (federal only) |
| Australia | AUD | FY 2026–27 | Full-year resident entitled to tax-free threshold |
| United Arab Emirates | AED | 2026 | Employment salary (0 federal personal income tax) |

The form accepts annual or monthly input (the latter is multiplied by 12), conditionally allows annual deductions, and gives annual and illustrative monthly income-tax estimates, gross less income tax, effective income-tax percentage, a progressive bracket breakdown, local-currency formatting and client-side CSV export. The tax breakdown, included limitations, rule date and official sources are surfaced in the interface. Every operation requires a logged-in SASS HRM session; personal salary calculations are not saved to MySQL. The subsequent Country Tax Calculator reference-history upgrade stores only HR-recorded rule references in the existing `tax_rule_set_revisions` table.

### Scope limits

These results **cannot be used as official payroll withholding, payslips or tax filings**. No state or province tax, national-insurance/social-security deductions, Medicare levy, VAT, tax credits or international tax treaties are modeled. India high-income salaries above INR 50 lakh are deliberately blocked because of surcharge complexity. US extra deductions are disabled rather than silently combining the standard deduction with unsupported itemization. UK other deductions are assumed eligible and are only indicative; actual relief varies. Australia assumes a full-year tax resident. The UAE result is **only** UAE federal personal income tax on employment salary; other obligations can arise.

The existing Indian payroll workbench has **not** been extended to run US, UK, Australian or UAE payroll, and it has not been connected to this estimate screen. Rules apply to the named fixed year only; revise and revalidate them before future tax years.

## Safe installation

1. Back up your running HRM deployment and MySQL database. **Do not reset MySQL volumes.**
2. Deploy the updated application source, retaining your existing environment variables and data volumes.
3. Rebuild and restart the frontend and API for the new calculator routes: `docker compose -f docker-compose.full.yml up -d --build` from the project root *only if this matches your current deployment*. If the service names/compose file differ, follow your existing deployment procedure.
4. Hard-refresh the browser. Open `Compensation → Tax calculator · Global` and verify the five country choices.
5. Run `CHECK_COUNTRY_TAX_CALCULATOR.bat` on Windows or `python server/country_tax_calculator_test.py` with the server requirements installed. Check the MySQL schema with `python server/full_mysql_schema_test.py`.
6. Complete `npm ci && npm run build` in `web/` with internet access and perform actual browser and deployed-API smoke tests before production use.

**MySQL migration:** None required for this update. It adds no tables, does not import candidate data and does not alter any existing employee, salary or payroll records.

## Source references / rule date

- India — government income-tax estimator / Finance Act tax rate guidance: https://www.incometax.gov.in/iec/foportal/help/all-topics/e-filing-services/income-and-tax-estimator-um
- UK, including Scotland rates — HMRC 2026–27: https://www.gov.uk/government/publications/rates-and-allowances-income-tax/income-tax-rates-and-allowances-current-and-past
- US 2026 federal brackets / standard deductions — IRS Revenue Procedure 2025-32: https://www.irs.gov/irb/2025-45_IRB
- Australia 2026–27 full-year resident ordinary taxable income — ATO: https://www.ato.gov.au/tax-rates-and-codes/tax-rates-australian-residents
- UAE — UAE Government taxation reference: https://u.ae/en/information-and-services/finance-and-investment/taxation

Official rates were cross-checked on 16 November 2026. Exact personal liability requires case-specific advice and current legal review.



---


<a id="guide-country-tax-reference-history-upgrade"></a>

## Source: `COUNTRY_TAX_REFERENCE_HISTORY_UPGRADE.md`

# Country Tax Calculator — comparison and reference history

## Changes
- Five existing fixed-year country estimates (India, UK, US, Australia and UAE) and their existing calculation engine are unchanged. This release does not claim that the rates have been independently revalidated against current tax law.
- Compare India old/new regimes, UK standard/Scotland regional scenarios, or four US federal filing scenarios on the same annual gross salary in the same currency. These are hypothetical comparisons, not a recommendation or determination of tax residence or filing eligibility. India additional deductions apply only to the old-regime scenario. UK deductions use the existing assumed eligibility model; US extra deductions remain rejected.
- Annual/monthly salary and income-tax estimates, effective rates, bands, sources, limitations, and a more informative single-estimate CSV. Monthly net display excludes only the estimated income tax, not other payroll deductions.
- Changing inputs invalidates outstanding calculation requests, and changing the country clears salary/deductions to avoid silently interpreting the prior amount in another currency.
- HR-only rule reference history: explicitly record the shipped reference data (bands, baseline allowance, assumptions, source, named period and SHA-256 of the existing engine source). No personal salary or deductions are saved. Duplicate current snapshots reuse the same revision. History lists the latest 100 snapshots per selected country; older rows are preserved. This is a record of the application reference, not legal approval, custom rate editing, or an active rule override.
- APIs: POST `/api/payroll-v2/tax-compare`, GET `/api/payroll-v2/tax-rule-history?country=IN`, POST `/api/payroll-v2/tax-rule-history`. Authenticated access for comparison, HR admin only for history. Parameterized SQL, transaction locking and audit events. Existing `tax_rule_set_revisions` table, employee FK and audit table; no schema change. Reference history uses UTC creation timestamps. Existing salary packages and payroll records are not touched.

## Installation
Back up the running application and MySQL data. Deploy both backend and frontend using your existing deployment process. Retain `.env` and MySQL volumes. Do not reset data. Navigate to Compensation > Tax calculator · Global. HR administrators can select a country and record its reference history. Personal tax estimates remain independent of payroll snapshots and do not run international payroll or submit tax filings.

## Verification
Run `VERIFY_COUNTRY_TAX_UPGRADE.bat` in a clean copy. `TEST_TAX_REFERENCE_ISOLATED_MYSQL.bat` requires Docker Desktop, Python requirements, and no server/.env file in the test copy; it runs a synthetic test in its own temporary container. `VERIFY_FRONTEND_BUILD.bat` requires the frontend npm dependencies. Live MySQL and actual deployed browser operation have not been verified. Source-only audit: 380 tables, 215 direct reference detections, 166 foundations needing review, 55 implemented extensions, 581 API registrations, 75 feature contracts. The static inventory is not full operational verification.



---


<a id="guide-coverage-planner-controls"></a>

## Source: `COVERAGE_PLANNER_CONTROLS.md`

# SASS HRM Enterprise: team leave and coverage controls

This builds on **Leave Policy Controls**. Upgrade frontend and backend together. This release does not add a database migration or change existing leave records.

- In **Team leave & coverage planner**, use **Jump to month** to open a month directly. **Current month** returns to the organization-local month without clearing the current department filter. With the default month selected, a saved time zone change can update the calendar month; a month explicitly selected by the user is kept. The date suggested for a new plan in the current month uses the saved organization zone.
- **Coverage warning days** counts the same highlighted days as **Daily coverage review**, including visible backup conflicts. Multiple problems on the same date count as one day. The plan list can open the first affected date for a backup absence or double booking.
- **Coverage settings** protects the HR threshold and weekday option against stale saves. If two administrators open the form and one saves first, the other must load the latest settings and reapply their changes. No settings or leave records are changed by the rejected save.

## Staging checks

1. As HR, open **Coverage settings** in two browser tabs. Change and save the threshold in one, then try saving a different value in the other. Verify the second save is rejected, the saved value is preserved, and **Load latest settings** restores it to the form.
2. Select a department, jump to another month, and select **Current month**. Verify the department remains selected. Check the calendar zone against **Organization settings → Company identity**.
3. With synthetic backup leave and double-booking fixtures, verify the warning tile matches the daily review count. Use the affected-day buttons in the plan list and verify the expected date and warning appear. Verify a manager and employee cannot see leave details outside their scope.
4. Keep existing MySQL volumes. Test in a separate staging copy rather than resetting a live database.

Automated checks: `python scripts/test-consolidation.py --jobs 8`, `node tests/coverage_controls_review.mjs` (with frontend dependencies installed), and `npm run build` in `web`. These checks do not verify the live MySQL deployment or browser session.



---


<a id="guide-coverage-service-mysql-connectivity-phase32"></a>

## Source: `COVERAGE_SERVICE_MYSQL_CONNECTIVITY_PHASE32.md`

# Phase 32 — coverage tasks, service escalations and advisory blackout planning

Base: Phase 31, unchanged SQL schema. HR-only controls in Team leave & coverage planner, HR Service Center and Leave management. Eleven new API method/path registrations, including parent lookup and paginated record lists.

- Coverage handover tasks: select existing plan, primary/backup assignee, title and due date within plan window; mark done or cancel. Duplicate open tasks rejected. Finalizing done validates the current plan assignment and dates. Archived plans are not selectable. Tasks are HR-tracked; not yet exposed to employee self-service, and plan deletion does not auto-cancel linked tasks.
- HR service ticket escalations: choose an existing open ticket, active HR assignee, level 1–5 and reason. One open escalation per ticket, assigned administrator resolves or HR cancels; terminal decisions preserved. This is a separate escalation register; it does not automatically reassign or close the original ticket, send email or implement an SLA timer.
- Advisory leave blackout planning: choose a department or explicitly select company-wide, start and end dates, reason, independent HR approval/rejection or cancellation. Approved entries can be cancelled. This is a planning register only, not an automated leave restriction or legal determination; it does not change pending/approved leave or leave balances. Overlapping planning entries are allowed.

All three use explicit parameterized SQL, HR permissions, transaction locks, state validation and audit history. SQLite startup creates test-only equivalents. Existing MySQL tables are used, so no fresh-install SQL or schema reset is required.

| Metric | Phase 31 | Phase 32 |
|---|---:|---:|
| MySQL table definitions | 380 | 380 |
| Static SQL references | 265 | 268 |
| Without detected reference | 115 | 112 |
| Foundation-only tables | 116 | 113 |
| Implemented extension tables | 105 | 108 |
| API registrations | 749 | 760 |
| Feature contracts | 75 | 75 |

Verification performed: Phase 32 isolated SQLite API tests (role checks, parent scope, valid dates/assignee, duplicate prevention, independent approvals, audit failure rollback and preserved parent records), Phase 31 isolated regression, extended CRUD regression, mocked MySQL structural audit, modified TypeScript syntax transpilation. Regenerated source audit and feature maps. Not verified: live MySQL, production TypeScript type checking and bundle, browser end-to-end, all legacy tests. No claim of complete integration based on static coverage.

Use VERIFY_COVERAGE_SERVICE.bat in a clean test copy without server/.env; TEST_COVERAGE_SERVICE_ISOLATED_MYSQL.bat requires Docker and runs the same tests on a fresh disposable MySQL database. Back up existing DB/configuration and test deployment in staging; never reset the current MySQL volume.



---


<a id="guide-database-266-feature-connectivity-guide"></a>

## Source: `DATABASE_266_FEATURE_CONNECTIVITY_GUIDE.md`

# SASS HRM — SASS INNOVATIONS ENTERPRISE
## 266-table database upgrade and feature-connection guide

### What was delivered

This is an **additive source-code release**, developed from the latest branded
263-table Saritha/JD million-row import release. It includes 3 new MySQL tables
that have administrator-facing APIs and screens, plus operational recruitment
APIs that use 4 existing previously schema-only tables.

**New tables (migration 22):**
- `database_verification_runs`: HR-admin initiated audit snapshots, totals and run status.
- `database_verification_findings`: missing schema objects and table access failures.
- `database_module_checks`: inventory-based table counts per business domain.

**Previously unused tables now connected to business workflows:**
- `recruitment_match_runs` and `recruitment_match_results`: save up to 100
  point-in-time advisory ATS matches and scanning metadata per requested run.
- `recruitment_match_review_notes`: manager or HR reviewer notes.
- `candidate_shortlist_decisions`: HR-admin decision records; does not move a
  candidate's hiring stage or automatically reject anyone.

The *Recruitment ATS* and *Candidate Search & Database* screens use a shared
`JobDescriptions` component; both now show Save ATS Results, saved runs, human
review, and HR shortlist controls. The *Developer Console* can inspect the
schema, review domain table coverage, and explicitly save an audit snapshot.

### Upgrade procedure for an existing 263-table database

1. **Back up** the production MySQL database and verify the backup can be
   restored. Do not delete Docker volumes, reset the Railway plugin, or run the
   `02_FRESH_INSTALL_ALL_IN_ONE.sql` file against a populated database.
2. Test the release on a **staging copy** of the database, including role
   permissions and complete business workflows.
3. Apply `database/22_DATABASE_VERIFICATION_HISTORY_ADD_ONLY.sql` in MySQL
   after confirming that migrations 1–21 have already been applied. The file
   has exactly three `CREATE TABLE IF NOT EXISTS` statements and no DML,
   `DROP`, `TRUNCATE`, `ALTER` or cascading deletes.
4. Deploy the **backend and frontend together** from the same ZIP to
   Railway/Vercel or your own hosting service. Preserve production secrets,
   `JWT_SECRET`, `MYSQL*` settings and live volumes.
5. Run `CHECK_MYSQL_266_TABLES.bat /LIVE` from Windows with the configured
   MySQL environment. This performs read-only verification. You can also run:

   ```bash
   cd server
   python mysql_feature_schema_integrity.py --file-only
   python check_all_mysql_connections.py --probe-tables
   ```

6. Log in as an HR administrator, open **Developer Console → MySQL database
   connectivity**, select **Verify all database tables** and inspect the
   domain-coverage and missing-object results. **Save verification snapshot**
   only if you intentionally want to persist an audit record.
7. In **Recruitment ATS / Candidate Search**, select a JD, calculate the ATS
   match estimate, choose **Save ATS results to MySQL**, open the saved run,
   and record a human review or HR shortlist decision. Confirm that the
   original candidate stage and candidate list remain unchanged.

### What verification means

The offline validator checks all bundled table/column/index/foreign-key
statements and their agreement across canonical, manual and fresh-install SQL.
The live validator additionally checks the connected database name, table and
column presence, index and foreign-key definitions and optional zero-row table
access. **Neither test alone proves a feature's application workflow works.**

The maintained static inventory still identifies **131 database-foundation
items without completed workflow certification**. Those require separate
business APIs/screens, access-control design and live end-to-end tests. The
static analyzer finds **136 tables directly referenced in backend SQL**; this
is not a certificate of production functionality or full read/write coverage.
The 266-table archive is not an automatically executed live migration.

### Performance, security and operational notes

- Every matching run scans candidates in batches, saves at most 100 scored
  results, and never persists full resumes, emails, passwords, or personal
  candidate profile payloads.
- Only HR admins can save the database verification snapshot and make
  shortlist decisions. HR admins and managers can save/view matching runs and
  record advisory review notes. Employees cannot access these endpoints.
- Historical match snapshots can outlive a deleted JD, with their optional
  `job_description_id` cleared by MySQL `ON DELETE SET NULL`. The candidate
  and associated review history are preserved for audit; handle data retention
  in accordance with your organizational policy.
- Very large JD workbooks use the existing streaming importer. The 1,000,000-
  row logical ceiling is not a guarantee of completion within hosting limits.
- Production MySQL, production Vite build and hosted Railway/Vercel browser
  journeys were **not** available to execute in this environment. Test those
  before production rollout.



---


<a id="guide-database-266-integration-report"></a>

## Source: `DATABASE_266_INTEGRATION_REPORT.md`

# SASS HRM — SASS INNOVATIONS ENTERPRISE
## MySQL feature connectivity implementation — 23 November 2026

### Release inventory

| Metric | Previous | Current | Net addition |
|---|---:|---:|---:|
| MySQL tables | 263 | **266** | 3 |
| Declared columns | 2,174 | **2,196** | 22 |
| Named indexes | 320 | **324** | 4 |
| Foreign-key relationships | 497 | **500** | 3 |
| Database-foundation tables requiring further workflow certification | 135 | **131** | 4 existing tables operationalized |

Original **263 existing table definitions were verified unchanged** from the
supplied previous-release ZIP. No bundled candidate records, payroll records,
passwords, or production data were added or removed.

### Connected features and files

| Feature | Backend endpoint(s) | Database table(s) | Frontend |
|---|---|---|---|
| Save advisory JD matching snapshot | `POST /api/job-descriptions/{id}/match-runs` | `recruitment_match_runs`, `recruitment_match_results` | Candidate Search & Recruitment ATS |
| View historical scores | `GET /api/job-descriptions/{id}/match-runs`, `GET /api/job-descriptions/match-runs/{id}` | same | Candidate Search & Recruitment ATS |
| Human reviewer notes | `POST/GET /api/job-descriptions/match-results/{id}/reviews` | `recruitment_match_review_notes`, `recruitment_match_results` | Candidate Search & Recruitment ATS |
| HR shortlist decisions | `POST/GET /api/job-descriptions/{id}/shortlist` | `candidate_shortlist_decisions` | Candidate Search & Recruitment ATS |
| Database domain coverage | `GET /api/admin/database/feature-coverage` | read-only schema metadata and maintained inventory | Developer Console |
| Save/view database checks | `POST/GET /api/admin/database/verification-runs` | 3 new verification tables | Developer Console |

The new score storage does **not** change the recommendation algorithm or
candidate hiring stage. Scores remain subjective estimates and require human
judgment. Database-verification snapshots contain only schema object names,
counts, and sanitized flags, not HR record content or raw connection errors.

### Offline verification

- Canonical, manual and fresh-install DDL parity: **PASS**.
- 266 tables, 2,196 columns, 324 named indexes, 500 FK links: **PASS**.
- Add-only migration and preserved previous 263 table definitions: **PASS**.
- Feature inventory exactly covers 266 tables: **PASS**.
- New isolated HTTP/API integration test (admin roles, candidate
  preservation, saved ATS scores, human review, shortlist, historical JD
  deletion, database snapshots): **PASS**.
- Selected backend suites for JD import (including increased limit),
  candidate library, HRIS import, expenses, assets, payroll controls,
  biometric attendance, hiring stages, MySQL audit/readiness and schema
  integrity: **PASS**.
- 73 application navigation routes: **PASS**.
- Frontend App.tsx/JobDescriptions.tsx TypeScript syntax parse: **PASS**.
- The complete automated regression suite, `npm run build`, real MySQL
  migration and live browser/hosting tests: **NOT VERIFIED**.

### Important gap

**Not all 266 tables are certified end-to-end.** The source analyzer reports
136 tables with detectable backend SQL references and 131 classified
schema-only foundations. Static reference counts do not prove all CRUD flows,
permissions, business rules or browser journeys. Full enterprise coverage
requires further implementation and staging/production integration tests.

### Install and safety

Follow `DATABASE_266_FEATURE_CONNECTIVITY_GUIDE.md` and apply the new
`database/22_DATABASE_VERIFICATION_HISTORY_ADD_ONLY.sql` on an existing
263-table database only **after a verified backup**. Never reset MySQL volumes.
This package does **not** modify any live SASS HRM site or database.



---


<a id="guide-database-connection-audit-report"></a>

## Source: `DATABASE_CONNECTION_AUDIT_REPORT.md`

# SASS HRM Enterprise — Database Connectivity & Feature Mapping Audit

**Date:** 16 November 2026  
**Base:** Latest available SASS HRM Enterprise 193-table project release  
**Scope:** Database definitions, API database readiness, MySQL table accessibility, integration inventory, authorization and offline regressions.

## Result

This update strengthens the **existing** 193-table database integration. It does **not** claim that all HRM features have been fully implemented or run against live MySQL.

| Check | Result |
|---|---|
| Declared MySQL tables | 193 |
| Declared columns | 1,539 |
| Named indexes | 187 |
| Foreign-key references | 311 |
| Tables referenced by backend SQL source | 118 (static source scan) |
| Additional schema-only database foundations | 75 |
| Candidate records preloaded by installer | 0 |
| Schema parity / migration source checks | Passed |
| 18 selected backend regression scripts | Passed (isolated tests) |
| New MySQL metadata and access simulator tests | Passed |
| Edited TSX syntax parser | Passed |
| Real MySQL/table privilege checks | **Not executed** |
| Full Vite build | **Not executed** |
| Logged-in browser workflows | **Not executed** |

### Correct interpretation

118 tables have direct SQL references detected in current backend code, but this **does not certify** their full end-to-end workflows. The other **75 recently added tables** are explicitly database-only foundations for employee operations, attendance/leave, payroll reviews, recruitment, integrations and compliance. Their required screens, APIs, fine-grained permission rules, audit policies and actual workflows still need to be built and tested.

## Implemented in this update

1. `GET /api/ready`: the backend checks the actual database and opens seven essential module tables using zero-row SQL queries. It returns 503 on failure. Docker API health checks now use `/api/ready` rather than a shallow status check.
2. `GET /api/admin/database/status?probe_tables=true`: HR-administrator-only, read-only MySQL audit. Queries `INFORMATION_SCHEMA` for tables, columns, indexes and foreign keys, and tests zero-row SELECT on each of 193 expected tables. It verifies the configured database name and will not automatically apply schema changes.
3. Developer Console: **Verify all database tables** control with table counts, accessibility, schema completeness, missing object counts, and the 75 foundations clearly separated.
4. `server/check_all_mysql_connections.py`: command-line read-only verifier for the running database; returns nonzero status if the schema or table access is incomplete.
5. `CHECK_ALL_DATABASE_CONNECTIONS.bat`: Docker-based Windows verifier that preserves MySQL named volumes.
6. `CHECK_DATABASE_INTEGRATION_OFFLINE.bat`: source and simulated-connection checks without a live database.
7. `database/FEATURE_TABLE_COVERAGE.csv` plus generator for all 193 tables, recording static SQL usage and schema-only classification; checked by CI.
8. Added regression tests for missing tables, missing columns/indexes/FKs, wrong database, table privilege errors, metadata casing, read-only behavior, and readiness HTTP 503.

### Database safety

- **No database tables or columns were added or dropped in this update.** The authoritative 193-table SQL and existing migration history are preserved exactly.
- No payroll, candidate or employee rows have been inserted, edited or deleted by this work.
- The migration/install process was not run against a live database. **Do not run fresh-install SQL against an existing schema.**
- No fingerprint/iris biometrics, passwords, payroll amounts or contact details are read by the new diagnostics.
- Existing zero-candidate preload remains intact.

## How to verify on your Windows server

1. Back up MySQL and test the backup restore procedure.
2. Extract the updated project and deploy its frontend/backend code using your existing configuration and volumes.
3. Run `CHECK_DATABASE_INTEGRATION_OFFLINE.bat` to confirm bundled schema parity and offline tests.
4. Run `CHECK_ALL_DATABASE_CONNECTIONS.bat` to verify the **actual** MySQL instance, metadata and table SELECT privileges. A successful result shows 193 of 193 accessible tables when all are present.
5. Sign in as an authorized HR admin and use **Developer Console → Verify all database tables**.
6. Rebuild the frontend using `npm ci` and `npm run build`. Confirm no TypeScript/Vite errors.
7. Test all critical HRM workflows using authorized test records on a staging deployment: employee CRUD, candidate Excel import, hiring stages, attendance, salary packages, payroll review, documents, and permissions. Check audit logs and backup/restore.

If the database check fails, **do not reset volumes**. Fix the missing object, incorrect configured schema, or MySQL grants after reviewing the appropriate additive migration and a verified backup.

## Important limitations

The tool environment did not have a running Docker/MySQL service or a complete frontend dependency installation. Consequently, the **live database connection, real MySQL execution, full frontend build and complete interactive browser testing are not verified**. The checks above establish stronger readiness and detect structural or permission failures, not perfect functioning of every feature.

See `DATABASE_CONNECTION_VERIFICATION_GUIDE.md` inside the ZIP for step-by-step deployment and diagnostics.



---


<a id="guide-database-connection-verification-guide"></a>

## Source: `DATABASE_CONNECTION_VERIFICATION_GUIDE.md`

# SASS HRM — database connection and integration verification

This update keeps the **193-table MySQL schema** unchanged. It strengthens
verification and makes the difference between *stored database definitions*
and *completed HRM workflows* visible. Do not add more unused tables merely
for a larger table count.

## Existing coverage

The project contains 193 tables, 1,539 columns, 187 named indexes and 311
foreign-key references. `database/FEATURE_TABLE_COVERAGE.csv` lists all 193.
A static source scan detects SQL references for 118; the 75 tables added as
advanced/workflow/operational/planning foundations have no direct backend SQL
references. Those 75 are **not yet implemented business features**; table
creation does not supply the validation, permissions, APIs, frontend pages,
workflow events or audit/retention behavior needed for safe use.

The existing Candidate Search database starts with zero preloaded candidate
records; this update does not add SQL seeds, candidate rows or payroll rows.

## New behavior

1. `GET /api/ready` is a lightweight zero-row read probe of seven core HRM
   tables. Docker now uses it for the API health check; a missing required
   core table or failed DB connection produces HTTP 503 (not a false green).
2. `GET /api/admin/database/status?probe_tables=true` is HR-admin-only and
   checks the *active* database against the packaged schema (tables, columns,
   named indexes and foreign keys), plus zero-row SELECT access to every
   declared table. It does **not** silently install/modify the database.
3. Developer Console has a **Verify all database tables** action and displays
   schema-only foundations separately from verified database accessibility.
4. `server/check_all_mysql_connections.py --probe-tables` performs the same
   read-only check in the backend container.
5. The CSV inventory is regenerated from existing SQL and Python sources by
   `server/database_feature_coverage.py` and checked in CI.

## Safe Windows setup and checking

1. Back up MySQL and verify the backup can be restored before upgrading.
2. Extract the full release, copy/configure `.env` and `server/.env` using
   existing credentials; do not expose passwords or JWT secrets in reports.
3. Use the Docker full stack's existing MySQL service and volumes. Do **not**
   run `docker compose down -v`, remove volumes, or import fresh-install SQL
   over an existing database.
4. Run `CHECK_DATABASE_INTEGRATION_OFFLINE.bat` for schema and source checks.
5. Run `CHECK_ALL_DATABASE_CONNECTIONS.bat` to bring up MySQL (not reset it),
   build the backend verifier, inspect metadata and verify zero-row table
   access. This script does not add tables or change business data.
6. Open Developer Console as an authorized HR administrator and click
   **Verify all database tables**. Resolve reported missing objects or
   access failures before editing HR information.
7. Run the full build / live-stack checker and authorized browser smoke tests;
   separately verify actual insert/edit/delete, candidate import, attendance,
   payroll review and approvals on a backed-up test deployment.

### If the live check fails

- Database unreachable: check MySQL container health, hostname, password,
  port and the selected `MYSQL_DATABASE`.
- Missing table/column/index/FK: follow versioned **additive** migrations,
  after a tested backup. `CREATE TABLE IF NOT EXISTS` does not repair schema
  drift and is not a substitute for reviewing existing definitions.
- Table access denied: update MySQL grants appropriately; do not use root
  credentials for the HRM API. Check the least-privilege access model.
- Wrong database: stop; do not apply migrations to another schema.

## Limitations

The checks do **not** prove all 193 tables have completed business APIs, nor
that all modules work perfectly in a browser. The 75 foundation-only tables
need their own controlled implementation before they can be used for real
payroll, employee, hiring, training or compliance workflows. No live MySQL,
Docker, production frontend build or browser workflow was executed in this
release environment. Existing customer data remains unchanged until deployed.



---


<a id="guide-database-provisioning-controls"></a>

## Source: `DATABASE_PROVISIONING_CONTROLS.md`

# SASS HRM Enterprise: Database provisioning

SASS HRM uses **one MySQL database** for all modules, not a separate database per feature. This release carries the complete **290-table, 2,331-column** schema. It does not prepopulate employees, passwords, candidates, or payroll records. Some tables support future workflows and their presence does not establish that a screen or API exists.

## Pick the right installation path

| Situation | Use |
| --- | --- |
| New manual setup, default name `sass_hrm` | Run `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` in the MySQL client. It requires a **new** database name and must stop on any error. Do not use `--force`. |
| New manual setup, custom name | Generate a SQL file offline: `python scripts/prepare-mysql-install.py --database sass_hrm_staging --output sass_hrm_staging_fresh.sql`. Review it, then apply it to the intended MySQL server (without `--force`). Set `MYSQL_DATABASE` to the same name for the app. |
| New Docker Compose setup | Use the regular project setup so MySQL creates the configured database and the API initializes its schema. Do not also run the fresh SQL against that existing database. |
| Existing installation | Back up the intended database and verify the backup. Start with the read-only audit. In staging, use the guarded update path after reviewing the missing tables/columns. Never run the fresh-install file or reset an existing volume. |

## Existing database checks

- For manually configured MySQL, run `python server/schema_audit.py --live` in the backend Python environment. This loads `server/.env` if present; explicit environment variables take precedence. The file-only modes do not read `.env`.
- Docker/Windows users can use the existing `INSTALL_FULL_MYSQL_SCHEMA.bat` **only after backing up and staging**. The installer now prompts for the exact database name and for `APPLY`, and refuses a different database. It can add missing tables/indexes and only those legacy columns the startup installer already supports (including the document deletion marker and leave category controls). Unknown missing columns still stop the repair. The existing work-email normalization and duplicate preflight still apply. MySQL DDL is not transactional; check restoration before applying updates.
- **Administration settings → Feature-to-database health** includes the current dependency lists for the five workspace pages.
- `CHECK_WORKSPACE_MYSQL.bat` checks 39 dependencies of the five workspace pages, including the organization profile time zone used by Calendar and Coverage. It checks whether required columns can be selected with zero rows; it does not retrieve employee records.
- For the offline package check, run `python scripts/prepare-mysql-install.py` with no arguments. It verifies that the server, application SQL and fresh-install SQL describe the same tables and indexes.

## Verification boundary

This package was checked offline and with isolated API tests. No live MySQL schema was created or altered for this delivery. For real verification, use a disposable MySQL instance and the included `tests/workspace_mysql_schema_smoke.py` plus normal application workflow tests. Do not point synthetic fixtures at a live database.



---


<a id="guide-document-payroll-mysql-connectivity-phase29"></a>

## Source: `DOCUMENT_PAYROLL_MYSQL_CONNECTIVITY_PHASE29.md`

# Phase 29 — historical payslip disputes, authorization evidence, consent events

Base: Phase 28. Adds 10 FastAPI registrations and three HR-admin-only panels, using the existing MySQL tables and shared database adapter. No SQL migrations changed.

* Payslip archive: select a historical payslip belonging to the employee, record a dispute category, move open → under review → resolved or withdraw. No salary, payroll snapshot, or payment is changed. New payroll-workbench snapshots are not supported by this legacy payslip register.
* Employee HRIS: link a manual authorization evidence record to an employee's existing eligible authorization review. Record document category, opaque evidence reference and expiry. Verify, reject or cancel; expired evidence cannot be verified. This is a review register, not document upload, immigration eligibility determination or automatic authorization.
* HR data quality: append actual employee consent decisions (granted, declined, withdrawn), policy version and evidence reference. No editing or deletion through these endpoints. This is evidence recording, not consent collection, processing authorization, legal basis determination or access enforcement. Do not enter sensitive values or secret links.

All three use admin permission checks, parent ownership validation where applicable, duplicate prevention and transactional audit events. No live database or external services were accessed.

| Metric | Phase 28 | Phase 29 |
|---|---:|---:|
| MySQL tables | 380 | 380 |
| Static SQL references | 257 | 260 |
| Unreferenced tables | 123 | 120 |
| Foundation tables | 124 | 121 |
| Implemented extension tables | 97 | 100 |
| API registrations | 722 | 732 |
| Feature contracts | 75 | 75 |

Verification: new isolated SQLite workflow tests, Phase 28 regression, extended feature CRUD regression, mocked MySQL connection and schema status tests, frontend TypeScript syntax transpilation, source audit and coverage regeneration. Older inventory assertions updated but not all older tests executed. Full frontend build, live MySQL and browser end-to-end verification not run. Static reference counts do not certify working production features.

Deployment: back up existing database and config, extract separately, restore existing configuration and encryption keys. Run VERIFY_DOCUMENT_PAYROLL.bat on clean test copy without server/.env; TEST_DOCUMENT_PAYROLL_ISOLATED_MYSQL.bat on a Docker-enabled host for a disposable database. Run CHECK_ALL_DATABASE_CONNECTIONS.bat, CHECK_MODULE_MYSQL.bat --live, VERIFY_FRONTEND_BUILD.bat in staging, then START_DOCKER_FULL.bat. Never reset live database volumes or apply fresh-install SQL to populated databases.



---


<a id="guide-employee-directory-code-edit-guide"></a>

## Source: `EMPLOYEE_DIRECTORY_CODE_EDIT_GUIDE.md`

# SASS HRM — Employee Directory: edit staff codes and official employment details

**Release:** 23 November 2026 | **Company:** SASS INNOVATIONS ENTERPRISE

## Where to edit

Sign in as an **HR administrator**, then open **People Management → Employee HRIS → All employees → Edit** next to the correct employee. The dialog includes the existing employee code and lets you change it to a new unique code, for example `SASS0047`. **Do not use `SASS0047` for a different employee if that code is already assigned.** This release does not automatically set any employee's code and contains no production employee database.

In the Employee HRIS Edit window, administrators can edit:

- Employee code (3–50 letters, digits, periods, underscores or hyphens; must be unique case-insensitively)
- Official name, sign-in email and work email
- Designation, department and office/location
- Work mode (Remote, Hybrid, On-site)
- Joining date and reporting manager, including removing a manager
- Change reason (at least six characters when changing employee code or joining date)

**Save changes** persists the edited fields to the existing `employees` row in a single transaction. The table refreshes to show the new code. The directory's name cell displays the code. Other HRM modules join to the employee's unchanged numeric database ID and continue pointing to the same person. The edit is logged to `audit_events` including the old and new staff codes and the administrator's reason.

An administrator can also edit **Employee code**, **Joining date**, and **Change reason** through **People Management → Account administration → Edit details**. That panel uses the pre-existing, validated account-profile endpoint; the administrative account listing was updated to include joining dates.

## Security and guardrails

- Only an authenticated HR administrator may edit these official details. Managers and employees receive HTTP 403.
- The form/API cannot change an employee's numeric database ID, role, access tier, credentials or password. Account roles and password actions are separate in **Account administration**.
- Invalid code/date/email, conflicting code/email, self-reporting manager or reporting-line cycle is rejected. Database uniqueness constraints also protect against conflicting concurrent edits.
- Changes to sign-in or work email invalidate the edited employee's existing JWT sessions. If you change your own email, sign in again.
- Changing employee code does **not** delete the old employee, clear payroll or attendance records, create an account, or overwrite related database records. Historic exports/snapshots may preserve previously displayed codes.
- Biometric scanners, payroll providers or other **external systems that submit an employee code** may require their staff-code mappings to be updated after the change. Internal HRM records use numeric employee IDs.

## Existing database and deployment

**No new MySQL tables or schema migration are required.** This ZIP is source code; it does not contain or change the records in your live `hrms.sassinnovations.com` database. Before production deployment, back up your MySQL database and publish updated backend and frontend files. Rebuild/deploy the React app, then refresh the page. **Do not recreate the database, run fresh-install schema scripts against an existing database, or reset MySQL volumes.**

The deployment cannot be performed just by downloading this ZIP. An administrator must deploy the updated source to the hosting environment.

## Verification

Run `VERIFY_EMPLOYEE_DIRECTORY_CODE_EDIT.bat` on Windows, or from the project root:

```bash
python server/employee_directory_code_edit_test.py
python server/official_work_details_edit_test.py
python server/route_audit_test.py
```

Tests use temporary **SQLite test-only** databases. These verify roles, code `SASS0047`, uniqueness, joining-date reason, audit history, linked attendance ID, reporting manager edits and session revocation. They do not certify live MySQL connectivity or end-to-end browser behavior. The TypeScript source was syntax checked; full frontend build was not verifiable in the build environment because the required npm packages could not be installed.



---


<a id="guide-employee-documents-edit-delete"></a>

## Source: `EMPLOYEE_DOCUMENTS_EDIT_DELETE.md`

# SASS HRM Enterprise: Employee documents edit and delete

Open **Employee Services → Employee documents → Document register**. In the **Actions** column, HR administrators can:

- **Edit:** Change the document title or type. If a value changes, the document returns to Pending for a new HR review. Earlier reviews remain in its recorded activity. The employee and original registration date cannot be changed here.
- **Delete:** Confirm removal of the named entry from the active register. It disappears for both HR and the employee, and no longer appears in the review queue. The original metadata and review events remain in the database for audit and retention. This is not a permanent purge. Audit history records the administrator and action without copying the document title or internal review notes.

Employees and managers can still read their own active entries. No one can edit, review or retrieve review details through the register for a deleted entry. This module only tracks metadata; edits and deletions do not change files in the separate Secure Document Vault.

## Upgrade and verification

This full source ZIP includes the preceding SASS HRM consolidation updates. Keep your existing configuration and MySQL volume. On startup, the backend adds the nullable `documents.deleted_at` column if an existing database does not already have it. Fresh installations include it in the normal schema. Existing records and review events are preserved. Back up MySQL and stage the upgrade first. Avoid returning to an older app build after deleting any entries: the legacy release cannot hide the newly deleted records.

The isolated regression suite exercises older-schema migration, admin-only changes, rejected unauthorized and invalid requests, review status and history, the review queue, and confirmation. Start with `CHECK_FULL_SYSTEM_AUDIT.bat` or `python scripts/test-consolidation.py`. A browser smoke script at `tests/employee_documents_browser_smoke.cjs` is provided for a disposable local stack. It requires Playwright, Chromium, an empty test database with the synthetic HR administrator and employee accounts described in the script, and the specified disposable password. Never run the smoke test on employee data.



---


<a id="guide-employee-documents-layout-update"></a>

## Source: `EMPLOYEE_DOCUMENTS_LAYOUT_UPDATE.md`

# Employee documents layout update

Open **Employee Services → Employee documents**. The register now groups the
search, filters and collapsible **Employee documents view settings** in one
padded toolbar. The toolbar fits one row on wide screens, uses two columns
on medium screens, and stacks on phones. The page header groups Register
document (for HR administrators) and Open Secure Document Vault.

Empty registers now show a compact message instead of empty table headers.
Loading, failure, no records, and no matching records are distinct. Verification
and expiry controls appear when document metadata exists. The stray raw zero
was also fixed in the shared table component.

This is a frontend adjustment. The register, review history, effective
permissions, data, and vault are unchanged. There is no new database migration
over the All Module Settings release. Rebuild the frontend normally after
updating; keep any existing configuration and database.

Validation: the production frontend build, rendered markup and responsive
stylesheet checks, route checks, and isolated Employee Services API tests
passed. The layout was not tested on the user's Windows installation.



---


<a id="guide-employee-document-attachments"></a>

## Source: `EMPLOYEE_DOCUMENT_ATTACHMENTS.md`

# Employee document attachments

Go to **Employee Services → Employee documents → Register document** as an HR administrator. Choose the employee, enter the title and type, and select a **Document file**. A file is optional. Select **Register document** to save. If an upload is rejected, the form keeps your entries and reports the reason; nothing is registered until the request succeeds.

- Attach one file up to 5 MiB. Supported: PDF, Word (.docx), Excel (.xlsx), PowerPoint (.pptx), OpenDocument (.odt, .ods, .odp), UTF-8 TXT and CSV, PNG and JPEG. Convert legacy binary Office formats to their modern equivalents or PDF. Executables, generic archives and protected or macro-enabled Office files are not supported.
- The **Attachment** column shows the filename and a **Download** button only for entries with an attachment. The employee and HR administrators can download it; reporting managers do not gain access to their reports' files. Downloads are served as attachments, not previews.
- Editing title or type keeps the file and follows the existing review reset rules. Confirmed deletion removes the attached file from the active database and the entry from the active register, while preserving audit and review history. Backups made before deletion can still contain the encrypted attachment. Files stored separately in the Secure Document Vault are not affected.
- Uploads use the existing vault settings: configure a dedicated `VAULT_FERNET_KEY` and reachable ClamAV (`VAULT_AV_HOST`, `VAULT_AV_PORT`) in the server environment. No file is stored if scanning fails or the key is not valid. Existing downloads require the original encryption key, not a running scanner. Preserve and back up the key separately from database backups. Never regenerate it on an existing installation without a managed migration. **Upload settings & readiness** shows configuration status for the register.

## Update an existing install

Back up MySQL first and test the upgrade on a separate copy. The full updated schema includes `database/31_DOCUMENT_ATTACHMENTS_ADD_ONLY.sql`, which creates one table without rewriting existing documents or vault files. Use the [guarded upgrade procedure](RELEASE_HISTORY.md#guide-database-provisioning-controls) or have the database administrator apply the add-only SQL to the existing schema, then update both the backend and frontend. Do not apply fresh-install SQL to a live database or reset the MySQL volume. Hosted request limits may be lower than the app's limit.

## Verification included

`server/document_attachments_test.py` exercises the real registration and download endpoints with isolated data and a simulated scanner, including unauthorized access, scanner/key failures, invalid files and encrypted persistence. `tests/document_attachment_ui.mjs` checks the rendered picker and frontend validation. Live MySQL, actual ClamAV and deployed browser behavior still need verification on the target installation.



---


<a id="guide-employee-hris-code-order"></a>

## Source: `EMPLOYEE_HRIS_CODE_ORDER.md`

# Employee HRIS: employee-code order

**Employee HRIS → All employees** now shows **Employee code** as the first column and starts in ascending employee-code order. Codes use natural numeric order (for example, `SASS2` before `SASS10`). Click **Employee code** to reverse the order, or select another column. Sorting applies to the complete filtered list before pagination. Employee data and editing permissions are unchanged.

The HRIS **Account access** table also labels permanently deleted sign-ins and no longer offers invite or reactivation actions for them. The employee record still appears in **All employees**.

This is a frontend-only update on top of the Account Provisioning release. It adds no further database changes. To rerun the focused rendering test after installing the web dependencies, use `node tests/employee_hris_code_order.mjs`.



---


<a id="guide-employee-services-view-settings"></a>

## Source: `EMPLOYEE_SERVICES_VIEW_SETTINGS.md`

# Employee Services settings

Open a module and expand its **view settings** panel. Save your defaults, discard unsaved changes, or restore the original behavior. Regular list filters are temporary and do not overwrite your saved defaults. Settings belong to the signed-in account; they do not change anyone's permissions, HR records, review decisions, or company policy.

| Module | What you can save |
| --- | --- |
| Asset management | Starting custody status filter and list order (original, asset name, or warranty ending first). The existing 30-day warranty count uses the organization's configured calendar day. |
| Products | Starting status filter and list order by recency, name, or product code. **Product settings** remains the HR-only place to manage organization-wide categories and initial status for new products. |
| Projects | Starting status filter and list order by recency, name, or project code. **Project settings** remains the HR-only place to manage organization-wide categories and initial status for new projects. |
| Employee documents | Starting review status, document type, and list order. These settings are for the metadata register; they do not affect vault files. |
| Secure document vault | Starting stored-file category, file list order, and category for new uploads. **Recheck vault security** verifies the existing encryption and scanner configuration. Display settings cannot turn off either safeguard. |
| Approval inbox | Starting request type and date order for the existing pending queue (up to 40 records per request type). Available types follow your approval role. |

**Database:** This release adds one private settings table, `employee_service_view_settings`, to the existing MySQL database. The full schema now declares 289 tables and 2,327 columns. Existing organization-wide Product and Project settings remain where they were. Updating them through the new frontend checks for changes made after you opened the editor; it does not rewrite existing catalog entries.

**Existing installation:** Verify a backup and test the upgrade on a separate copy first. The add-only migration is `database/30_SERVICE_VIEW_SETTINGS_ADD_ONLY.sql`; see [Database provisioning controls](RELEASE_HISTORY.md#guide-database-provisioning-controls) for the guarded installer and readiness checks. Do not apply fresh-install SQL to the current database or reset a Docker volume. Deploy the updated frontend and backend together.

**Verification scope:** The TypeScript/Vite build, frontend source/render checks, isolated API tests, and offline MySQL schema checks are included. They do not verify the public site, a running MySQL deployment, scanner availability, or actual employee records.



---


<a id="guide-enterprise-mysql-330-upgrade"></a>

## Source: `ENTERPRISE_MYSQL_330_UPGRADE.md`

# SASS HRM Enterprise | 330-table MySQL expansion

This release expands the previous 290-table project by 40 new feature-specific schema foundations. All previous table definitions are preserved. Total: 330 tables, 2,613 columns, 409 named indexes and 573 foreign-key column relationships as counted by the bundled schema audit. The canonical 75-screen feature registry is unchanged.

## Installation

**Existing installation:** Back up and verify the backup with `BACKUP_MYSQL.bat` before installation. Run `INSTALL_FULL_MYSQL_SCHEMA.bat`, which uses the existing installer/verification flow. Do not delete or reset a MySQL volume. The new migration is `database/32_ENTERPRISE_FEATURE_DATA_ADD_ONLY.sql`; for a DBA using the MySQL client, select the existing application schema explicitly and execute that file without `--force`. It contains only `CREATE TABLE IF NOT EXISTS` statements. MySQL DDL auto-commits; a failed upgrade can leave some new tables installed. Review errors and rerun after repair; no rollback of the full batch is implied. Existing tables must already have their expected column types and keys.

**New installation:** `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` creates a new `sass_hrm` database and deliberately fails if that name already exists. For a different new database name, use `python scripts/prepare-mysql-install.py --database sass_hrm_new --output fresh.sql`. Configure the app to use that database. Do not create separate databases for every module: the app uses a single configured schema with shared relational keys.

**Verification:** `CHECK_MODULE_MYSQL.bat --live` checks the configured database; the existing HR-admin database status and coverage endpoints include the expanded inventory. `python server/enterprise_feature_data_test.py` runs the offline regression tests. `python tests/workspace_mysql_schema_smoke.py` requires a local MySQL 8.4 executable and uses an isolated temporary database; it was prepared but not executed in this environment.

## Coverage and limits

- `database/ENTERPRISE_FEATURE_DATA_MAP.json` lists all 40 new tables with feature keys and FK parents.
- `database/ALL_MYSQL_TABLES.csv` and `database/MODULE_MYSQL_PLAN.csv` / `.json` are refreshed.
- The existing application startup schema installer uses the expanded canonical DDL. The new schema foundations are included in HR-admin schema audits and module reports.
- No operational CRUD endpoints, UI screens, document object storage, MFA security mechanisms, tax calculators, biometric workflows, AI execution, or grant enforcement were added for these 40 new tables. Do not populate or use them until purpose-specific authorization, validation, retention and workflow logic are implemented. Foreign keys default to restricting deletion when child rows exist; future deletion flows must handle those dependencies. Product/project catalog subtype validation and noncyclic dependency validation require service logic.
- Offline checks passed: schema parity, inventory, FK parent types, module mapping, read-only metadata mock tests, named database installer, and historical additive migration checks. No live MySQL 8.4 instance, browser build or production API was available to verify. Existing production data was not accessed or altered.



---


<a id="guide-enterprise-mysql-380-upgrade"></a>

## Source: `ENTERPRISE_MYSQL_380_UPGRADE.md`

# SASS HRM Enterprise — 380-table MySQL expansion

Migration 33 adds 50 purpose-specific workflow storage foundations to the existing 330-table schema. All 330 prior table definitions are byte-for-byte preserved. The canonical schema, manual installer, fresh installer, feature mapping and HR administrator database diagnostics now cover 380 tables, 2,968 columns, 492 named indexes and 650 foreign-key column relationships. The 75-screen registry remains unchanged.

## Installation

1. Back up the configured database with `BACKUP_MYSQL.bat` and verify the backup independently.
2. Run `INSTALL_FULL_MYSQL_SCHEMA.bat` and enter the exact existing database name at the confirmation prompt. Do not reset or remove MySQL volumes. The installer creates missing tables and may apply reviewed earlier additive repairs. For a database already at the 330-table release, a DBA may instead explicitly select the application database and execute `database/33_ENTERPRISE_WORKFLOW_DATA_ADD_ONLY.sql` without `--force`. The migration contains only `CREATE TABLE IF NOT EXISTS` statements. DDL auto-commits, so a failure can leave a partial installation; inspect and retry after correcting the problem.
3. Run `CHECK_MODULE_MYSQL.bat --live` and `CHECK_FULL_MYSQL_SCHEMA.bat` against the configured database.
4. Start the application using `START_DOCKER_FULL.bat` if needed.

For a new database, `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` creates a new `sass_hrm` database and refuses an occupied name. For a different new name use `python scripts/prepare-mysql-install.py --database sass_hrm_new --output fresh.sql`. The application continues to use one configured MySQL database.

## Data model and limitations

`database/ENTERPRISE_WORKFLOW_DATA_MAP.json` contains the 50 new tables and feature/parent mapping. The full table inventory, module plans and static SQL-reference coverage report have been regenerated. New parent links are nullable with `ON DELETE SET NULL` to avoid introducing new restrictive parent deletion constraints; this does not change existing foreign keys. Application-level cleanup, privacy and retention policies are required for detached records. Composite uniqueness applies to non-null linked keys; ownership and active-link requirements must be enforced by future workflows. The new tables contain no seeded rows, credential material or raw biometric templates. File metadata does not implement file upload, scanning or storage; audit and confirmation records do not implement authentication or authorization. Scheduling, payroll rules, reporting, AI and other operations require their own service logic and tests before use. Do not populate the new foundations in production until those workflows are implemented.

## Verification

Offline checks passed for schema/install parity, original 330-table preservation, dependency order, parent-column types, new add-only migration, full inventory, module mapping, named fresh database installer, simulated read-only MySQL metadata checks and historical additive migrations. Run `python server/enterprise_workflow_data_test.py` and `python server/enterprise_feature_data_test.py` for the new and previous expansion tests. No live MySQL, API, browser, or Windows Docker execution was performed. Existing production records were not accessed or modified.

Known inherited issue: `scripts/verify-saritha-merge.py` fails its historical 105-table baseline hash assertion at `documents` in both the 330-table input and the 380-table output. Direct comparison also identifies pre-existing hash differences for `employees` and `leave_entitlements`. The historical hash file is not rewritten to hide this mismatch; the old document definition is unchanged by migration 33. The earlier total-table coverage assertion was refreshed, but the historical hash mismatches remain unresolved. Review historical merge evidence separately before relying on that audit.



---


<a id="guide-enterprise-white-release-notes"></a>

## Source: `ENTERPRISE_WHITE_RELEASE_NOTES.md`

# SASS HRM | Enterprise White

The white dashboard design now extends across the full application. Existing page layouts and modules are retained, with a shared white workspace, indigo actions, darker text, a consistent header treatment, and subtle borders and shadows. Colored status badges, warning messages, and chart marks remain meaningful. Sign-in, account request, password recovery, dialogs, loading and error pages, and the floating AI assistant use the same light surfaces.

## Update an existing installation

If you already use the Glassy White dashboard release, back up your project and copy these three files into it, then rebuild and restart the frontend using your existing startup procedure:

- `web/index.html`
- `web/src/main.tsx`
- `web/src/enterprise-white.css`

If you use an older release, use the full package as a base. Preserve your existing environment configuration. Do not rerun setup, reset, or seed scripts just to install this design. No backend changes or MySQL migrations are included in this update.

## Verification

The production frontend build and route smoke tests use a disposable SQLite database. See `tests/enterprise_white_browser_smoke.cjs` for the route and surface checks and `GLASSY_DASHBOARD_RELEASE_NOTES.md` for the dashboard workflow details. The live database is not contacted.

## Porcelain Botanical edition

Subtle white flower and leaf artwork appears in the white workspace and around the sign-in form. Desktop sign-in keeps the original indigo gradient on the branding panel and the original indigo sign-in action. The decorative artwork is bundled locally. Mobile sign-in stays on a white background with the white-on-white floral detail.

To add this edition to the previous Enterprise White release, copy `web/src/main.tsx`, `web/src/botanical-white.css`, and `web/src/art/porcelain-botanical.svg`, then rebuild the frontend. No backend files or database settings changed.

## Sign-in Blue edition

The primary buttons and selected tabs use the same blue as sign-in across the workspace. The white leaf-and-flower backgrounds and sign-in gradient remain. Status and alert colors are unchanged.

If you already use the Porcelain Botanical edition, copy `web/src/main.tsx` and `web/src/sign-in-blue.css`, then rebuild the frontend. No backend or database changes are needed.



---


<a id="guide-excel-module-data-center-release-guide"></a>

## Source: `EXCEL_MODULE_DATA_CENTER_RELEASE_GUIDE.md`

# SASS HRM Enterprise — Excel & Module Data Center
**Release:** 2026-11-24 · Source integration, not deployed

## Summary of completed work

Added the administrator-only **Excel & module data center** to the existing SASS HRM project. Find it under **People Management → Excel & module data center**, or **Administration settings center → Excel & module data center**. The existing 73 feature pages, API handlers, right-side AI bot, HR profile approval workflow, and 270-table MySQL schema are preserved. The central Excel screen is an additional administrator tool; it does not replace existing module editors or authorization.

- **26 reviewed Excel export datasets**, each backed by an explicit column allowlist and an existing database table. Data is read using the application's existing database connection, capped at 5,000 rows per single-dataset endpoint (2,000 per sheet for the consolidated workbook). All exports are HR Administrator-only and audit-logged.
- **Download database workbook (.xlsx):** a consolidated, multi-sheet workbook with 26 curated table views plus an information/limitations sheet. It is **not** a full MySQL backup. Secrets, passwords, private document contents, raw disciplinary notes, employee leave reasons, and exit reasons are omitted. Only rows actually available in the connected database are downloaded; no production rows are shipped in the ZIP.
- **Three validated create-only bulk imports:** Organization Office Locations, HR Task Templates, Request Desk Service Categories. Blank .xlsx templates, CSV/.xlsx upload, preview, duplicate checks, explicit confirmation, signed ten-minute preview, transactional insertion, and audit history. Limits: 500 source rows and 2 MB per upload. Existing records are never overwritten by spreadsheet import.
- **Manual Add/Edit/Archive/Restore/Delete where already supported** for these master catalogs, using their existing API handlers and linked-record checks. Deletion requires a written reason, and assigned or referenced records remain protected.
- **Feature directory for the existing 73 screens:** search by module or workstream, open the actual feature editor, navigate to its settings, and download the corresponding reviewed Excel dataset when available. No false claim that every page has bulk import, export, or unrestricted CRUD.
- **Existing specialized imports reused**: Employee HRIS from HR Data Quality / Company Setup; candidate library from Candidate Search; Job Description ATS from Recruitment. Their own validation/confirmation remains authoritative.

## Datasets

| Dataset | MySQL table | Feature | Excel import? |
|---|---|---|---|
| employee_directory | employees | Employee HRIS | Existing HRIS-approved import workflow |
| departments | departments | Organization | Owning feature only |
| office_locations | organization_offices | Organization settings | **New previewed create-only** |
| service_categories | service_categories | Request Desk | **New previewed create-only** |
| hr_task_templates | hr_task_templates | HR task templates | **New previewed create-only** |
| recruitment_jobs | jobs | Recruitment | Owning feature only |
| candidates | candidates | Recruitment | Existing Candidate Search importer |
| shift_templates | shifts | Shifts | Owning feature only |
| holidays | holidays | Organization | Owning feature only |
| training_courses | courses | Learning & training | Owning feature only |
| policy_register | policies | Policies | Owning feature only |
| leave_register | leave_requests | Leave | Owning approval workflow |
| attendance_register | attendance | Attendance | Owning correction workflow |
| asset_register | assets | Assets | Owning custody workflow |
| expense_register | expenses | Expenses | Owning claim workflow |
| hr_tasks | hr_tasks | HR tasks | Owning assignment workflow |
| shift_roster | shift_assignments | Shifts | Owning roster workflow |
| onboarding_items | onboarding | Onboarding | Owning checklist workflow |
| goal_progress | goals | Performance | Owning performance workflow |
| course_enrollments | enrollments | Learning | Owning course workflow |
| interview_schedule | interviews | Interviews | Owning interview workflow |
| time_entries | timesheet_entries | Timesheets | Owning time-entry workflow |
| benefits_catalog | benefit_plans | Benefits | Owning benefit workflow |
| benefits_enrollments | benefit_enrollments | Benefits | Owning enrollment workflow |
| policy_acknowledgements | policy_acknowledgements | Compliance | Read-only export; no bulk edit |
| offboarding_status | offboarding | Offboarding | Owning clearance workflow |

## Excel templates in ZIP

- `docs/SASS_HRM_OFFICES_IMPORT_TEMPLATE_2026-11-24.xlsx` — office import headers, IANA timezone required, e.g. `Asia/Kolkata`.
- `docs/SASS_HRM_HR_TASK_TEMPLATES_IMPORT_TEMPLATE_2026-11-24.xlsx` — template title, guidance, priority (Low/Normal/High), due offset (0–365 days).
- `docs/SASS_HRM_SERVICE_CATEGORIES_IMPORT_TEMPLATE_2026-11-24.xlsx` — service type title and description.
- `docs/SASS_HRM_EXCEL_MODULE_COVERAGE_AND_IMPORT_TEMPLATES_2026-11-24.xlsx` — coverage of all existing 73 HRM screens, export mapping and separate blank template sheets. **The combined workbook itself must not be uploaded as an import file; use each standalone template instead.**

## API additions

All are protected by `require_hr` (HR Administrator, not ordinary employee or HR Sub-Admin):

```
GET  /api/admin/excel/catalog
GET  /api/admin/excel/database.xlsx?limit=1000
GET  /api/admin/excel/export/{dataset}.xlsx?limit=1000
GET  /api/admin/excel/template/{dataset}.xlsx
POST /api/admin/excel/import/{dataset}/preview
POST /api/admin/excel/import/{dataset}/commit
```

The import POST bodies contain `filename`, `file_base64`, and at commit `preview_token` from the preview response. Upload data is never saved as a server-side file. Signed previews bind the requesting admin, exact file content and dataset, and expire after ten minutes; final commit revalidates spreadsheet and current database uniqueness.

## Source changes

- `server/module_excel_center.py` — export allowlists, OOXML response, signed bulk creation, feature catalog and audit.
- `server/module_excel_center_test.py` — isolated role, XLSX, import, audit and dependency regression tests.
- `server/main.py` — registers the new server routes.
- `web/src/ExcelDataCenter.tsx` and `web/src/excel-data-center.css` — admin UI, reviewed imports, master catalog CRUD and searchable 73-feature directory.
- `web/src/App.tsx`, `web/src/pageRoutes.ts`, `web/src/AdminSettingsCenter.tsx` — sidebar entry, route and administration entry point.

## Deployment

1. Back up the live MySQL database first using the existing authorized database backup process. The curated Excel workbook is **not** a backup.
2. Deploy the updated source with the app's usual Docker / backend / frontend build. No new schema migration is needed (existing 270 tables remain unchanged).
3. In the backend, confirm `DB_ENGINE=mysql`, credentials, and `JWT_SECRET` are configured securely, without committing `.env` secrets.
4. In `server`, run `python module_excel_center_test.py` (isolated SQLite integration test), `python feature_screen_integrations_test.py`, and your normal regression suite.
5. In `web`, run `npm ci` then `npm run build` and check in a browser at desktop/mobile widths.
6. Log in as HR Administrator, open **Excel & module data center**, download the curated database workbook and one dataset; confirm only allowlisted fields appear.
7. On a **staging MySQL database**, try all three import templates and verify the new records can be safely edited/archived/deleted in their owning modules. Verify employee and sub-admin accounts receive 403 from `/api/admin/excel/*`.
8. After user acceptance, deploy to production. The ZIP does not automatically change `hrms.sassinnovations.com` or its database.

## Verification performed in this environment

- PASS: 73 original feature links returned in the catalog; 26 allowlisted export datasets; multi-sheet XLSX file parsing and XML validity; admin-only access; formula injection protection; signed preview, record-owner binding and duplicate rejection; create-only commit; existing office/task template editor interoperability; audit events.
- PASS: existing `feature_screen_integrations_test.py`, `official_work_details_all_roles_test.py`, `consolidated_catalog_crud_test.py`, `admin_settings_v34_test.py`, `feature_consolidation_crud_test.py`, and `full_mysql_schema_test.py` (selected isolated tests).
- PASS: all frontend TypeScript/TSX files parsed with the global TypeScript parser.
- **Not verified:** full frontend build (React, Vite and Lucide packages unavailable locally), live MySQL connection, production data exports, cross-role browser E2E, or comprehensive CRUD persistence for every one of the 73 HRM pages.

**Security note:** This release intentionally does not implement spreadsheet-based destructive bulk delete, payroll edits, account privilege changes, or direct editing of approval/audit history. Such tasks must remain inside their existing guarded workflows.



---


<a id="guide-expenses-claims-release-report"></a>

## Source: `EXPENSES_CLAIMS_RELEASE_REPORT.md`

# SASS HRM Enterprise — Expenses & Claims Settings and Feature Upgrade
**Date:** 17 November 2026  
**Baseline:** Company Setup & HRIS Import updated project, 237 MySQL tables  
**New release:** 241 MySQL tables, 1,986 columns, 274 named indexes, 442 foreign-key relationships

## New functionality implemented

1. **Expenses & Claims screen:** redesigned claim register with scoped search, status filtering, status summary, CSV export, detailed claim profile, and audit/activity history.
2. **Employee submissions:** expense description, amount (INR), category, expense date, merchant/supplier, business purpose, cost-center/project reference, receipt/invoice **text reference**. Required fields and configured policies are validated on the API, including 2-decimal currency precision.
3. **Company expense policy (HR-only):** allowed categories, maximum claim amount, date submission window, receipt-reference threshold and enforcement, business-purpose requirement, employee-edit and withdrawal permissions, and employee-facing guidance. Updates are persisted and audited.
4. **Pending claim editing and withdrawal:** permitted owner or HR only, guarded by approval state and company policy, with audit entries and edit reasons.
5. **HR approval and rejection:** existing audited compensation review route retained, with mandatory review reasons; approvals are blocked if a configured required receipt reference is missing. Reviewer cannot approve own claims.
6. **Manual reimbursement status:** HR may record a scheduled, paid, or cancelled state on approved claims, with finance notes and an external reference (required for Paid). Recorded Paid records cannot be silently altered in this workflow. Employee receives a notification; no bank transfer or payroll transaction is initiated.
7. **Privacy:** employee cannot read or change another employee’s claim, activity or reimbursement; policy editing and finance recording remain HR-admin-only.
8. **Compatibility:** legacy claim rows remain visible with empty additional metadata; existing claim and review tables are unchanged.

## Four new MySQL tables

| Table | Role |
|---|---|
| `expense_policy_settings` | Saved company policy JSON and HR update metadata |
| `expense_claim_details` | Expense date, merchant, business purpose, cost center, receipt reference |
| `expense_claim_events` | Claim created/edited/withdrawn/reimbursement activity history |
| `expense_reimbursement_records` | One manual finance follow-up record per approved claim |

The migration `database/19_EXPENSES_CLAIMS_SETTINGS_ADD_ONLY.sql` contains only four rerunnable `CREATE TABLE IF NOT EXISTS` DDL statements with inline indexes and foreign keys. No destructive DML or preload data is included. SQL migration 19 must be applied to an existing 237-table database before deploying the updated backend.

**Database total:** 237 → 241 tables (+4), 1,962 → 1,986 columns (+24), 271 → 274 named indexes (+3), 436 → 442 foreign keys (+6). The previous 237 MySQL table definitions were compared against the preceding release archive and verified unchanged.

## New API endpoints

- `GET /api/expenses/policy` — authenticated settings read
- `PUT /api/expenses/policy` — HR-only settings edit
- `PUT /api/expenses/{id}/details` — edit pending claim with reason
- `POST /api/expenses/{id}/withdraw` — withdraw pending claim
- `GET /api/expenses/{id}/activity` — scoped history
- `GET /api/expenses/{id}/reimbursement` — scoped finance status
- `PUT /api/expenses/{id}/reimbursement` — HR-only manual finance status

Existing `POST /api/expenses`, `GET /api/expenses`, `PATCH /api/expenses/{id}` and `/api/compensation/expenses/{id}/review` are retained and integrated into the new policy and detail workflow.

## Verification performed

- **Passed:** New isolated expense-management API regression; prior compensation operations/settings; full schema integrity and source coverage; employee HRIS import schema and import workflow; asset management; candidate library; hiring-stage settings; biometric attendance; route audit; MySQL read-only metadata checks; earlier additive-schema audits.
- **Passed:** Syntax/transpilation parse for updated `App.tsx` and new `ExpensesClaims.tsx`.
- **Passed:** Exact parity among canonical MySQL schema, manual installer, fresh installer, migration 19 and table inventory; new FK/index verification; no preloaded candidates, employees or payroll data.
- **Not verified:** Production frontend Vite build (Node dependency installation unavailable); live MySQL migration or database access; browser-driven end-to-end tests; bank settlement and integration workflows.

## Operational scope and limitations

- **Receipt references are metadata, not file uploads.** There is a separate existing Secure Document Vault, which must be independently configured with encryption and malware scanning. References are not automatically verified or attached to claims.
- **Manual reimbursement records do not send money** and must not be represented as bank-confirmed settlement without independent confirmation.
- No automatic GST, statutory tax, expense-to-payroll posting, external ERP integration, or financial reconciliation is implemented.
- **115 schema-only HR foundations** in the broader 241-table database are not represented as completed operational modules.
- Existing live SASS HRM and its MySQL records have not been changed. Back up your database and use the add-only migration before deploying the new backend/frontend.

## Deployment checklist

1. Back up the existing MySQL database; test restore.
2. Verify the complete previous 237-table schema is installed.
3. Apply `database/19_EXPENSES_CLAIMS_SETTINGS_ADD_ONLY.sql` (not the fresh-install file).
4. Deploy/rebuild both frontend and backend, keeping the existing MySQL volume.
5. Run `CHECK_EXPENSES_CLAIMS.bat /LIVE` for read-only live schema and table-access checks.
6. Test employee claims, privacy, administrator policy changes, HR review, and manual reimbursement in a nonproduction environment.



---


<a id="guide-expenses-claims-upgrade-guide"></a>

## Source: `EXPENSES_CLAIMS_UPGRADE_GUIDE.md`

# SASS HRM Enterprise — Expenses & Claims upgrade

**Release:** 17 November 2026. **Database:** 237 → 241 MySQL tables. These changes are additive and preserve existing employees, candidates, payroll records and expense claims.

## Existing MySQL installation

1. Back up the existing production MySQL database and test restore access. Keep existing MySQL data volumes; do not reset or recreate them.
2. Verify the earlier **237 tables** (including migration 18) are already present. Apply **only** `database/19_EXPENSES_CLAIMS_SETTINGS_ADD_ONLY.sql` using a DBA-approved migration procedure. It contains only four `CREATE TABLE IF NOT EXISTS` statements. It does not seed or delete any HR records.
3. Deploy the updated backend and frontend together and restart the API. Confirm the application connects to the intended database; do not silently switch to a SQLite test database.
4. Run `CHECK_EXPENSES_CLAIMS.bat` for offline tests and `CHECK_EXPENSES_CLAIMS.bat /LIVE` for read-only live structure, foreign-key, index and table permission checks. The `/LIVE` check does **not** execute the migration.
5. Sign in as HR Administrator and visit **Compensation → Expenses & claims → Expense policy settings**. Save allowed categories, submission window, amount ceiling, receipt reference rules, edits/withdrawals, and policy guidance.
6. Sign in as a test employee and verify claim submission, status, scoped detail, edit, withdrawal, and HR review in a **nonproduction** test database first. Verify manual reimbursement recording on a separately externally confirmed payment before deploying to production.

## New functionality

- **Submission:** item description, amount, category, expense date, merchant, business purpose, cost center, and receipt/invoice reference. The server validates amount, dates, category, business purpose and configured reference requirements.
- **Settings:** persistent organization policy (HR-only) with audited updates. Defaults preserve the legacy basic-claim submission flow.
- **Review:** existing HR-only approve/reject controls, with mandatory reason; owner privacy and no self-approval.
- **Lifecycle:** owner-scoped editing and withdrawal of pending claims, with auditable event history. Rejected/approved/withdrawn claims are not silently changed.
- **Finance:** HR can manually record reimbursement as Scheduled, Paid or Cancelled for approved claims. A Paid state requires an external reference and becomes immutable in this workflow. **This is record-keeping only, not a bank transfer.**
- **Export:** downloadable visible claim register CSV, protected with spreadsheet formula escaping.
- **Existing records:** legacy expense rows remain visible even when no new detail record exists. The migration does not backfill fake receipts or finance statuses.

## Security/operational limits

- The `receipt_reference` field stores **text metadata**, not receipt files. Actual uploads require the separately configured secure document vault and its encryption/scanning environment. No file is automatically linked or verified from this reference.
- This release does not transmit bank payments, certify settlement, perform GST/tax accounting, automatically post to payroll, or integrate finance/ERP APIs.
- MySQL DDL is nontransactional: create and verify backup before applying migrations. `CREATE TABLE IF NOT EXISTS` does not repair a preexisting table with the wrong structure.
- The bundled automated tests run in isolated SQLite and schema-mock mode. They do not replace live MySQL and browser/production-build testing.
- The bundled database includes 115 additional schema-only HR foundations. Do not treat those as completed user-facing workflows.

## Files

- `server/expense_management.py` — policy, edits/withdrawals, event history, manual reimbursement API.
- `web/src/ExpensesClaims.tsx`, `web/src/expenses-claims.css` — new module screen and settings.
- `database/19_EXPENSES_CLAIMS_SETTINGS_ADD_ONLY.sql` — upgrade SQL.
- `server/mysql_schema.sql` and `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` — canonical / new empty database DDL.
- `server/expense_management_test.py` — safe isolated test suite.



---


<a id="guide-features-database-unification-report-2026-11-24"></a>

## Source: `FEATURES_DATABASE_UNIFICATION_REPORT_2026-11-24.md`

# SASS HRM Enterprise — Feature Consolidation, CRUD & Database Linkage Audit

**Date:** 24 November 2026  
**Base:** `SASS_HRM_ENTERPRISE_DATABASE_CONNECTIVITY_AUDITED_2026-11-24.zip`  
**Scope:** Source review, guarded feature-management additions, static API/schema contract validation, selected isolated SQLite tests. **No production connection or deployment was performed.**

## Executive finding

**Partial integration established. Full end-to-end operation across all feature pages is NOT certified.**

- **73** frontend feature screens continue to be registered and linked through **eight consolidated workstreams**.
- **419** distinct backend API method/path pairs are now declared (413 in the base package, 6 additive endpoints), with **zero duplicate pairs** in the parsed source.
- **266** MySQL table definitions remain (no schema changes or destructive migrations).
- **136** tables had directly detectable backend SQL references in the base source; **131** tables were inventoried as foundation / future workflow review. The counts are categories, not read/write test results, and can overlap by one table.
- **73/73** representative screen GET routes are declared in the FastAPI source and **all mapped core tables** are declared in the 266-table MySQL schema. This check validates *declared links*, not a running website or actual MySQL tables.
- When running on configured MySQL, the added admin diagnostic can perform read-only structural checks against the actual database and optionally zero-row `SELECT 1 ... LIMIT 0` table opens. It still cannot verify save/edit/delete persistence.

## Changes implemented

| Workstream | Improvement | Database behavior and protections |
|---|---|---|
| Reusable HR task templates | Added **Edit** (`PUT /api/workforce/task-templates/{id}`) and guarded **Delete** (`DELETE .../{id}`). Existing Create and Archive/Restore remain. Added corresponding UI controls. | Updates persist to `hr_task_templates` with audit events; deletion requires archived state, explicit DELETE confirmation, reason of 5+ characters and **no** `hr_task_template_assignments`. Previously generated `hr_tasks` are never silently rewritten. |
| Request Desk category settings | Added admin **Edit** (`PUT /api/request-desk/categories/{id}`), **Archive/Restore** (`PATCH .../{id}/state`) and guarded **Delete** (`DELETE .../{id}`) plus a combined service-catalog management modal. | Changes persist in `service_categories` and are audited. Only active categories appear to regular employees. A category with any `service_requests` cannot be deleted. Managers and employees cannot edit it. |
| Performance and culture settings | Added five validated advisory values inside the existing **Talent & Service Settings** editor; the Performance workstream points to that canonical settings screen. | Stored in the existing `talent_service_settings.settings_json` with last-updated metadata and audited setting keys. No new MySQL tables. These are human-review targets and do not trigger automatic performance decisions or disciplinary actions. |
| Administration Settings Center | New **Feature-to-database health** section with 73-screen searchable list, source API contract, key table names, schema inspection, optional read-only access probe, direct Open and Settings links. | Admin-only `GET /api/admin/database/screen-integrations`; checks live database using the existing raw MySQL metadata audit, never creates/changes/deletes employee data. Explicitly distinguishes source API registration, presence, access and **not tested** end-to-end workflows. |
| Docker backend packaging | Corrected Docker backend image layout to retain `server/`, `database/`, and the screen contract under `docs/`, rather than flattening `server/` and dropping files used by existing audit functions. | Ensures `database_verification.py`, `mysql_feature_schema_integrity.py` and the new screen checker can locate their bundled inventories when running in the Docker backend image. Docker build and live boot were **not** verified here. |
| Maintained previous fixes | Preserved earlier Employee HRIS employee-code editing (including user-specified `SASS0047`), office management CRUD, roster/shift safeguards and central settings navigation. | No employee codes or live records were changed in this release. |

## Consolidated navigation ≠ merging business records

The eight-workstream management directory is the **single place to locate settings and record editors**. No business records were merged across unrelated tables. Meaningful distinctions were preserved:

- Candidate Search / Recruitment ATS: distinct candidate profiles, job requirements, match history and hiring decisions, joined by existing IDs/workflow.
- Request Desk / HR Helpdesk: separate user service requests from HR-owned ticket workflows.
- Task templates / assigned tasks: templates are reusable defaults; each task and its comments retain their own history.
- Employee HRIS / Account Provisioning: HR detail edits are distinct from role, identity, session and password administration.
- Payroll workbench / Payslip archive: historical financial data is not granted a blanket delete operation.
- Employee documents / Secure vault: lifecycle metadata and protected file custody remain separate.

## Important scope limits

1. **No indiscriminate DELETE was added.** Employee, payslip, approved payroll, disciplinary, and audit history require authorization, retention, reversal, offboarding or archive workflows; do not hard-delete them as generic CRUD.
2. **No claim of 100% feature CRUD.** Many routes still expose business-specific actions rather than generic Create/Update/Delete. See `docs/FEATURE_CRUD_ENDPOINT_MATRIX.csv`; endpoint presence is not operational certification.
3. **No live MySQL check** was possible in this environment: the uploaded source contains no usable production `server/.env` or running MySQL service. Server schema files do not establish actual production table presence/grants.
4. **Full frontend build not verified.** TypeScript was syntactically parsed (42 TS/TSX files, zero parser diagnostics), but `npm ci --offline` could not install Vite due to an uncached dependency. No production browser/UI or Docker image build test was performed.
5. **The new diagnostic is read-only:** a green structural match confirms *one mapped API and the selected key tables* are present/accessibly queried. It does not check permission behavior, complete table dependencies, commits, linked-record correctness, performance, UI actions or service integrations.

## Verification run in the isolated environment

Passed: `feature_screen_integrations_test.py`, `consolidated_catalog_crud_test.py`, `workforce_planning_v36_test.py`, `culture_suite_test.py`, `admin_settings_v34_test.py`, `employee_directory_code_edit_test.py`, `feature_consolidation_crud_test.py`, `organization_settings_v26_test.py`, `candidate_library_test.py`, `mysql_connection_audit_test.py`, `mysql_feature_schema_integrity_test.py`, `mysql_schema_status_test.py`, and `route_audit_test.py` (296 role-scoped static GET calls to 148 paths). `scripts/audit_feature_links.py --check` and `server/database_feature_coverage.py --check` also passed. All tests used synthetic isolated data and/or mocked MySQL metadata.

The attempted larger sequential test sweep stalled while running the job-description test suite and was stopped; it cannot be represented as a full pass. The frontend type-check/build requires dependencies installed using the existing `web/package-lock.json`.

## Generated / maintained inventories

- `docs/FEATURE_SCREEN_DATABASE_CONTRACTS.csv` — reviewed representative GET route + core tables for **all 73** pages.
- `docs/FEATURE_UI_DATABASE_STATIC_CHECKLIST.csv` — one row per screen, with honest “not tested” marks for live MySQL and CRUD.
- `docs/FEATURE_CRUD_ENDPOINT_MATRIX.csv` — related declared API methods (not certified user workflows).
- `docs/FEATURE_API_ROUTES_INVENTORY.csv` — all **419** backend method/path definitions, modules and handler lines.
- `database/FEATURE_TABLE_COVERAGE.csv` — remains in sync with the backend static SQL table reference scanner.

## Safe deployment / live check

1. Create verified backups of MySQL and uploaded documents; stage deployment using a non-production copy. **Do not reset Docker volumes, reinstall the fresh database, or seed demo users.**
2. Run `VERIFY_UNIFIED_FEATURES.bat` (Windows) or Python commands from the guide. Tests use temporary SQLite and will not touch the live DB.
3. Install frontend dependencies with `npm ci` then `npm run build` from `web/`, using a normal permitted package registry. This build is mandatory before release.
4. Build the updated Docker backend image and confirm it contains `/app/server/mysql_schema.sql`, `/app/database/ALL_MYSQL_TABLES.csv`, and `/app/docs/FEATURE_SCREEN_DATABASE_CONTRACTS.csv`.
5. Use a configured staging MySQL database. As HR admin, open **Administration Settings Center → Feature-to-database health**, click **Check schema** then **Check table access**. Inspect and resolve schema drift or missing table privileges.
6. Perform real role-scoped staging tests for add/edit/archive/delete and refresh-and-reload persistence with linked records, especially employee identities, ATS imports and matching, attendance, expenses, payroll and document custody. Audit records must be checked.
7. Deploy only after successful frontend/Docker build and signoff. The ZIP itself does **not** update `hrms.sassinnovations.com` or the live MySQL database.



---


<a id="guide-feature-audit-and-consolidation-report"></a>

## Source: `FEATURE_AUDIT_AND_CONSOLIDATION_REPORT.md`

# SASS HRM Feature Audit & Consolidation Report

> Offline source-level audit, not live workflow or production database verification.

## Observed source inventory

- **Frontend feature URLs:** 73 unique paths.
- **API method + route declarations:** 413 in 43 backend modules.
- **MySQL CREATE TABLE declarations:** 266 in `server/mysql_schema.sql` (not live database verification).
- **Duplicate method + path definitions found:** 0.

## Consolidated feature groups

| Group | Frontend pages |
|---|---:|
| Workspace & personal tools | 13 |
| People & organization | 10 |
| Attendance & workforce scheduling | 7 |
| Compliance, security & reporting | 7 |
| Hiring & talent operations | 9 |
| Payroll, compensation & benefits | 6 |
| Performance & culture | 17 |
| Employee services & approvals | 4 |

## Updated in this release

1. **Unified organization preference editor.** The `Organization` workspace now links directly to `Organization settings`, rather than maintaining a second form for the same five preference fields. Both previously wrote `/api/admin/organization/settings`. No data was migrated or overwritten.
2. **Single module index.** The Administration settings center now groups all feature URLs into eight workstreams and links to the authoritative settings and record-management screens.
3. **Office location delete.** Added administrator-only, reason-confirmed `DELETE /api/admin/organization/offices/{office_id}`, audit history, and safe blocking when employee, department, shift, holiday or job records use the office name. Existing create/edit retained.
4. **Shift template edit/delete.** Added administrator-only `PUT` and reason-confirmed `DELETE /api/shifts/{shift_id}`. Assigned templates cannot be changed or deleted because they would change historical rosters.
5. **Scheduled shift edit/delete.** Added manager/HR-scoped `PUT` and reason-confirmed `DELETE /api/schedule/{assignment_id}`. Edits recheck active employee, shift existence, approved leave and duplicate-day assignments. Past records cannot be edited/deleted.

## Similar concepts that must not be destructively merged

| Related screens | Decision | Why |
|---|---|---|
| Organization / Organization settings / Company setup | **Unify preference editor and navigation; retain separate record types** | Departments/holidays/announcements, company profile/offices, and import workflows have different life cycles. |
| HR helpdesk / Request desk | **Link in shared talent group; retain case types** | Tickets and service requests use different tables and workflow decisions. |
| Recruitment ATS / Candidate Search / Interviews | **Unified navigation; keep specialized workflows** | Vacancies, candidate profile scoring and interview evidence are not identical records. |
| HR tasks / Task templates | **Retain templates distinct from created tasks** | Deleting a template must not delete assigned work. |
| Payroll workbench / Payslip archive | **Retain separate** | Processing and immutable historical financial records serve different purposes. |
| Employee documents / Secure document vault | **Retain separate** | Document lifecycle metadata and protected file custody have different access safeguards. |
| Review cycles / Appraisals / Check-ins / Evidence | **Group under Performance; retain source records** | Distinct review, evidence and assessment permissions. |

## Incomplete or intentionally non-CRUD workflows

- **Employee HRIS:** `GET /api/employees`, `POST /api/employees`, `PATCH /api/employees/{employee_id}`; a hard-delete employee endpoint was **not** added. Employee identifiers are referenced by payroll, audit, attendance and other history; use account suspension and documented retention/offboarding procedures rather than cascading deletion.
- **Candidate Search:** The search and scoring interface uses recruitment/candidate APIs. Candidate profile updates and stage transitions exist, but blanket bulk deletion was **not** added; candidate retention and rights need separate design and tests.
- **Payroll and approval history:** Not appropriate for universal hard-delete. Reversal and audit/retention workflows must be reviewed separately.
- **Other modules:** Presence of a frontend route or a database table does not prove its add/edit/delete/settings flows work. The inventories below are implementation indexes, not certification.

## Validation and deployment limitations

- New isolated backend integration test: `server/feature_consolidation_crud_test.py`.
- Existing organization and employee-code regression tests should also be run before deployment.
- Frontend TS/TSX was checked for parse errors; complete build requires dependency installation.
- MySQL 266 table definitions are source artifacts only. Verify against your live MySQL host with a backup and the provided database connectivity checks.
- Production deployment was **not** performed; the local release does not update live HR data.

## Full feature pages

| Feature | Module | Existing URL | Canonical settings link |
|---|---|---|---|
| Overview | Workspace & personal tools | `/workspace/overview` | `workflowsettings` |
| Action center | Workspace & personal tools | `/workspace/action-center` | `workflowsettings` |
| Global HR search | Workspace & personal tools | `/workspace/global-search` | `workflowsettings` |
| HR data quality center | People & organization | `/people/data-quality-center` | `orgsettings` |
| Workflow reminders | Attendance & workforce scheduling | `/workspace/workflow-reminders` | `compensationsettings` |
| Team leave planner | Attendance & workforce scheduling | `/workspace/team-leave-planner` | `compensationsettings` |
| My requests & shortcuts | Workspace & personal tools | `/workspace/my-requests` | `workflowsettings` |
| Notification inbox | Workspace & personal tools | `/workspace/notifications` | `workflowsettings` |
| My calendar | Workspace & personal tools | `/workspace/calendar` | `workflowsettings` |
| My profile | Workspace & personal tools | `/workspace/my-profile` | `workflowsettings` |
| Employee HRIS | People & organization | `/people/employee-hris` | `orgsettings` |
| Organization chart | People & organization | `/people/organization-chart` | `orgsettings` |
| Private contact profile | People & organization | `/people/private-contact-profile` | `orgsettings` |
| Skills & competencies | People & organization | `/people/skills-competencies` | `orgsettings` |
| Profile management | People & organization | `/people/profile-management` | `orgsettings` |
| Account provisioning | People & organization | `/people/account-administration` | `orgsettings` |
| Company setup & import | People & organization | `/people/company-setup-import` | `orgsettings` |
| Organization settings | People & organization | `/people/organization-settings` | `orgsettings` |
| Administration settings center | Workspace & personal tools | `/people/admin-settings-center` | `workflowsettings` |
| Talent & service settings | Workspace & personal tools | `/people/talent-service-settings` | `workflowsettings` |
| Workflow settings | Workspace & personal tools | `/people/workflow-settings` | `workflowsettings` |
| Organization | People & organization | `/people/organization` | `orgsettings` |
| Policies & handbook | Compliance, security & reporting | `/people/policies-handbook` | `settingscenter` |
| Policy acknowledgements | Compliance, security & reporting | `/people/policy-acknowledgements` | `settingscenter` |
| Reports & analytics | Compliance, security & reporting | `/people/reports-analytics` | `settingscenter` |
| Audit trail | Compliance, security & reporting | `/people/audit-trail` | `settingscenter` |
| HR operations center | Compliance, security & reporting | `/people/hr-operations-center` | `settingscenter` |
| Developer console | Compliance, security & reporting | `/people/developer-console` | `settingscenter` |
| Recruitment ATS | Hiring & talent operations | `/talent/recruitment-ats` | `talentsettings` |
| Candidate Search & Database | Hiring & talent operations | `/talent/candidate-search-database` | `talentsettings` |
| Interview scheduling | Hiring & talent operations | `/talent/interview-scheduling` | `talentsettings` |
| Onboarding | Hiring & talent operations | `/talent/onboarding` | `talentsettings` |
| Request Desk | Hiring & talent operations | `/talent/request-desk` | `talentsettings` |
| HR helpdesk | Hiring & talent operations | `/talent/hr-helpdesk` | `talentsettings` |
| HR tasks | Hiring & talent operations | `/talent/hr-tasks` | `talentsettings` |
| HR task templates | Hiring & talent operations | `/talent/hr-task-templates` | `talentsettings` |
| Offboarding | Hiring & talent operations | `/talent/offboarding` | `talentsettings` |
| Leave management | Attendance & workforce scheduling | `/compensation/leave-management` | `compensationsettings` |
| Time & attendance | Attendance & workforce scheduling | `/compensation/time-attendance` | `compensationsettings` |
| Attendance corrections | Attendance & workforce scheduling | `/compensation/attendance-corrections` | `compensationsettings` |
| Shifts & schedules | Attendance & workforce scheduling | `/compensation/shifts-schedules` | `compensationsettings` |
| Project timesheets | Attendance & workforce scheduling | `/compensation/project-timesheets` | `compensationsettings` |
| Payroll workbench | Payroll, compensation & benefits | `/compensation/payroll-workbench` | `compensationsettings` |
| Compensation settings | Payroll, compensation & benefits | `/compensation/organization-settings` | `compensationsettings` |
| Payslip archive | Payroll, compensation & benefits | `/compensation/payslip-archive` | `compensationsettings` |
| Tax calculator · Global | Payroll, compensation & benefits | `/compensation/tax-calculator` | `compensationsettings` |
| Benefits & programs | Payroll, compensation & benefits | `/compensation/benefits-programs` | `compensationsettings` |
| Expenses & claims | Payroll, compensation & benefits | `/compensation/expenses-claims` | `compensationsettings` |
| Performance & goals | Performance & culture | `/culture/performance-goals` | `—` |
| Performance review cycles | Performance & culture | `/culture/review-cycles` | `—` |
| Employee appraisals | Performance & culture | `/culture/employee-appraisals` | `—` |
| 1:1 check-ins | Performance & culture | `/culture/one-on-one-checkins` | `—` |
| Individual development plans | Performance & culture | `/culture/development-plans` | `—` |
| Manager feedback requests | Performance & culture | `/culture/manager-feedback` | `—` |
| Performance action tracker | Performance & culture | `/culture/performance-followups` | `—` |
| Review cycle progress | Performance & culture | `/culture/review-progress` | `—` |
| Performance evidence portfolio | Performance & culture | `/culture/performance-evidence` | `—` |
| Goal check-in journal | Performance & culture | `/culture/goal-checkin-journal` | `—` |
| Career development | Performance & culture | `/culture/career-development` | `—` |
| Learning & training | Performance & culture | `/culture/learning-training` | `—` |
| Employee pulse | Performance & culture | `/culture/employee-pulse` | `—` |
| Employee Voice | Performance & culture | `/culture/employee-voice` | `—` |
| Discipline & conduct | Performance & culture | `/culture/discipline-conduct` | `—` |
| Recognition wall | Performance & culture | `/culture/recognition-wall` | `—` |
| Work arrangement requests | Performance & culture | `/culture/work-arrangements` | `—` |
| Approval inbox | Employee services & approvals | `/services/approval-inbox` | `talentsettings` |
| Asset management | Employee services & approvals | `/services/asset-management` | `talentsettings` |
| Employee documents | Employee services & approvals | `/services/employee-documents` | `talentsettings` |
| Secure document vault | Employee services & approvals | `/services/secure-document-vault` | `talentsettings` |
| SASS AI Assistant | Workspace & personal tools | `/ai/assistant` | `workflowsettings` |
| My settings | Workspace & personal tools | `/settings/my-workspace` | `workflowsettings` |
| My account security | Workspace & personal tools | `/settings/account-security` | `workflowsettings` |
| Account sign-in review | Compliance, security & reporting | `/people/account-security-review` | `settingscenter` |

## Exports

- `docs/FEATURE_PAGES_INVENTORY.csv` — each of the feature pages, URL, domain and settings association.
- `docs/FEATURE_API_ROUTES_INVENTORY.csv` — each declared API method, path, Python file and handler.

**Interpretation:** A route inventory and successful isolated tests are useful engineering evidence but are not substitutes for complete production workflow, role and data migration testing.



---


<a id="guide-feature-consolidation-deployment-guide"></a>

## Source: `FEATURE_CONSOLIDATION_DEPLOYMENT_GUIDE.md`

# SASS HRM — Feature Consolidation & CRUD Release

**Release date:** 24 November 2026  
**Base API/frontend compatibility version:** 4.8.0 (both remain aligned).  
**Delivery:** Complete source ZIP. Not deployed to the live site. No employee, candidate, payroll or production data is included or changed.

## What's new

**Administration settings center** (`/people/admin-settings-center`): 73 existing application pages are indexed into eight collapsible business workstreams. Navigation is reorganized for discovery; no HR databases are merged automatically and previously bookmarked URLs still work.

**Organization** (`/people/organization`): the second copy of the workspace-preferences form was removed. The same button now opens the canonical **Organization settings** (`/people/organization-settings`) page. The existing preferences API and its database table are unchanged. Department, holiday and announcement Add/Edit/Delete features remain in their original screen.

**Office directory** (`/people/organization-settings`): add, edit and **delete** are available. Deleting requires administrator authentication, typing `DELETE`, a 5–500 character reason, and no linked employee, department, shift, holiday or job-record location. Auditing occurs inside the same database transaction. The existing rule also blocks renaming/deactivation if the office is in use by these modules.

**Shifts & schedules** (`/compensation/shifts-schedules`):

- Shift templates: create, edit and delete. Edits/deletion of templates already referenced in schedules are blocked to preserve the meaning of existing rosters.
- Shift assignments: create, edit and delete with manager/administrator authorization, employee scope checks, duplicate-day prevention, active-employee checks and approved-leave checks. Past assignments are read-only for this CRUD tool; use the existing attendance-correction process where appropriate.
- Destructive operations require a reason, typing `DELETE`, and emit audit events.

**Employee directory:** retains HR-only editing of employee codes such as `SASS0047`, contact information, department, manager, joining date and work mode from the preceding release. No employee hard-delete was added. Existing payroll and attendance must never be cascade-deleted merely to provide a generic Delete button.

## What the audit covers

The offline audit enumerated **73 frontend routes, 413 HTTP method/path declarations across 43 Python backend modules, and 266 unique MySQL CREATE TABLE definitions**. There were no duplicated method + path registrations. This is a source-level structural audit—not proof that 413 endpoints work against the live MySQL database.

The report `FEATURE_AUDIT_AND_CONSOLIDATION_REPORT.md` explains which similar concepts were consolidated and which must stay separate. The full inventories are in `docs/FEATURE_PAGES_INVENTORY.csv` and `docs/FEATURE_API_ROUTES_INVENTORY.csv`.

## Offline validation performed

The following tests completed successfully with isolated temporary SQLite databases:

- `server/feature_consolidation_crud_test.py`
- `server/organization_settings_v26_test.py`
- `server/organization_workspace_crud_test.py`
- `server/employee_directory_code_edit_test.py`
- `server/admin_settings_v34_test.py`
- `server/compensation_settings_v32_test.py`
- `server/organization_setup_test.py`

A parse check of 41 TypeScript/TSX source files returned zero parse errors. **A complete Vite build and browser-based integration test were not completed** because npm dependencies were unavailable offline (`npm ci --offline` failed). No MySQL or production server verification has been performed.

## Deploy carefully

1. **Back up the existing production MySQL database and deployment**, including environment variables and uploaded documents. Never replace a production database volume with fresh-install data.
2. Extract the new project ZIP. Carry forward the environment settings in your secure environment; do not put passwords or keys in source code. The supplied `.env.example` is a template, not production credentials.
3. Install Python and web dependencies in a network-enabled deployment environment. Do not deploy the patched frontend without the patched backend: the new actions call corresponding new HTTP endpoints.
4. Build web (`cd web && npm ci && npm run build`) and run the supplied backend checks (`VERIFY_FEATURE_AUDIT_AND_CRUD.bat` on Windows or the commands in that script). Confirm the API is connected to the correct existing MySQL schema before making any writes.
5. Run the existing database read-only verification tools, smoke-test at least one admin and one manager role, test duplicate protection and attempts to delete linked records, then deploy with a rollback plan.
6. Confirm employee directory code editing still works and that old deep links and HR workflows still operate.

## Functions not universally added

Not all 73 screens are simple CRUD resources. For privacy, historical auditability, retention, and referential-integrity reasons, universal hard deletion is intentionally **not** added to employee identities, payslips, approved workflows, recruitment candidate records, and other regulated/audited modules. Some modules already have settings; others need a specific policy and requirements review before operational settings can be safely added.

**No live database, production UI, or production employee records were changed by preparing this ZIP.**



---


<a id="guide-financial-exit-mysql-connectivity-phase25"></a>

## Source: `FINANCIAL_EXIT_MYSQL_CONNECTIVITY_PHASE25.md`

# Phase 25 — Financial and exit workflow review

Base: Phase 24. Five HR-only registers are implemented with real database-backed create, list and finalization operations; two additional lookup endpoints give scoped, paginated choices for published payroll runs and eligible exit requests. These are manual review workflows, not automatic payroll or leave execution.

- Payroll reconciliation: employee and published snapshot ownership; signed decimal difference, matching snapshot currency, severity, explanation, duplicate-open issue prevention, resolve/dismiss.
- Payment exceptions: published run and employee, internal incident reference, assigned administrator, resolve/dismiss. No bank transactions, payment status updates or disbursement holds.
- Deduction review: published run, deduction category, concern, resolve/dismiss. No statutory calculation or payroll modifications.
- Leave reconciliation: existing active leave category, date, original and proposed balances (0–366 days, up to two decimals), reason, approve/reject/cancel. Approval does not update entitlements, accrual ledger or leave balances.
- Exit interviews: approved/closed exit request for selected employee, schedule date, complete with feedback and follow-up flag, cancel. Future interviews cannot be completed. No account or offboarding status changes. Current employees only; deleted accounts remain excluded.

All workflows use explicit parameterized SQL, HR authorization, employee ownership checks, write locking, duplicate-open checks, immutable finalized records and audit rollback. Existing MySQL DDL is unchanged. SQLite startup definitions support isolated tests. The frontend uses the existing PersonnelReviews component with linked record selectors and paging.

## Evidence
New financial_exit_reviews_test.py passed on isolated SQLite with synthetic data; 10 related backend scripts passed after updating the stale foundation-count assertions (connection audit, schema status, SQL compatibility, extended feature records, operational lifecycle, lifecycle compliance, payroll attendance, leave management, payroll deletion, payroll documents). All 223 backend Python files parsed; 78 frontend TS/TSX files excluding declarations transpiled with zero syntax errors; all three existing frontend test scripts passed. No live MySQL or browser verification, no full production build certification, no full regression rerun. Source audit: 380 schema tables, 246 detected SQL references, 134 without references, 86 implemented extension classifications, 135 foundation classifications (overlaps with reference coverage), 681 registered API operations, 75 representative feature contracts. Static references are not proof of live connectivity.

## Deployment
Use a clean staging copy. Back up MySQL and configuration/upload storage; preserve existing volumes. No new migration if the complete existing 380-table schema is installed. VERIFY_FINANCIAL_EXIT_REVIEWS.bat runs the isolated SQLite regression. TEST_FINANCIAL_EXIT_ISOLATED_MYSQL.bat runs the new test against disposable MySQL 8.4 when Docker is available. Run VERIFY_FRONTEND_BUILD.bat after installing dependencies. Never reset production data or volumes.



---


<a id="guide-followup-mysql-connectivity-phase21"></a>

## Source: `FOLLOWUP_MYSQL_CONNECTIVITY_PHASE21.md`

# Phase 21 — HR follow-up database connectivity
Base: SASS_HRM_ENTERPRISE_MYSQL_CONNECTIVITY_PHASE_20.zip. Partial integration release; all 380 tables preserved.

## New workflows
- Employee HRIS: probation follow-up tasks linked to a review, due date, creating administrator as owner, completed/cancelled decisions. No automatic employment status change.
- Recruitment ATS: candidate-level manual assessment requests, integer percentage score and final decision; candidate-level manual reference checks with a summary. No external reference contact, job-specific selection, automated score or candidate stage change. HR must obtain any required consent separately. New records have nullable job_id unused.
- Leave management: return-to-work planning for approved leave, expected/actual dates, confirmation or cancellation. Actual return is after approved leave end and not in the future in organization time. Early returns need leave correction first. Does not change leave balances or attendance.
- All four registers are HR-only, paginated, searchable parent selectors, explicit SQL, parameter validation, parent locking, immutable finalized records, audit logging. Candidate clear and individual/import deletion block if assessment/reference history exists; file-only removal is still available. No generic schema CRUD or data deletion implemented.
- Uses existing canonical MySQL schema through main.db(); SQLite fixture DDL is for isolated tests only. All SQL migration files unchanged. No new migration if the complete canonical schema is installed.

## Evidence
Source audit: SQL references 219 -> 223; without detected references 161 -> 157; foundation classification 162 -> 158; implemented extensions 59 -> 63; API operations 598 -> 611. All 75 feature contracts retain representative registered endpoints. Static references are not live connectivity certification. Remaining table list: docs/REMAINING_CONNECTIVITY_TABLES.csv.

11 targeted backend scripts passed in isolated tests: followup_review_workflows_test, personnel_review_workflows_test, candidate_library_test, leave_management_test, leave_signin_insights_test, mysql_connection_audit_test (after updating stale counts), module_mysql_provisioning_test, mysql_sql_compat_test, mysql_schema_status_test, feature_records_test, phase9_workflow_test. New test covers duplicate concurrency, score/date limits, cross-parent access, HR permission, immutable decisions, candidate single/bulk clear protection, audit rollback and deleted employee filtering. Existing import-delete regressions passed; new linked-assessment import-delete path not separately exercised. 215 Python files parsed; 79 TS/TSX files checked (includes declaration file); three existing frontend logic tests passed. Full suite not rerun. Full frontend build blocked by missing React/Vite dependencies, disposable MySQL test blocked by Docker unavailable. Live MySQL and deployed browser behavior remain unverified.

## Deployment
Back up database and configuration. Preserve .env, server/.env, uploads and MySQL volumes. Deploy frontend and backend together; do not reset databases or remove volumes. Run VERIFY_FOLLOWUP_REVIEWS.bat in a clean extracted test copy without server/.env. With Docker and dependencies installed run TEST_FOLLOWUP_REVIEWS_ISOLATED_MYSQL.bat, then VERIFY_FRONTEND_BUILD.bat. Remaining 157 tables need individual review. Sensitive payroll, credentials and compliance workflows should not be connected with arbitrary CRUD.



---


<a id="guide-frontend-build-verification-readme"></a>

## Source: `FRONTEND_BUILD_VERIFICATION_README.md`

# SASS HRM Enterprise — Full Frontend Build Verification

## Scope

Source archive: `SASS_HRM_Enterprise_Uploaded_App_CSS_Merged_2026-11-13.zip`.

## What was tested in the isolated environment

- Parsed all 58 frontend TS/TSX/CSS source files using the globally installed TypeScript parser and PostCSS: **PASS**, zero parsing diagnostics.
- Ran `python scripts/check-page-routing.py`: **PASS**, 73 application routes, address-bar/navigation and refresh integration checks.
- Ran `python scripts/check-single-refresh.py`: **PASS**, single refresh control and module listeners.
- Attempted `npm ci --no-audit --no-fund`: **BLOCKED** before package installation. The npm debug log records `getaddrinfo EAI_AGAIN`/DNS resolution failures when fetching dependency tarballs from `registry.npmjs.org`. npm ended with `Exit handler never called`.
- `npm run build`: **NOT RUN**, because locked React, Vite, TypeScript and Lucide dependencies were not installed.
- Live authenticated application browser workflows: **NOT TESTED**; no running backend/database or application login session was available.

These checks do not establish that the frontend production build passes. They also do not establish functionality of payroll, candidate imports, uploads, or live MySQL.

## Run the full build on Windows

1. Back up your existing project before changing your deployment.
2. Extract the updated release ZIP. Open the `SASS_HRM_Enterprise` folder.
3. Double-click `VERIFY_FRONTEND_BUILD.bat`, or run it from Command Prompt.
4. Read `FRONTEND_BUILD_VERIFICATION_LOG.txt` in the same folder. The script returns failure if `npm ci` or `npm run build` fails, or Vite output is missing.
5. After the script passes, open Command Prompt in `web` and run `npm run preview -- --host 127.0.0.1`. Start the backend and MySQL separately if you need authenticated live operations.
6. In Chrome, verify login, menu navigation, sticky sidebar + scrolling, Candidate Search, Excel upload/delete, payroll adjustment/run delete, employee forms, and refresh. Observe Developer Tools Console and Network tabs for errors.

**Security and privacy:** Test delete actions with throwaway records; do not delete production payroll runs or candidate imports merely to validate buttons. Browser tests require a configured backend and appropriate authorized test account.

## How to report errors

Send the last 50 lines of `FRONTEND_BUILD_VERIFICATION_LOG.txt` if the script fails, or screenshots of the browser Console/Network errors if the build passes but a screen malfunctions. Do not share passwords, access tokens, or personal records in logs.



---


<a id="guide-frontend-layout-update"></a>

## Source: `FRONTEND_LAYOUT_UPDATE.md`

# SASS HRM Enterprise frontend layout update

This update applies the same page and section spacing in the shared frontend.
The white and blue theme, navigation, and sign-in screens are retained.

## Visible changes

- Shared section headings and bodies use aligned gutters and one consistent
  divider. Nested filter and form controls no longer start at the outer border.
- Shared tables keep wide data within their own horizontal scroll area. Empty
  tables show a compact message without empty headers or a stray zero. Populated
  tables still support sorting, pagination, and the original actions.
- Employee HRIS, Office locations, Leave requests and Leave settings use
  narrower, aligned filters, stacked at narrow screen widths. Leave balances
  no longer stretch a single year selector across the entire panel.
- Company setup cards follow their content height. Setup and upload links
  use flatter divided rows instead of a stack of individual boxes.
- Employee documents retains its grouped search, filter, and view-settings
  toolbar without a second layer of side padding.
- Header actions wrap on smaller screens and the sign-in form stays within
  its column.

There is no backend or MySQL migration for this layout update. Rebuild the
frontend using your usual launcher. Keep existing configuration and data.
The build, rendered-layout checks, and route regressions do not replace a
browser check on the Windows installation.



---


<a id="guide-frontend-mysql-browser-verification-readme"></a>

## Source: `FRONTEND_MYSQL_BROWSER_VERIFICATION_README.md`

# SASS HRM Enterprise — Independent Build and Live-Stack Verification

**Date:** 16 November 2026  
**Baseline:** `SASS_HRM_Enterprise_Payroll_Workbench_Complete_2026-11-16.zip`  
**Verdict:** Offline code and regression checks pass. **Full frontend build, actual MySQL queries in the running deployment, and logged-in browser workflows are not yet verified.**

## What was executed

- The release ZIP passed a CRC integrity check, and its 373 packaged entries were extracted safely for inspection.
- **21 of 21 existing focused regression and source-navigation checks passed** in this environment: payroll review and deletion, ESI, compensation settings, tax calculator, candidate library, hiring, biometric attendance, profile/account security, MySQL schema structure, schema migrations, 73-route navigation, refresh integration and zero candidate preload. One initially selected test name (`profile_management_test.py`) does not exist in this release; the actual profile suites (`profile_v29_test.py` and `profile_photo_v44_test.py`) were run and passed. That initial test-runner typo is excluded from the results.
- Globally installed TypeScript compiler parser checked **35 TypeScript/TSX** source files: **zero syntax errors**.
- PostCSS parsed **27 CSS** source files: **zero syntax errors**.
- A real `npm ci --no-audit --no-fund --fetch-retries=0 --fetch-timeout=10000` was attempted. It **failed during dependency download**, with `getaddrinfo EAI_AGAIN` for `registry.npmjs.org` and npm's `Exit handler never called` error. npm did not install React, Vite or other locked packages; therefore `npm run build` could **not** run. This is **not** a successful production build.
- Docker, `mysqld`, and MySQL client binaries are not available in this environment. There is no access to the user's local `127.0.0.1` stack or authorized browser session. **Real MySQL and browser checks were not performed.**

## Verification-script improvements in the accompanying ZIP

1. `scripts/verify-four-live-areas.ps1` and `scripts/verify-docker-full.ps1` now load the expected version from `web/package.json` rather than hardcoding a prior API version.
2. `scripts/check-live-mysql.ps1` correctly states that an `/api/health` response only confirms **configured engine selection**. The actual MySQL connection/schema proof is provided by the separate `scripts/verify-docker-full.ps1` invoking `server/deployment_probe.py` inside the API container.
3. The authenticated four-area checker now performs a **read-only payroll preflight** request for supported payroll months, validating the new workbench endpoint.
4. `VERIFY_BUILD_AND_LIVE_STACK.bat` runs the real frontend build checker, full Docker/MySQL schema probe, and four-area live checks in order. It stops on the first failure and **never resets MySQL volumes**.
5. `scripts/verify-browser-readonly.py` adds an **optional genuine Chromium UI smoke test**, requiring Python Playwright and an authorized test account. It signs in, navigates to five HRM screens, clicks the read-only payroll readiness button, and records JS/HTTP 5xx failures. It does not edit, delete or publish HR/payroll data and does not save login credentials.

## How to complete verification on Windows

Before running anything, **back up your MySQL database**, project environment files and deployment. Do **not** delete or reset MySQL/Docker volumes. Keep the stack running.

1. Extract the updated ZIP and open a Command Prompt in the `SASS_HRM_Enterprise` directory.
2. Run `VERIFY_BUILD_AND_LIVE_STACK.bat` (requires Node/npm, a functioning npm registry connection, Docker Desktop, and the configured running SASS HRM full stack). If it fails at the first step, share `FRONTEND_BUILD_VERIFICATION_LOG.txt` and fix the reported npm/TypeScript/Vite error before proceeding.
3. If the combined checker passes, optionally install the Chromium test dependency with `python -m pip install playwright` and `python -m playwright install chromium`.
4. Run `python scripts/verify-browser-readonly.py`. Use an authorized **test** account, not a payroll production administrator if avoidable. Credentials are prompted securely; no traces or screenshots are saved.
5. Inspect the output. Passing these targeted smoke checks does not constitute complete coverage of all 73 pages or certify payroll legislation/statutory filings.

**Scope:** The ZIP is an updated *verification package* only; it does not claim that your live HRM was modified or that MySQL data was imported. The app code and existing candidate/hiring/payroll features are unchanged. Live verification must run on a machine that can reach the real HRM stack.



---


<a id="guide-frontend-upload-merge-notes"></a>

## Source: `FRONTEND_UPLOAD_MERGE_NOTES.md`

# SASS HRM Enterprise — Uploaded Frontend Merge Report

Date: 13 November 2026

## Input files
- Uploaded `App.tsx` (134,843 bytes)
- Uploaded `style.css` (55,639 bytes)
- Starting project: `SASS_HRM_Enterprise_Scroll_Navigation_Updated_2026-11-13.zip`

## Changes included in updated project
1. **`web/src/style.css`:** Replaced with the user-uploaded CSS *byte for byte*. It retains the fixed sidebar/header and independently scrolling main pane. Compared with the previous ZIP, this CSS differs only by a blank line; the requested scrolling styles were already present.
2. **`web/src/App.tsx`:** Merged the compatible changes from the uploaded file into the newer existing App instead of overwriting it wholesale:
   - The profile photo GET request now honors the existing `API` URL configuration: `hrmFetch(`${API}/profile/me/photo`, ...)`. This achieves the uploaded file's intended base-URL behavior without importing `apiUrl`, which is not exported by this project's `apiTransport.ts`.
   - Removed redundant `window.scrollTo(0,0)` from the route-changing handler. Main pane scroll reset continues through `contentRef.current?.scrollTo(0,0)` and `useLayoutEffect` on page changes.
3. Preserved all newer functionality from the existing application (Candidate Search & Database, account/signup approvals, API version compatibility checks, payroll deletion, secure files and other modules). The uploaded `App.tsx` was an older revision and would have removed these features if substituted verbatim.

## Checks performed
- TypeScript TSX parser: PASS, zero parse diagnostics.
- Navigation route audit: PASS, 73 feature URLs.
- Frontend/back-end version and API checks: PASS.
- Project ignore/safety checks: PASS.
- Backend route audit: PASS, 256 role-scoped calls across 128 endpoints.
- Candidate library import and operations: PASS, 7,435 rows including filtering, CRUD and Excel removal.
- Payroll deletion and historical-run protections: PASS.
- Payroll ESI handling: PASS.
- Profile photo authentication/upload/removal: PASS.
- Signup approval and permissions: PASS.

## What is not verified
The complete frontend build (`npm ci` / `npm run build`), live browser rendering and server/production MySQL deployment were not performed here. They require dependencies and a running installation. The public website was **not** updated by preparing this ZIP.

## Deployment
Back up the live environment first. Extract the project ZIP. If updating an existing checkout, at minimum copy the revised `web/src/App.tsx` and `web/src/style.css`; keep the corresponding existing application and backend release at the same compatible version. In `web/`, run `npm ci` and `npm run build`. Deploy the built frontend after validating in a staging environment. Test mobile/desktop sidebar scrolling, navigation Back/Forward, profile photo display and other application workflows before production use.



---


<a id="guide-full-feature-integration-phase-10"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_10.md`

# SASS HRM Enterprise — Phase 10

Based on Phase 9. Preserved all 380 MySQL table definitions and 40 SQL files byte-for-byte. No production database or live credentials accessed. No new tables required.

## Implementation
- Recruitment: active structured opening skill requirements supplement the linked JD's explicit or inferred skills. Required skills take precedence over preferred duplicates, including case-insensitive matches. Inactive structured rows are excluded; independently specified JD skills remain. Minimum years for specific skills are displayed for human verification, not inferred from overall experience. Scores are advisory and never change hiring stages. New match runs are labeled jd-advisory-rules-v2. Saved runs reject detected changes to the JD or active opening rules between reads and calculation. This is not a guarantee against all concurrent edits or candidate changes.
- Saved match factor history: persist factor names, rounded evidence percentages, normalized weights (exact millionths totaling 1), and a generic evidence note in recruitment_match_score_components; retrieve with existing run-details API. Older runs show no factor snapshot; no invented backfill. Saved evidence JSON stays valid within its existing column length. Historical score factors are not exact unrounded scoring inputs or a full historical snapshot of the candidate/JD.
- Frontend: show active structured skill rules and skill-specific years notice, saved score factors and scoring version. Clear stale shortlist and review state when switching JDs, guard against stale history requests, disable closing while busy, and label the save action as recalculation using the displayed match threshold. Existing permissions retained. No automatic shortlist or hiring decision.
- Inventory: 75 representative feature API contracts, 76 frontend URLs, 532 unique registered API method/path combinations, 204 of 380 tables with static SQL references, 44 implemented extension tables, 177 foundations remaining. The source inventory does not establish full functional coverage. Updated prior-phase count assertions and regenerated stale line-number inventory.

## Verification
See docs/PHASE10_VERIFICATION_RESULTS.json and PHASE10_TEST_LOGS. 24 backend scripts completed successfully before the broad run timed out; six separately targeted scripts passed, including the new recruitment workflow, existing matching, database integration, schema diagnostics, and skill register. Six schema/provisioning unit tests passed. All 69 frontend TS/TSX source files passed syntax transpilation, not type checking. Static route, feature and API version checks passed. All 40 SQL files are byte-identical. Full suite not completed; prior phase results are historical. Docker unavailable, disposable MySQL run blocked; production frontend build and live browser not verified. Phase 9 recorded missing npm dependencies and historical merge-audit hash mismatches, not resolved here. 177 foundations remain. External integrations not verified.

## Upgrade safely
Back up the database using BACKUP_MYSQL.bat. Restore existing configuration using RESTORE_EXISTING_CONFIG.bat with the old project path. Run VERIFY_FULL_FEATURE_INTEGRATION.bat and TEST_PHASE10_ISOLATED_MYSQL.bat (requires Docker and server dependencies). Run INSTALL_FULL_MYSQL_SCHEMA.bat only if the existing database lacks expected tables. Start upgraded application using START_DOCKER_FULL.bat. Run CHECK_ALL_DATABASE_CONNECTIONS.bat and VERIFY_BUILD_AND_LIVE_STACK.bat. Do not reset the existing MySQL volume. Verify the actual recruitment flows on a staging deployment before production.



---


<a id="guide-full-feature-integration-phase-11"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_11.md`

# SASS HRM Enterprise — Phase 11 integration upgrade

Baseline: SASS_HRM_ENTERPRISE_UPGRADED_PHASE_10.zip. This is an incremental release, not complete production certification.

## Changes
- Project timesheets: owners can edit hours on draft entries only, within the original 60-day entry window. A reason is mandatory, hours must be 15-minute increments and the total for non-rejected records cannot exceed 16 hours/day. Creation, edits, submission and manager decisions write revision history in the same transaction. Owners, authorized direct-report managers and administrators can read the history; other employees cannot. Older records without history show an empty history, not fabricated events.
- Benefits: enrollment, re-enrollment and cancellation write change events. HR eligibility review updates the latest enrollment event's review status; the existing verification event log continues to retain each review. A cancellation is recorded as accepted by the application, not a provider or HR coverage decision. Only owners and administrators may read enrollment history; managers have no access to other employees' benefit histories. Historical enrollments without new lifecycle activity are not backfilled.
- Frontend: draft hours editing on the work log; role-scoped history panels in Timesheets and Benefits with manual and global refresh. The benefit history panel may require refresh after an HR review when the parent status does not change. Both history endpoints return at most 500 latest records. No unrestricted table editor or destructive migration.
- Database: activated timesheet_entry_revision_history and benefit_enrollment_change_events. All 40 SQL files from Phase 10 are byte-identical. Existing MySQL installation does not require a schema change if all tables are already installed.
- Transaction safeguards: SQLite uses BEGIN IMMEDIATE; MySQL uses row locking. Real MySQL concurrency and deadlock recovery are not verified. Do not deploy without staging verification.

## Source inventory
380 tables, 2,968 columns, 492 indexes, 650 foreign-key relationships; 75 representative screen GET contracts registered; 76 frontend URLs; 535 unique API method/path registrations; 206 tables with detectable backend SQL references (54.2%), 174 without; 46 active extension tables; 175 foundations still requiring implementation or review. Source references are not proof of complete CRUD or production behavior.

## Test evidence
- New phase11_workflow_test.py passed on isolated SQLite, including owner-only editing, manager history scope, 15-minute increments, daily cap, finalization, legacy records, cancellation/re-enrollment, HR review and duplicate protection.
- 13 targeted existing backend scripts passed (see docs/PHASE11_TEST_LOGS); 6 schema/provisioning unit tests passed; static frontend routing, screen and API inventory checks passed. 70 TypeScript/TSX files transpiled without syntax diagnostics. Test assertions for inventory totals were updated for the intentional addition of two active extension tables; existing workflow assertions were retained.
- Full backend regression suite not run in this release. No complete browser, live MySQL or external AI/SMTP/biometric integration test. Docker is absent. Offline npm restore failed because the Vite package is not cached. Historical merge hash mismatches inherited from Phase 10 were not repaired. No production data accessed or changed.

## Upgrade safely
1. Back up the existing database and configuration (`BACKUP_MYSQL.bat`). Retain your MySQL volume and Compose project identity.
2. Extract this source to a staging folder. Use `RESTORE_EXISTING_CONFIG.bat` as documented to restore configuration from a prior project without overwriting existing credentials; configure staging database credentials separately.
3. Run `VERIFY_FULL_FEATURE_INTEGRATION.bat` and `TEST_PHASE11_ISOLATED_MYSQL.bat` (Docker required). Install schema only if necessary after checking the live schema.
4. Build and exercise a staging instance before upgrading production. Verify browser operation and permissions, record persistence and concurrent writes; run `CHECK_ALL_DATABASE_CONNECTIONS.bat` and `VERIFY_BUILD_AND_LIVE_STACK.bat` against the intended environment. Never reset the production volume.



---


<a id="guide-full-feature-integration-phase-2"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_2.md`

# SASS HRM Enterprise — Feature / MySQL integration, phase 2

## Scope and release status

This release extends the previous feature integration ZIP. The canonical MySQL 8.4 schema is unchanged: 380 tables, 2,968 columns, 492 named indexes and 650 foreign-key relationships. No production employee, candidate, document or payroll records were modified. The release is not a complete end-to-end certification.

- 75 registered screen contracts have a representative GET endpoint. 76 frontend URL/page registrations passed static checks.
- 529 API method/path registrations; no duplicate method/path found in the static inventory.
- 172 tables have detected static SQL references (including fixture/DDL references); 208 do not. A static reference is not proof of operational persistence.
- 12 explicitly implemented extension workflows, including the four from the previous release. 209 tables remain classified as foundations requiring domain-specific workflow review. Other legacy workflows also need full operational review; these numbers do not imply that all other tables work.

## Eight additional integrations

| Page | MySQL table | Function and constraints |
| --- | --- | --- |
| Company setup & import | organization_cost_centers | HR administrator CRUD, department parent, unique cost center code, active flag. |
| Company setup & import | organization_work_locations | HR administrator CRUD, office parent, unique location code within office, validated IANA timezone. |
| Organization settings | organization_business_calendar_rules | HR administrator CRUD, office parent, ISO weekdays (1 Monday–7 Sunday), effective date, duplicate prevention. |
| Project timesheets | project_timesheet_billing_codes | HR administrator CRUD, active project parent, unique billing code, billable/active flags. |
| Learning & training | training_course_learning_units | HR administrator CRUD, course parent, numbered units, required flag, estimated duration, protection against deleting or renumbering units with recorded progress. |
| Learning & training | training_enrollment_unit_progress | Employee self-reported progress for their own enrollment, HR-admin maintenance, course and enrollment scoping, percentage validation and timestamps; required-unit completion gate in the existing enrollment status API. Historical completed enrollments are not retroactively recalculated. |
| Products | product_version_release_checklists | HR administrator CRUD subject to release state. Pending/failed checks block transitioning an existing planned version to released; released/retired checklists are immutable. An existing waived check is preserved. Direct creation of a released version retains legacy behavior, and a planned version with no checklist can still be released. |
| Projects | project_milestone_dependency_links | HR administrator CRUD, same-project predecessor, cycle prevention, linked milestone deletion protection. No automatic scheduling or lag enforcement. |

All seven new register editors use fixed allowlisted SQL table/column names, parameterized values, parent scope, input validation, audited transactions and confirmed deletions. The progress workflow is not a generic CRUD editor: it uses enrollment-scoped read/update operations and retains its row on reset. Only the HR admin role may edit the seven registers. Progress may be edited by the enrollment owner or HR admin. A course without configured required units retains the previous completion behavior. Completion records are self-reported, not proof of professional certification. Office deletion now refuses linked work locations or calendar rules.

The cost center, work location, calendar and billing-code registers are not yet automatically consumed by payroll, employee assignment, leave/attendance or invoice calculation engines. Milestone dependencies are a register, not a scheduling engine. Existing records with nullable/orphaned parent IDs are not repaired or reassigned by this release. All 380 schema definitions are unchanged.

## Verification performed in the build environment

Passed: `feature_records_test.py`, `feature_records_extended_test.py`, `training_unit_progress_test.py`, `feature_screen_integrations_test.py`, `consolidated_catalog_crud_test.py`, `organization_settings_v26_test.py`, `database_workflow_integration_test.py`, `mysql_connection_audit_test.py`, `mysql_schema_status_test.py`, `mysql_sql_compat_test.py`, `route_audit_test.py`, `full_mysql_schema_test.py`, six unit tests in `module_mysql_provisioning_test`, `enterprise_feature_data_test`, `enterprise_workflow_data_test`, static page/routing/API inventory and database inventory checks. The route audit made 362 role-scoped calls across 181 legacy GET endpoints (expected forbidden responses permitted). The new parameterized endpoints were exercised by the dedicated feature tests. New workflows were tested against isolated SQLite, not a live MySQL instance. MySQL schema probes were simulated. Modified TSX files passed TypeScript transpilation syntax checks; complete type checking/bundling/browser validation was not possible because offline npm restoration failed (`ENOTCACHED` for Vite 5.4.21). No Docker/MySQL server or PyMySQL driver was available. Historical merge audit hash mismatches inherited from the previous package remain unresolved. The full repository test suite was not run.

## Deployment and verification

1. Back up the current MySQL database using `BACKUP_MYSQL.bat`. Verify the backup. Copy existing environment configuration securely to the extracted project; preserve the existing Docker named volume and Compose project name. Do not use `down -v` or reset the volume. Use a staging clone first.
2. Install backend dependencies in a local test environment using `python -m pip install -r server/requirements.txt`. Run `VERIFY_FULL_FEATURE_INTEGRATION.bat` from the project root. These tests use isolated test databases or fake MySQL metadata; they are not live checks.
3. If tables are missing from the existing schema, run `INSTALL_FULL_MYSQL_SCHEMA.bat` after reviewing its configuration and backup. No additional DDL is necessary if the previous 380-table schema is installed.
4. Run `START_DOCKER_FULL.bat` to rebuild/start the backend and frontend with the preserved MySQL volume.
5. Run `CHECK_ALL_DATABASE_CONNECTIONS.bat`. This is a read-only table-access and schema audit, not a write test. In the HR admin interface use Administration settings center → Full MySQL integration inventory → Audit live MySQL.
6. On staging, create parent records for each new register, add/edit/reload/delete test records and check that denied users cannot view or mutate them. Test the release gate, cycle detection, training completion gate and office deletion guard. Restart the staging API and verify records persist in MySQL. Run `npm ci` and `npm run build` from `web` and exercise the corresponding pages in a browser before production rollout.

Audit files: `docs/FULL_INTEGRATION_AUDIT.json`, `docs/FULL_FEATURE_INTEGRATION_AUDIT.csv`, `docs/FULL_TABLE_INTEGRATION_AUDIT.csv`, `docs/FULL_API_HANDLER_AUDIT.csv`, `database/FEATURE_TABLE_COVERAGE.csv`, `database/MODULE_MYSQL_PLAN.json`. Regenerate source-only inventories with `python scripts/audit_feature_links.py`, `python server/database_feature_coverage.py`, and `python scripts/refresh-full-integration-audit.py`.



---


<a id="guide-full-feature-integration-phase-3"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_3.md`

# SASS HRM Enterprise — Feature / MySQL integration, phase 3

## Scope
This release builds on the Phase 2 package and leaves all 380 MySQL table definitions unchanged (2,968 columns, 492 named indexes, 650 foreign-key relationships). It adds six HR-admin record workflows and connects existing business rules. No production data or live database was accessed or modified. This is not full end-to-end certification.

| Screen | Table | Implemented behavior |
|---|---|---|
| Learning & training | `training_course_prerequisites` | Create/read/update/confirmed delete; valid course references; duplicate and graph-cycle prevention; mandatory prerequisites checked when an employee enrolls. Historical enrollments are unchanged. |
| Shifts & schedules | `shift_coverage_requirements` | Date/shift/department staffing targets; compare minimum and optional maximum with current active employee assignments for that date; under/within/over target status; protect shifts with linked targets from deletion. Uses current employee department names, not historical department assignments or attendance. Does not restrict scheduling or automatically allocate staff. |
| Onboarding | `onboarding_orientation_sessions` | Schedule and track attendance manually; UTC times; future attendance rejected; scheduled or missed sessions block task completion; attended records protected, cancelled sessions do not block completion. |
| Recruitment ATS | `recruitment_job_publication_channels` | Track external posting reference, channel and status manually; only open jobs can be marked published; publication timestamps retained; published channel identity/deletion protected. No automated external publishing or withdrawal. |
| Offboarding | `offboarding_knowledge_transfer_items` | Record responsible active recipient, topic, due date and acceptance; accepted records protected; outstanding transfers block exit closure. |
| Offboarding | `offboarding_access_revocation_tasks` | Record systems, owners, due times and manual completion or waiver; pending tasks block closure; completed and waived records protected. Does not revoke accounts or call external systems. |

All six editors use the existing allowlisted feature-record routes with parent scope, validation, HR-admin-only permissions, bound SQL values, confirmed deletion and audit events. Onboarding and offboarding completion APIs lock their parent rows before checking child records. Existing offboarding clearance add/update operations also acquire the exit lock. Course prerequisite graph edits acquire ordered course locks. These locking paths have not been stress-tested on MySQL. Completion, publishing and handover confirmations are manual HR attestations rather than independent evidence. Closing an exit still requires the existing clearance steps. No prerequisites or supplemental onboarding/exit tasks are required by default when no such records are configured. Staff cannot edit the six admin registers.

## Source and regression audit
- 75/75 canonical screen contracts have representative GET routes, 76 frontend URL registrations; 529 distinct API method/path registrations. The route count stays the same because the six workflows reuse existing parameterized endpoints.
- 178 of 380 tables have detectable static SQL references (46.8%, including some fixture/DDL references); 202 do not. 18 explicitly implemented extensions, up from 12; 203 tables remain classified as foundations, down from 209. Remaining legacy workflows also need review. These are not measures of end-to-end operational completeness.
- Passed `feature_records_phase3_test.py`: six workflows, input validation, roles, parent scope, separate-transaction read/write, confirmed deletion, prerequisite gating and cycle rejection, schedule-driven coverage comparisons, orientation and exit closure gates, manual publication timestamps, audit. Tests use SQLite; not MySQL.
- Passed selected regressions: `feature_records_test`, `feature_records_extended_test`, `training_unit_progress_test`, `talent_ops_test`, `feature_screen_integrations_test`, `consolidated_catalog_crud_test`, `mysql_connection_audit_test`, `mysql_schema_status_test`, `mysql_sql_compat_test`, `full_mysql_schema_test`, `database_workflow_integration_test`, `route_audit_test` (362 role-scoped GET calls across 181 legacy endpoints), six unit tests in `module_mysql_provisioning_test`, `enterprise_feature_data_test`, `enterprise_workflow_data_test`, static page and API inventories. Schema-probe tests use simulated metadata. Both modified TSX files passed TypeScript transpilation syntax checks; this is not full type-checking or a production build. Full repository regression suite was not run.
- Not verified: real MySQL installation and persistence; MySQL concurrent transactions; full frontend build; browser operation; other foundation workflows; historical merge-audit mismatches carried forward. No local Docker or MySQL executable was available and frontend dependencies are not installed in the build environment.

## Deployment / staging acceptance
1. Extract to a separate directory. Use the existing environment configuration and Compose project name securely; back up and validate the database (`BACKUP_MYSQL.bat`). Never delete/reset the MySQL volume or run `down -v`.
2. Install dependencies in a local test environment (`python -m pip install -r server/requirements.txt`), run `VERIFY_FULL_FEATURE_INTEGRATION.bat` for selected offline regression checks.
3. If the 380-table schema is already installed, no new DDL is required. If missing tables, review and run `INSTALL_FULL_MYSQL_SCHEMA.bat` after backup.
4. Rebuild staging with `START_DOCKER_FULL.bat`. Use `CHECK_ALL_DATABASE_CONNECTIONS.bat` and the HR administration Full MySQL integration inventory for read-only checks of schema/access. These checks do not perform test writes.
5. In a staging clone only, create test employees, department, courses, shift, onboarding task, job and offboarding request. Exercise each new editor and test denied access, duplicate/invalid data and confirmed delete. Verify mandatory course gating, coverage change on scheduling, orientation completion gate, job channel register and exit closure gates. Restart backend and check saved records. Test concurrent writes and closure attempts. Run `npm ci` and `npm run build` from `web`; exercise all relevant screens in a real browser. Do not roll out to production until these checks pass.

Updated reports: `docs/FULL_INTEGRATION_AUDIT.json`, `docs/FULL_FEATURE_INTEGRATION_AUDIT.csv`, `docs/FULL_TABLE_INTEGRATION_AUDIT.csv`, `docs/FULL_API_HANDLER_AUDIT.csv`, `database/FEATURE_TABLE_COVERAGE.csv`, `database/MODULE_MYSQL_PLAN.json`. The table audit identifies every remaining foundation and other unverified workflow; it must not be treated as a full connectivity certificate.



---


<a id="guide-full-feature-integration-phase-4"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_4.md`

# SASS HRM Enterprise — feature/MySQL integration phase 4

## Scope and changes
This release extends phase 3, preserves all 40 existing SQL files byte-for-byte, and uses the existing 380-table MySQL 8.4 schema. The new six HR-admin-only record workflows reuse the reviewed, fixed-table feature-record API; there is no arbitrary database editor. All inserts, edits and eligible deletions are parameterized, parent-scoped and audited. Parent selection, pagination, error handling and forms are added to the corresponding React pages.

| Page | Table | Implemented rules and limits |
| --- | --- | --- |
| Employee directory | `employee_position_history` | Effective-date validation, no overlapping intervals; history does not update the current official designation. |
| Skills & competencies | `skill_assessment_sessions` | Manual assessment name, optional result/date/note, score from 0–100; no automated scoring. |
| Shifts & schedules | `shift_employee_availability_windows` | UTC start/end, IANA timezone context, active employee and no overlapping windows; not an automatic scheduling restriction. |
| Onboarding | `onboarding_equipment_requests` | Assigned in-service asset required for allocation/delivery; no duplicate allocation; requested/allocated records block completion; allocated assets cannot be returned, transferred, reassigned or sent for repair through the existing lifecycle endpoint. Delivered/cancelled records retained. Manual register, not automatic asset custody transfer. |
| Leave management | `leave_request_handover_items` | Approved leave only, other active employee, due date no later than leave end, completion timestamp, completed records protected; no change to entitlement calculations or automatic reminders. |
| 1:1 check-ins | `performance_checkin_agenda_items` | Ordered agenda and planned/discussed/deferred states; duplicate order rejected, discussed items protected. HR-only, not an employee/manager agenda view. |

## Audit (source/static and isolated tests, not production certification)
- 380 tables, 2,968 columns, 492 named indexes, 650 foreign-key relationships; 40 unchanged SQL files.
- 75 representative screen API contracts, 76 registered frontend URLs, 529 unique method/path registrations, 205 tables mapped to representative feature dependencies.
- 184 tables with detectable backend SQL references; 196 without; 197 designated database foundations (distinct classification). 24 extension workflows including earlier enrollment-progress workflow. No end-to-end live workflow certification.
- Refreshed `docs/FULL_INTEGRATION_AUDIT.json`, `docs/FULL_TABLE_INTEGRATION_AUDIT.csv`, `docs/FULL_FEATURE_INTEGRATION_AUDIT.csv`, `docs/FULL_API_HANDLER_AUDIT.csv`, route inventory, feature coverage and database module mappings.

## Tests run during packaging
Passed: phase 1–4 record tests, training unit progress, consolidated catalog CRUD, feature screen integrations, simulated MySQL connection/schema-status tests, module provisioning and enterprise data unit tests, full MySQL schema comparison, MySQL SQL compatibility tests, employee services v20, leave management/policy/category tests, page routing, feature pages, API inventory checks, modified TSX transpilation. These are selected isolated tests and static checks, not every repository test or a full browser build.

Known failures/blockers: inherited historical `scripts/verify-saritha-merge.py` table hash mismatch (`documents` is first reported); unchanged SQL verified against the phase 3 archive. Docker/MySQL unavailable in packaging environment; no live database writes tested. Offline `npm ci` fails with ENOTCACHED for Vite 5.4.21; full typecheck/build and browser tests were not performed. 197 foundations remain for workflow-specific review/implementation. Do not interpret a table reference or registered route as proof that every business operation works.

## Install and verify (Windows)
1. Extract into a separate folder, retain your environment configuration. Run `BACKUP_MYSQL.bat` before deploying. Do not reset/remove the existing MySQL data volume.
2. Run `VERIFY_FULL_FEATURE_INTEGRATION.bat` with the server Python requirements installed. This uses isolated SQLite tests only.
3. If any of the existing 380 schema tables are missing, use `INSTALL_FULL_MYSQL_SCHEMA.bat`. No new schema migration is required for phase 4.
4. Optional: `TEST_PHASE4_ISOLATED_MYSQL.bat` launches a NEW MySQL 8.4 Docker container, with a random database name and credentials, an ephemeral local port, no production volume, and deletes only that disposable container/anonymous volumes on completion. Requires running Docker Desktop and Python server dependencies. This runner was not executed against MySQL during packaging; a failure is a real outstanding compatibility issue, not a pass. The API tests refuse a non-local/non-test/nonempty database. Do not point the test at production.
5. Run `START_DOCKER_FULL.bat` to rebuild/start the app. Run `CHECK_ALL_DATABASE_CONNECTIONS.bat` for read-only production schema/privilege diagnostics, then test workflows using authorized accounts and approved test records in a staging environment.
6. In `Administration settings center → Full MySQL integration inventory`, review table classifications, API registrations and live schema results; use the CSVs to prioritize remaining workflows.



---


<a id="guide-full-feature-integration-phase-5"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_5.md`

# SASS HRM Enterprise — feature/MySQL integration phase 5

This release extends phase 4 without changing the existing 380-table MySQL schema or production data. It implements six explicit HR-admin registers and one employee-owned feedback workflow. These are real API and UI integrations, not automatic downstream integrations or production certification.

| Page | Table | Behavior |
| --- | --- | --- |
| Employee directory | `employee_certifications` | Manual credential register, issuer and credential reference, issue/expiry validation, created/updated metadata, revoked records retained. No external verification or auto-expiry. |
| Employee directory | `employee_education_records` | Qualification, institution, completion year and manual HR review; reviewer/time derived server-side; reviewed records immutable. |
| Employee directory | `employee_license_renewals` | Renewal dates and evidence references, manual HR review, verified status requires evidence reference; reviewed records immutable. No external validation or reminders. |
| Recruitment ATS | `recruitment_job_skill_requirements` | Structured vacancy skill requirements, required flag, experience validation, unique skills, server-side updater, closed vacancy read-only. No change to ATS matching. |
| Performance review cycles | `performance_cycle_rating_scales` | Manual labels for existing 1–5 values, duplicate prevention, editable only in draft cycles. No change to rating calculations. |
| Employee appraisals | `performance_appraisal_rating_breakdown` | Manual supplementary HR scores; score cannot exceed maximum; combined weights cannot exceed 1; immutable after manager submission or cycle closure. Not an automatic employment score or decision. |
| HR Service Center | `service_request_satisfaction_ratings` | Only the original requester can submit one rating after Fulfilled/Declined. HR may read but not submit on behalf of other employees. Non-anonymous, immutable feedback; no cross-employee access. |

All six HR registers have scoped add/read/edit/confirmed eligible-delete operations, parameter binding, parent record checks, role checks, validation and audit events. No generic table editor is added. All seven workflows have separate-transaction SQLite API tests. UI forms are mounted on the corresponding existing pages; the service feedback form is outside the toolbar.

## Audit and tests
- 380 tables, 2,968 columns, 492 indexes, 650 foreign keys. All 40 SQL files retained unchanged.
- 75 representative feature GET contracts, 76 frontend URL registrations (including alias), 531 method/path registrations, 209 mapped tables, 191 tables with detectable backend SQL references; 189 without. 31 implemented extensions (29 record registers plus learning progress and owner satisfaction). 190 tables remain classified as foundations. These metrics do not certify any entire module end-to-end.
- Selected regression checks passed: Phase 1–5 record APIs, training unit progress, leave management, employee services v20, consolidated catalog CRUD, feature-screen integrations, read-only simulated MySQL connection/schema audits, full MySQL schema parity, SQL compatibility, module provisioning/expansion tests, feature coverage, route/page checks and TSX transpilation for changed frontend files. Expected inventory-count assertions in prior tests were updated for the new workflows.
- Full MySQL transaction/concurrency testing, full production frontend build/typechecking, end-to-end browser testing, and remaining workflows are unverified. `npm ci --offline` failed because Vite 5.4.21 is not cached. Docker and MySQL are unavailable here; disposable MySQL launcher exits 2. Historical Saritha merge audit remains an inherited hash mismatch. No live production data was read or written.

## Deployment (Windows)
Extract to a separate folder. Preserve current .env configuration and database volume. Back up with `BACKUP_MYSQL.bat`. Run `VERIFY_FULL_FEATURE_INTEGRATION.bat` (offline SQLite tests), and optionally `TEST_PHASE5_ISOLATED_MYSQL.bat` (new disposable MySQL 8.4 container; requires Docker Desktop and installed server requirements). The isolated runner refuses nonlocal/non-test/nonempty schemas. It has not been run successfully against MySQL here. If schema tables are missing, run `INSTALL_FULL_MYSQL_SCHEMA.bat` only after backup. No new schema migration is required. Rebuild/start `START_DOCKER_FULL.bat`, then `CHECK_ALL_DATABASE_CONNECTIONS.bat` for read-only structural checks. Test actual workflows using staging accounts and records. Do not reset the MySQL data volume.

See `docs/FULL_INTEGRATION_AUDIT.json` and associated CSVs for table-by-table and screen/route details. Foundations not integrated in this release are still explicitly classified as requiring workflow review; they must not be treated as fully operational.



---


<a id="guide-full-feature-integration-phase-6"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_6.md`

# SASS HRM Enterprise — Phase 6 feature and settings upgrade

Based on Phase 5 and its 2026-12-03 audit. No production server or records accessed; all changes are in the source package. The 380-table schema is unchanged, preserving all 40 SQL files.

## Implemented
- HR tasks: HR-admin dependency register, finish-to-start and start-to-start enforcement on task state changes, no cycles or self-links, no changes to dependencies of active tasks, protected predecessor state changes. Graph changes and status changes serialize using ordered row locks on MySQL; scalability and concurrency still require live testing.
- Performance & goals: HR-admin dependency register, blocking predecessors must complete before dependent goal completion; supporting links are advisory; circular links and reopening a prerequisite of a completed goal are blocked. Existing goals are not retroactively recalculated.
- HR Service Center: HR-admin pause register (UTC), valid and non-overlapping actual periods, completed pause history retained, no self-review writes, finalized requests protected. An open pause must be resumed or removed before finalization. Manual tracking, not recalculated SLA deadlines.
- Shared settings hook: failed or uncertain saves block retry until a fresh read; conflicting changes show an explicit error. This is not atomic multi-user compare-and-swap.
- Feature registers: global Refresh data support, numeric field encoding improved. No unrestricted SQL editor added.
- Deployment: RESTORE_EXISTING_CONFIG.bat copies the previous local installation's .env and server/.env, preserves existing vault/JWT credentials, checks consistency, refuses overwrite. Hosted configurations require their normal platform secret management. A new local installation uses SETUP_SASS_HRM.bat instead. The API now also rejects GENERATED_ JWT placeholders.
- Updated module plans, full source inventories and static feature API checks. Added three-workflow disposable MySQL test launcher and integrated new tests into the offline verification command.

## Verification
- 111/111 backend test scripts passed in the regression run. The final affected culture, Phase 6, MySQL schema status and connection audit checks passed again after final changes. SQLite or mocked MySQL only.
- 69 frontend TypeScript/TSX files passed transpilation syntax diagnostics; not a full typecheck or Vite build.
- 75 representative feature API routes registered, 76 registered frontend URLs, 531 unique API method/path registrations, 380 tables, 194 with static references, 186 without, 187 foundation tables, 34 implemented extension workflows. These categories differ; source references are not runtime certification.
- Stale API and database-coverage CSV checks failed in the first run, then passed after regeneration. Configuration restore unit tests passed using synthetic values. All existing SQL files unchanged.
- Blocked: Docker/MySQL absent; disposable MySQL launcher not run successfully. npm offline cache missing dependencies; production build not verified. Live browser test needs a running stack and test account. Existing historical baseline hash mismatches (documents, employees, leave_entitlements) remain unresolved; current schema parity passes. No historical baseline was altered. Real .env files are intentionally omitted. External SMTP, AI and biometric integrations remain unverified.

## Installation (local Windows stack)
1. Back up the previous installation's database using BACKUP_MYSQL.bat and secure configuration backups. Do not delete/reset any existing volume.
2. Extract this package in a separate folder. Run `RESTORE_EXISTING_CONFIG.bat "C:\path\to\old\SASS-HRM-Enterprise-main"` if upgrading an existing local deployment. Do not run new setup against the old populated database. For a genuinely new deployment use SETUP_SASS_HRM.bat.
3. Run VERIFY_FULL_FEATURE_INTEGRATION.bat; TEST_PHASE6_ISOLATED_MYSQL.bat uses a separate disposable container.
4. Run INSTALL_FULL_MYSQL_SCHEMA.bat only if schema tables are missing; then START_DOCKER_FULL.bat, CHECK_ALL_DATABASE_CONNECTIONS.bat and VERIFY_BUILD_AND_LIVE_STACK.bat on staging. Keep passwords and keys out of chat and source control.

## Remaining
187 foundation tables still require workflow implementation or review. No production readiness claim. MySQL transaction/concurrency, complete frontend build and browser interactions remain required. Prior audit results are not a claim that every setting works or that every button is connected.



---


<a id="guide-full-feature-integration-phase-7"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_7.md`

# SASS HRM Enterprise — Phase 7 upgrade

Based on Phase 6. All 40 SQL files are unchanged; no new schema migration or production data change. 380 tables, 75 feature contracts, 76 frontend URLs, 531 API method/path combinations. 197 tables have static SQL references; 183 do not. 184 foundation tables still require workflow implementation or review; 37 extension workflows are implemented.

## Changes
- Assets: HR-admin manual reservation register using asset_reservation_requests. UTC whole-second intervals, active employee checks, approved overlap prevention under parent asset lock, cancellation preserves history. Approval does not assign, transfer, or physically reserve equipment; existing asset lifecycle is separate. Maintenance status blocks approval at approval time only. No automated notifications or resource scheduling.
- Employee Voice: confidential HR-only resolution milestones using employee_voice_resolution_milestones. No self-review, completed records immutable, resolution and closure require all recorded milestones completed. Notes are not published to employees by the new register.
- Development plans: HR-admin evidence reference register using development_milestone_completion_evidence. Manual review, finalized evidence protected, completion requires at least one accepted record and no pending review if any evidence records exist. No attachment upload or external evidence verification; no automatic appraisal rating. Existing no-evidence completion remains allowed.
- Shared feature management: clear previous parent's records immediately on selection changes and disable submit until the selected records load. Other existing settings controls retained; not an atomic multi-user concurrency solution.
- Refreshed all static coverage inventories and added a dedicated isolated MySQL 8.4 launcher. No arbitrary table editor.

## Verification
112/112 backend test scripts passed after rerunning two inventory tests whose expected foundation count needed updating from 187 to 184. Original and rerun logs are included. All 69 frontend non-declaration TS/TSX files passed transpilation (not type checking or a production build). All 40 prior SQL files byte-identical. Static page, feature registry, API and database coverage checks passed. Full frontend build blocked by unavailable offline npm dependencies; live browser test blocked by missing staging/test credentials. Docker/MySQL not installed, so live MySQL test was not executed. Existing historical schema hash mismatches remain unresolved; external SMTP, AI and biometric integrations remain unverified. No live production data accessed.

## Deployment
1. Back up current installation and database; do not delete/reset MySQL volumes. Extract this archive in a separate directory.
2. Restore existing local configuration using RESTORE_EXISTING_CONFIG.bat with the previous project directory. Do not overwrite existing production secrets. New installations use SETUP_SASS_HRM.bat.
3. Run VERIFY_FULL_FEATURE_INTEGRATION.bat and TEST_PHASE7_ISOLATED_MYSQL.bat. The latter uses a separate disposable container, not the existing database.
4. Install schema only if tables are missing. Rebuild and start using START_DOCKER_FULL.bat. Verify CHECK_ALL_DATABASE_CONNECTIONS.bat and VERIFY_BUILD_AND_LIVE_STACK.bat in staging before production deployment.

## Remaining
This is a partial integration upgrade, not a guarantee that all settings, workflows or buttons work. Remaining foundation workflows, MySQL concurrency, full frontend build, live browser interactions and external providers require implementation or verification.



---


<a id="guide-full-feature-integration-phase-8"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_8.md`

# SASS HRM Enterprise — Phase 8

Baseline: Phase 7. Existing SQL definitions preserved byte-for-byte (40 SQL files). No deployment data, credentials or local test DB included.

## Changes
- Recruitment / Interviews: HR-only proposed reschedule times; UTC input and reference IANA timezone, pending/declined/expired lifecycle, immutable finalized proposals. Manual register only; does not modify appointments or send invitations.
- Expenses & Claims: HR-only itemization for another employee’s pending claim, exact decimal totals, claim currency inherited from parent, future-date rejection, approval requires sum of line items to equal claim amount if items exist. Claim amount edits cannot go below itemized sum. Existing non-itemized claims remain supported. Parent rows locked during expense changes and review. Reviewed items retained. No reimbursement is initiated.
- Benefits: HR manual eligibility criteria with effective-date range and overlapping-name interval protection; inactive-plan rules and previously structured criteria are read-only. No automatic enrollment or eligibility decisions.
- Shared FeatureRecords UI: in-flight mutation guard; refresh clears stale loaded status; buttons and form submission gated by loaded record data. Existing settings and other modules retained.
- Updated integration inventories; 380 tables, 75 representative feature API registrations, 76 registered frontend URLs, 531 API method/path registrations, 40 extension workflows, 200 tables with detected SQL references, 181 foundation tables; static references are not runtime certification.

## Verification
113/113 backend test scripts passed (one outdated record-count assertion corrected and rerun). 69/69 frontend TS/TSX syntax checks passed. All 40 previous SQL files byte-identical. Static checks and inventories refreshed. See docs/PHASE8_VERIFICATION_RESULTS.json and PHASE8_TEST_LOGS for individual results. Actual MySQL test not run (Docker unavailable); frontend dependencies cannot be restored offline; no production browser stack or test credentials. Historical schema hash mismatch inherited and not repaired. 181 foundations still require workflow review. No production database was accessed.

## Installation
Back up existing database with BACKUP_MYSQL.bat. Restore previous configuration using RESTORE_EXISTING_CONFIG.bat with the previous project directory. Run VERIFY_FULL_FEATURE_INTEGRATION.bat; TEST_PHASE8_ISOLATED_MYSQL.bat when Docker and Python requirements are installed. Install missing schema only if required, then START_DOCKER_FULL.bat, CHECK_ALL_DATABASE_CONNECTIONS.bat and VERIFY_BUILD_AND_LIVE_STACK.bat. Preserve the existing MySQL volume. Do not reset it.



---


<a id="guide-full-feature-integration-phase-9"></a>

## Source: `FULL_FEATURE_INTEGRATION_PHASE_9.md`

# SASS HRM Enterprise — Phase 9

Based on Phase 8. All 380 tables and all 40 previous SQL files preserved unchanged. No production database accessed, seeded, or deleted.

## Implementation
- HR task templates: transactional revision snapshots for create, edit, archive/restore, Excel import and existing assistant actions that call these handlers. No-op changes do not add revisions. Legacy templates capture a baseline on their next real change (not their original creation date). HR-only paginated history API and History UI. Deleted unused templates retain detached history rows; the history page is available only for existing templates. Existing assigned tasks are unchanged. No automatic restore of previous revisions.
- Employee Pulse: new single-question choice surveys store normalized question and ordered options. The original survey/answer-index representation remains authoritative for historical compatibility; older or incompatible bank data falls back to existing choices. Survey close/reopen and vote writes lock the parent. Three-participant aggregation threshold and one response per employee remain. No multi-question survey editor, automatic backfill, or individual-response disclosure.
- Shared FeatureRecords: unsuccessful writes require refresh before retrying. HR task templates add in-flight mutation protection. Existing module settings remain available; this is not an exhaustive rewrite or proof of all settings controls.
- Refreshed 75 feature contracts, 76 frontend URLs, 532 unique method/path registrations, 203 of 380 tables with static SQL references, 43 extension tables, and 178 foundations requiring review. Static references do not certify functionality.

## Verification
114/114 backend scripts passed after correcting and rerunning two stale foundation-count assertions; all original failures and rerun logs retained. 69 TypeScript source files passed syntax transpilation (not type checking or production build). 40 previous SQL files verified byte-identical. Schema consistency and static inventories passed. See docs/PHASE9_VERIFICATION_RESULTS.json and PHASE9_TEST_LOGS. Docker unavailable; isolated live MySQL test not run. npm cache lacks required dependencies; frontend build unavailable. Browser test requires a running MySQL-backed stack and test credentials. Historical merge audit still fails on inherited schema hash differences. 178 database foundations remain; full production integration is not established.

## Upgrade
Back up the live database with BACKUP_MYSQL.bat. Restore previous configuration using RESTORE_EXISTING_CONFIG.bat with the previous project directory. Run VERIFY_FULL_FEATURE_INTEGRATION.bat. Run TEST_PHASE9_ISOLATED_MYSQL.bat with Docker and Python dependencies installed to exercise a separate temporary MySQL database. Install missing schema only if needed, then START_DOCKER_FULL.bat, CHECK_ALL_DATABASE_CONNECTIONS.bat and VERIFY_BUILD_AND_LIVE_STACK.bat. Preserve existing MySQL volume; never reset it for this upgrade.



---


<a id="guide-full-feature-integration-upgrade"></a>

## Source: `FULL_FEATURE_INTEGRATION_UPGRADE.md`

> Historical phase 1 report. See FULL_FEATURE_INTEGRATION_PHASE_2.md for current release counts and limitations.

# SASS HRM Enterprise — feature-to-MySQL integration upgrade

## Scope and evidence (2 December 2026)
Base: `SASS_HRM_ENTERPRISE_MYSQL_380_TABLES.zip`. All original MySQL schema definitions and migrations are preserved. No database rows were transferred, seeded, deleted, or changed. This is a source upgrade, not a live deployment. The centralized database remains MySQL 8.4.

| Audit measure | Result |
|---|---:|
| Canonical screens | 75 |
| Client URLs including alias | 76 |
| Registered API method/path combinations | 527 |
| Schema tables | 380 |
| Tables in representative feature dependency mappings | 205 |
| Tables with detectable static SQL references | 166 |
| Tables without detectable static references | 214 |
| Tables with new explicit CRUD extension workflows | 4 |
| Tables remaining classified as workflow foundations | 217 |
| Production end-to-end workflows verified | 0 |

Static references may include schema creation, read checks or dependency guards. They are not equivalent to an operational feature. 175 tables are not explicitly mapped in the existing representative per-screen contracts; this does not mean they are missing from the database. 217 foundations still require domain workflow review, and the remaining application modules have not all been functionally certified. Existing historical merge-audit hash mismatches are not repaired by this release.

## Implemented workflows
- Products: product version register (`product_catalog_versions`); planned, released and retired states, release date validation, no backward transitions, protected released or referenced records.
- Projects: milestone register (`project_catalog_milestones`); planned, active, complete and cancelled states; completion timestamp; completed or linked records protected from deletion.
- Projects: team allocations (`project_catalog_team_allocations`); active employee validation, date range, allocation percentage and nonoverlapping intervals per employee per project. Cross-project total capacity is not enforced by this editor.
- Asset management: warranty contracts (`asset_warranty_contracts`); provider, unique contract reference, coverage date validation.

All four use parent-scoped, allowlisted SQL, admin authorization, parameter binding, transactional audit events, validation and explicit delete confirmation. SQLite isolated tests exercise the shared API implementation; live MySQL behavior is not demonstrated. Existing MySQL schema is used without adding tables. The release checklist and milestone dependency tables are read only as deletion guards; they do not have implemented CRUD here. No arbitrary SQL editor or universal writes to security, payroll, or biometric data are introduced.

## Administrator audit center
Administration settings center → Full MySQL integration inventory. **Audit source** lists every table, all 75 canonical features and registered API handlers. **Audit live MySQL** checks the configured database schema, indexes, foreign keys and zero-row SELECT access (not write privileges or persistence). No application record contents are exposed by this audit. See `docs/FULL_INTEGRATION_AUDIT.json` and the three `FULL_*_AUDIT.csv` exports for the offline snapshot. `database/FEATURE_TABLE_COVERAGE.csv` and `database/MODULE_MYSQL_PLAN.*` are refreshed.

## Tests run in this environment
- PASS: four new isolated CRUD workflows with login, role checks, cross-parent record protection, input validation, duplicates, protected deletion, persistence between HTTP requests and audit events (`server/feature_records_test.py`).
- PASS: existing catalog CRUD and representative screen authorization tests; 75 representative APIs registered.
- PASS: six offline schema/module migration unit tests; 380 tables, 2,968 columns, 492 named indexes, 650 foreign-key relationships; fresh install and migration consistency.
- PASS: simulated MySQL schema and permissions checks, including wrong database rejection. These use a mock MySQL connection, not a real server.
- PASS: frontend URL and screen mount source checks (76 URLs), no duplicate backend method/path definitions; TSX syntax/transpile check for four modified/new components.
- BLOCKED: full npm install/build. Registry dependencies could not be restored; `npm run build` failed on missing type declarations (`estree`, `prop-types`, `react`, `react-dom`). No production browser or live MySQL server was available. TypeScript syntax transpilation is not a full type check.

## Deployment and verification
1. Keep a verified backup and retain your existing `.env`, `server/.env`, JWT key, vault keys and MySQL named volume. Extract this ZIP to a separate folder; compare configuration and source changes before deploying. Do not delete the database volume or run `docker compose down -v`.
2. Install dependencies (`python -m pip install -r server/requirements.txt`; `cd web` then `npm ci` and `npm run build`). Resolve build errors before deployment.
3. Run `VERIFY_FULL_FEATURE_INTEGRATION.bat` from the project root for the selected offline suite.
4. Run the existing `BACKUP_MYSQL.bat`, then `INSTALL_FULL_MYSQL_SCHEMA.bat` if the existing database does not yet contain the full 380-table schema. There is no new DDL in this release. Run `START_DOCKER_FULL.bat` to rebuild/start the revised app using the existing volume. `CHECK_ALL_DATABASE_CONNECTIONS.bat` runs a structural live check. Use the new admin audit center to identify schema/table access gaps.
5. In a disposable MySQL staging database, create and edit a product version, project milestone, team allocation and warranty, refresh the page, sign out/in, verify persistence, then test permitted deletions and blocked deletes. Test employee/manager denial and HR admin access. Test all other business-critical screens individually (especially payroll, attendance, document/vault and AI actions) before production deployment.

## Outstanding integration
The audit does not establish that every feature is connected or works perfectly. Remaining foundation tables require module-specific API/UI logic, ownership checks, lifecycle rules, transaction handling and real MySQL integration tests. No generic CRUD is substituted for these business requirements. The full UI build, live DB connectivity and end-to-end tests remain required.



---


<a id="guide-full-release-notes"></a>

## Source: `FULL_RELEASE_NOTES.md`

# SASS HRM Enterprise White and Blue | Full checked release

This cumulative package adds [Employee Services view settings](RELEASE_HISTORY.md#guide-employee-services-view-settings) for Asset management, Products, Projects, Employee documents, Secure document vault, and Approval inbox. It retains the Workspace Workflows release, first-admin launcher, and visual fix for the **Create your account** page.

- All 290 MySQL table definitions, additive migrations, role-scoped workspace controls, Overview, Products and Projects, and the floating AI assistant remain included.
- Company Setup now hides HRIS import until it verifies MySQL and the matching API release.
- The signup form no longer has an inner outline or shadow. The outer panel, account-type cards, fields and approval requirements are unchanged.
- `CREATE_ADMIN.bat` checks the running full Docker stack and MySQL before prompting. It is only for the first administrator on an empty employee table. The password is entered privately and developer diagnostics are not granted by default.

## Update your existing installation

Back up your project and MySQL first. Extract this ZIP separately and merge its files into your configured project while keeping the existing `.env` files and database volume. **Do not rerun setup or reset MySQL.** Restart with the normal launcher for your installation. Read [Database provisioning controls](RELEASE_HISTORY.md#guide-database-provisioning-controls) before applying add-only schema changes. The new settings table is in migration 30.

Open `http://localhost:8000/api/ready` and run `CHECK_WORKSPACE_MYSQL.bat` for the read-only workspace data check. Open `http://localhost:5173` and refresh the page after rebuilding. If you already have an administrator, skip first-admin creation. If Windows still blocks the batch, leave Smart App Control enabled and follow your approved review process.

The source ZIP contains no production database, live configuration, credentials, or pre-created admin account. OpenAI chat and drafting are optional and still need a correctly configured server-side API key.

## What was checked

For this update, the production frontend build, isolated Python tests, frontend render checks, and offline MySQL schema comparisons were run. Live browser and MySQL behavior were not verified for the Employee Services settings update.



---


<a id="guide-glassy-dashboard-release-notes"></a>

## Source: `GLASSY_DASHBOARD_RELEASE_NOTES.md`

# SASS HRM | Glassy Dashboard

This is a complete project copy based on Service Center Plus. Open **Workspace → Overview** after signing in. The design uses frosted panels, violet/mint/amber/blue metric cards, charts, and reduced-motion support. Existing sidebar modules and URLs remain available.

| Dashboard section | What it does |
| --- | --- |
| Overview | Live HR metrics, announcements, holidays, recent activity, quick actions, leave and SASS AI. |
| Companies | The configured organization, department locations and directory, with links to Organization and Organization Chart. HRM remains single-organization; this is not a multi-company switcher. |
| Reports | Headcount, leave and claims trends; three- or six-month views; department comparison and CSV export. Admins and management only, using the existing reports service and its scope. |
| Support | Recent Helpdesk and Request Desk cases, all/active/completed filters and authorized summary counts. Use HR Service Center for the full queue, service requests, replies, assignment and status changes. |
| Products | HRM equipment inventory, status counts and filters, and a link to the full Asset Management register. This is not a sales catalog. |

No schema change was added. Dashboard figures use existing protected APIs. The unified Service Center endpoint accepts an optional summary flag and preserves its role scope. Existing workflows continue to own writes. The release package excludes machine-local configuration, databases, and test data.

## Apply to an existing Windows installation

Back up your existing project and database before updating. Do not run setup, reset, or reseed to install this release. To avoid resetting your environment, copy the files below into your existing **Service Center Plus** checkout, preserving your local environment files. Rebuild and restart using your established startup method. A Docker installation can use its existing `START_DOCKER_FULL.bat` workflow. Frontend development uses the existing Vite entry point.

- `web/src/App.tsx`
- `web/src/GlassyDashboard.tsx`
- `web/src/glassy-dashboard.css`
- `server/service_center.py`

If you use a version older than Service Center Plus, use the full package as the base rather than applying only these four files. Use your existing local configuration, with no database reset. Do not place credentials in a shared archive.

## Verification

The frontend production build and backend case summary scope tests use only local tooling. Browser regression coverage uses a separate test SQLite database and synthetic accounts. The user's live MySQL database is not part of that verification.

## White-background edition

Every Overview dashboard tab has the same white background, with darker text and chart marks for readability. Features, access, and database behavior are unchanged. If already on the Glassy Dashboard release, only `web/src/glassy-dashboard.css` needs replacing before rebuilding.



---


<a id="guide-governance-controls-mysql-connectivity-phase37"></a>

## Source: `GOVERNANCE_CONTROLS_MYSQL_CONNECTIVITY_PHASE37.md`

# Phase 37 — Governance evidence, independent access reviews and advisory retention

Based on Phase 36. All 40 existing SQL files remain unchanged. This release uses three existing MySQL tables and the shared transactional adapter; no reset or migration is required on a complete 380-table schema.

## Features
- Policy acknowledgements: HR-only compliance evidence register (control code, evidence type, reference and optional expiry). Independent HR approval or rejection, creator cancellation, expired-evidence approval prevention and duplicate pending record checks. Evidence identifiers only, no file upload or document contents.
- HR data quality center: HR-only data access review cases. Record purpose against one of six resource categories; a second HR admin may approve/reject, or the requester may cancel. Decisions are advisory and never grant access, modify permissions or perform data exports.
- HR data quality center: advisory retention rules with resource category, days, enable/disable, hold flag and description. One rule per resource, stale-edit detection, no change of resource identity and no removal of an existing hold via this editor. Rules do not execute deletion, enforce legal holds or determine regulatory requirements. Existing non-catalog resource records are read-only here.
- All three screens use server-side role checks, bounded pagination, validated inputs, parameterized SQL and transactional audit writes. Finalized evidence and access decisions are immutable in these workflows. Duplicate checks use transactional reads; live concurrency behavior requires MySQL verification.

## Verification
- Phase 37 isolated SQLite API regression: passed (authorization, validation, duplicate pending records, independent reviews, expiry, retention stale-edit protection, hold protection and rollback).
- Phase 36 regression, extended CRUD regression and mocked MySQL structural audit: passed. Two inventory assertions were updated from 119/102 to 122/99.
- Static database coverage and audit refresh: passed; 282/380 detected SQL references, 98 remaining without detected references, 122 implemented extensions, 99 foundation tables, 806 API registrations, 75 feature contracts. Static references are not live connectivity certification.
- Modified TSX syntax transpilation: passed. Full type checking, production build and browser tests not performed.
- MySQL and Docker are not available in this environment. Run TEST_GOVERNANCE_CONTROLS_ISOLATED_MYSQL.bat against a new disposable MySQL test database before staging. Never use populated production data for regression tests.

Back up the existing database and configuration, extract separately, restore configuration, verify schema and connectivity and test in staging before deployment. Do not reset MySQL volumes or run fresh-install SQL against populated data.



---


<a id="guide-hr-data-quality-import-upgrade-guide"></a>

## Source: `HR_DATA_QUALITY_IMPORT_UPGRADE_GUIDE.md`

# SASS HRM — HR Data Quality Center Import & Settings

## New functionality

Open **People Management → HR Data Quality Center → Employee HRIS import & settings → Open importer** as an HR administrator. The existing six quality checks, policy thresholds, follow-up reviews and CSV export remain unchanged.

The new import panel contains:

- CSV/XLSX upload (10 MB file limit and configurable 1–5,000-row limit), column inspection, saved column mapping and first-sheet or named-sheet selection.
- Configurable `YYYY-MM-DD`, `DD/MM/YYYY`, or `MM/DD/YYYY` joining dates, default employee/manager role, default work mode, trimming and optional blank-row removal.
- Duplicate behavior: reject a batch, or skip existing/repeated employee codes and work emails. The skip option applies **only** to duplicates; other data errors still block the entire import.
- Required field validation: employee code, official name, work email, designation, existing department, office/location and joining date. Optional fields: role and work mode.
- Preview showing first ten validated records, total count, duplicate count and up to 100 error details. A preview never creates or modifies employees.
- A 15-minute signed confirmation token bound to the uploaded bytes, current saved settings and HR administrator. To create accounts, type **IMPORT** and submit the **same file** again.
- Read-only import history with counts and filenames; downloadable CSV template based on saved mappings.

**Safety:** The importer never overwrites existing employee records and creates only **inactive** accounts with random unusable credentials. An HR administrator must separately invite/activate users from **People Management → Account Provisioning**. No workbook bytes, raw passwords or raw row data are retained in the new import tables. Validation failures prevent the entire import from being committed. Import events are audited.

The importer is for **employee master data**, not applicant/candidate CVs. Candidate Excel imports remain under **Talent Management → Candidate Search & Database**. All previously configured HR quality monitoring and hiring-stage settings remain intact. No demo candidates are preloaded.

## Safe installation

1. Make a backup of your existing MySQL volume and verify that it can be restored. Preserve your private `server/.env`, JWT signing secret and encryption configuration.
2. Extract the project and deploy updated backend and frontend source files. Install server Python requirements (`server/requirements.txt` now includes `openpyxl`) and frontend dependencies, then rebuild your app.
3. On an **existing** MySQL database, apply **`database/17_HR_DATA_QUALITY_IMPORT_ADD_ONLY.sql`** to add two tables and one index. The backend schema initializer can also create these tables at startup if the MySQL account has DDL permissions; keep using your existing migration workflow.
4. **Do not use** the fresh-install SQL on an existing database. Do not delete or reset Docker MySQL volumes. No existing rows are altered by the migration.
5. Run `CHECK_HR_DATA_QUALITY_IMPORT.bat` on Windows (or `python server/data_quality_import_test.py` and `python server/mysql_feature_schema_integrity.py --file-only`).
6. On your deployed system, run the existing read-only live MySQL checker, then preview a small CSV with test employees. Only confirm after reviewing the preview and validating duplicate settings.

## MySQL schema

Two additional tables extend the 215-table baseline to **217 tables**:

- `hr_data_quality_import_settings`: saved global import mappings, validation preferences and last editor.
- `hr_data_quality_import_history`: filename, SHA-256 digest, total/created/skipped counts, importing administrator and time (no uploaded file bytes).

The canonical `server/mysql_schema.sql` and `database/01_application_schema.sql` match. `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` is for a **new empty database only**. Existing features and all 95 schema-only foundation tables remain preserved.

## Known verification limits

Automated tests run with isolated SQLite fixtures; MySQL schema and constraints are checked structurally. A live MySQL migration, production Vite build, and browser click-through on your configured HRM server must still be verified independently. The import flow is intentionally limited to HRIS core employee fields; bank details, identity documents, salary changes and candidate records are not accepted here.



---


<a id="guide-http-500-troubleshooting-guide"></a>

## Source: `HTTP_500_TROUBLESHOOTING_GUIDE.md`

# SASS HRM — HTTP 500 diagnostics and safe health-check release

**Source:** Latest floating AI bot release, 25 November 2026.

## What this fixes

The old `/api/health` endpoint used the normal database wrapper, which could attempt schema installation during a status check, and returned an unhelpful HTTP 500 on database errors. The new `/api/health` connects to MySQL directly, runs only `SELECT 1`, and returns **HTTP 503** with a non-sensitive message if the database is unavailable. The new `/api/live` answers whether the API process is alive without touching the database. The existing `/api/ready` still checks required tables and reports HTTP 503 when a module is unavailable.

This is a *diagnostic improvement*, not a claim that an unknown live HTTP 500 has been resolved. The source of an actual 500 must be identified from the server error log for the failing URL.

## Diagnose a deployed server

1. Open `https://YOUR_BACKEND/api/live`. It should return JSON status `alive`.
2. Open `https://YOUR_BACKEND/api/health`. It should return JSON status `ok`, or 503 if MySQL is unreachable.
3. Open `https://YOUR_BACKEND/api/ready`. It checks important HRM tables (and reports 503 if unavailable).
4. Run `python scripts/diagnose-http-500.py --url https://YOUR_BACKEND` (do not use the frontend host unless it actually runs the backend).
5. In the hosting dashboard, inspect the **backend application logs at the exact time** of the HTTP 500. Find the failing API request path and the exception type. Redact secrets, tokens, passwords, employee data and authorization headers before sharing.
6. Verify the backend has a valid `JWT_SECRET` (40+ characters), `DB_ENGINE=mysql`, and correct MySQL connection variables. `MYSQL_HOST` overrides Railway's `MYSQLHOST`; remove local `MYSQL_HOST=127.0.0.1` and `MYSQL_PORT=3307` overrides when using managed Railway MySQL.
7. Confirm the frontend `VITE_API_URL` is the backend base origin, e.g. `https://your-backend.example` **without `/api`**, and rebuild/redeploy after changing Vite env variables. Check CORS to match the HTTPS frontend origin.

For authorized host operators only, run the read-only command `python scripts/diagnose-http-500.py --database` (or `DIAGNOSE_HTTP_500.bat` on Windows) inside the installed application environment. This opens MySQL directly and checks four key tables with zero-row reads. It does not install schema or modify candidate/employee data.

## Interpret results

- `/api/live` fails: wrong backend URL, unavailable process, or reverse-proxy/startup deployment issue.
- `/api/live` passes but `/api/health` fails: backend is running; troubleshoot MySQL connection.
- `/api/health` passes but `/api/ready` fails: required HRM schema tables may be missing or inaccessible; preserve your database and review additive migrations.
- All three pass but one AI action returns 500: inspect the **specific `/api/ai/copilot/...` endpoint log**, record ID/request time (not private contents), and its underlying database operation/provider configuration.
- All three show HTML: the URL is likely hitting the frontend rewrite, not FastAPI; correct `VITE_API_URL`.
- A page build fails with 500 before HRM opens: inspect hosting/build logs and npm dependencies. This diagnostic does not replace a completed `npm ci && npm run build`.

## Tests

`cd server && SASS_HRM_TESTING=1 DB_ENGINE=sqlite JWT_SECRET=... python http_500_health_test.py` (set environment variables using your own shell): verifies status behavior and error privacy with a test-only SQLite database. This is *not* a live MySQL test.

**Production precautions:** Do not reset MySQL, delete records, expose `.env`, disable authentication, grant global privileges, or change model permissions to work around HTTP 500. Back up before any deployment and test first in staging.



---


<a id="guide-import-privacy-controls-mysql-connectivity-phase38"></a>

## Source: `IMPORT_PRIVACY_CONTROLS_MYSQL_CONNECTIVITY_PHASE38.md`

# Phase 38 — Versioned HRIS import templates and privacy reviews

Based on Phase 37. Existing 380-table schema and all SQL files unchanged. New workflows use the existing transactional MySQL adapter; SQLite is permitted only in isolated tests.

- Excel & module data center: HR-only personal HRIS column-mapping templates, required/optional canonical field validation, distinct source headers, immutable revision history and stale-revision checks. The template is copied manually to existing HRIS import settings; no automatic application or import.
- HR data quality center: HR-only advisory retention-hold requests against an existing employee or candidate ID. Independent approve/reject, creator cancellation, duplicate active/pending checks, final decision protection. Does not enforce a legal hold or prevent deletion by other features.
- HR data quality center: HR-only employee data-export review with employee ID, allowlisted scope, purpose, independent approval/rejection, creator cancellation and duplicate pending checks. Approval does not generate a file, grant permission, or release any data.
- Paginated tables and forms, parameterized queries, role checks, transactionally recorded audit events. No automatic disclosure, deletion or permission changes.

## Verification
- Phase 38 isolated SQLite API test passed after fixing a missing GET pagination parameter. Covers ownership, input validation, revision conflict, duplicate requests, independent review, finalized-state protection, audit rollback and absence of a generated export.
- Phase 37 and extended CRUD regression tests passed; mocked MySQL structural audit passed after updating inventory assertions to match 125 extensions / 96 foundations.
- Regenerated static audit: 285/380 tables with detected SQL references (95 remaining), 125 implemented extension tables, 96 foundation tables, 814 API method/path registrations, 75 feature contracts. These are not live connectivity or full-workflow certification.
- Modified TSX syntax transpilation passed; full frontend type checking, production build and browser testing not performed.
- Docker/MySQL unavailable here. Run TEST_IMPORT_PRIVACY_CONTROLS_ISOLATED_MYSQL.bat only in a clean disposable test environment, then verify staging before deployment. Do not reset the existing MySQL volume. Back up existing configuration and database first.



---


<a id="guide-inbox-controls"></a>

## Source: `INBOX_CONTROLS.md`

# SASS HRM Enterprise: Notification Inbox controls

This package includes the prior Coverage Planner release. Upgrade frontend and backend together. There are no new database migrations.

- Inbox settings check the saved configuration before changing or resetting it. If another tab or client changed it, your draft is kept until you choose **Discard draft and load saved settings**. The previous API routes still work. Saving an unrelated preference, such as compact view, no longer resets the notification tab, sort, or page.
- Notification and personal reminder lists distinguish loading, failed and empty views. Results from a different filter or page cannot be acted on while the new view loads. A failed list shows a retry button. Selecting an unread filter does not change the total unread count for the account.
- Existing notification read/unread, archive/restore, bulk actions, and private reminder add/edit/complete/delete are unchanged in scope.

## Staging verification

Use a separate, disposable database. Never reset live MySQL volumes.

1. Open Inbox settings in two tabs under one test account. Save different settings in the first. Try saving or resetting from the second. Confirm that the second tab reports the conflict without changing saved settings. Reload saved settings using the button and reapply the intended edit.
2. Filter to Archived, then change only compact mode. Confirm the current filter stays selected. Repeat for a reminder tab while another reminder has an editing draft.
3. Simulate a failed fetch when switching notification or reminder views. Confirm it shows an error instead of empty results from the new view, the prior view cannot be acted on, and Retry restores the view after the connection recovers.

Automated checks: `python scripts/test-consolidation.py --jobs 8`, `node tests/inbox_controls_review.mjs`, and `npm run build` in `web`. The extended `tests/notification_inbox_browser_smoke.cjs` requires Chromium and a disposable seeded instance; it was not run for this package. Live MySQL was not verified.



---


<a id="guide-jd-ats-feature-and-test-report"></a>

## Source: `JD_ATS_FEATURE_AND_TEST_REPORT.md`

# SASS HRM — SASS INNOVATIONS ENTERPRISE — Job Description Excel Import / Export and ATS Candidate Matching

**Release:** 18 November 2026  
**Project:** SASS HRM — SASS INNOVATIONS ENTERPRISE, based on the Saritha merged source  
**Database:** 243 tables, 2,012 columns, 279 named indexes, 447 foreign keys

## Implemented functionality

The same Job Description Library is available under **Candidate Search & Database** and **Recruitment ATS**.

- **Manual JD creation/editing:** Job Posting Title, Description (required), department, location, employment type, required and preferred skills, minimum experience, education, status and optional linked job opening.
- **Excel and CSV import:** Upload XLSX/CSV, preview validation before saving, required column checks, duplicate skip/reject settings, safe row parsing and import history. No partial writes for invalid batches; max 2,000 data rows and 8 MB upload.
- **Export:** Download all job descriptions as XLSX or CSV; downloadable empty XLSX import template. Exported spreadsheet cells are guarded against formula injection.
- **Permanent JD deletion:** Administrator-only individual hard deletion with typed confirmation and bulk clear-all with current-count verification, reason and typed confirmation. Does not delete candidate, employee or job-opening data; immutable audit events are retained. Confirm the scope before using.
- **Candidate match percentage:** Select a JD; rank saved candidate profiles on job-related evidence such as skills, role, description, experience, education. Results are 0–100% *advisory matching scores*, with matched/missing skills and per-category evidence. Results do not change hiring stages or reject applicants. Profiles must already exist in the candidate library.
- **Security:** Admin creates/edits/imports/deletes; manager or admin can browse/export/run scores; employees cannot browse the JD/candidate search tools.
- **Navigation:** Both recruitment screens share this workflow, and selected candidate profiles can be opened from Recruitment ATS.

## Files to use

- `database/20_RECRUITMENT_JD_LIBRARY_ADD_ONLY.sql` — migration for already-upgraded 241-table MySQL database.
- `server/job_descriptions.py` — audited API implementation.
- `web/src/JobDescriptions.tsx`, `web/src/job-descriptions.css` — new interface.
- `server/job_descriptions_test.py` — synthetic API tests.
- `JD_IMPORT_AND_ATS_MATCHING_UPGRADE_GUIDE.md` — detailed steps.
- `CHECK_JD_ATS_FEATURES.bat` — offline checks or `/LIVE` read-only audit after deployment.

## Database and preservation

Only 2 new tables are appended: `jd_import_batches`, `recruitment_job_descriptions`. Historical 241 table definitions are unchanged, and the SQL contains no employee/candidate/job/payslip seed records or destructive migration statements. Existing Railway and Vercel configuration files remain part of the merged package. Static code coverage inventory currently finds direct SQL references for 129 tables and 115 other tables without such references; presence is not proof of end-to-end support.

## Testing performed

- **18 / 18 selected backend and database regression scripts passed** after updating historical table-order test expectations. Coverage includes JD API/Excel import/export/matching/deletion, candidate library, recruitment hiring, expense management, asset management, HRIS import, attendance, payroll, permission and database audits.
- **39 frontend TypeScript/TSX source files passed syntax parsing** using TypeScript parser (this is not a full production typecheck/build).
- **73 navigation routes** passed offline static route tests; merge preservation and schema inventories passed.
- MySQL DDL and migration agree at **243 tables, 2,012 columns, 279 named indexes and 447 FKs**.
- The full 63-suite test sweep exceeded runtime limits and is not certified as passing.
- **Not verified:** Full Vite production build (`npm ci --offline` lacked cached dependencies), actual MySQL migration, live Railway/Vercel deployment, browser-driven end-to-end testing or matching quality against real resumes.

## Important boundaries

This is an **explainable heuristic** match percentage, **not a vendor-issued ATS compatibility score** or proof that an applicant is suitable. It relies on saved candidate text and professional profile fields; it does not parse attached PDF/DOCX resumes or evaluate certificates. A human must review candidates. The release is a source ZIP, **not a modification of your hosted app**.

## Upgrade safety

1. Back up your actual MySQL database and verify your restore plan.
2. If the Saritha installation is older than 241 tables, first complete the earlier migrations in `SARITHA_105_TO_241_DATABASE_UPGRADE_CHECKLIST.md`.
3. Apply **only** `database/20_RECRUITMENT_JD_LIBRARY_ADD_ONLY.sql` to the configured live schema once all earlier migrations are present.
4. Redeploy the backend and frontend, install dependencies, then run `CHECK_JD_ATS_FEATURES.bat /LIVE` and perform administrator/manager/employee checks in a staging browser.
5. **Never run the fresh-install SQL on a populated MySQL database, and never reset MySQL volumes as an upgrade step.**



---


<a id="guide-jd-import-and-ats-matching-upgrade-guide"></a>

## Source: `JD_IMPORT_AND_ATS_MATCHING_UPGRADE_GUIDE.md`

# SASS HRM Saritha — Job Descriptions & Candidate ATS Matching

**Release:** 18 November 2026 | **Database:** 243 tables (241 existing unchanged + 2 new)

## What is included

Both **Candidate Search & Database** and **Recruitment ATS** now display the same MySQL-backed **Job descriptions & candidate match scores** workspace.

- HR administrators can manually create, edit, view and permanently delete JDs. Required fields are **Job Posting Title** and **Description** (at least 10 characters). Optional fields: department, location, employment type, required/preferred skills, minimum years of experience, education, opening ID and status.
- Upload CSV or XLSX files. **Preview** required before a SHA-256-bound **Confirm import**. Two duplicate modes: `skip` identical JDs, or `reject` the entire import. Invalid rows block all writes. Maximum 2,000 non-header rows and 8 MB compressed upload. Worksheets named **Job Descriptions** take priority; otherwise the first worksheet is read. Formulas are treated as text, not executed.
- Download an empty XLSX template from the UI. Export all stored JDs as XLSX or UTF-8 CSV, with formula-injection-safe cell values. Imported files are *not* retained as bytes; import metadata remains in MySQL until a confirmed clear-all operation.
- Search, filter by status and browse JDs. Select a JD to calculate **advisory ATS match percentages (0–100)** for the existing candidate database, including role/title, explicit or inferred skills, JD text, experience and available educational evidence. Results show matched/missing skills and a criteria breakdown. Thresholds can be changed. The highest 100 matching candidate results are returned per request; the API evaluates all current candidates in paged database batches.
- From Recruitment ATS, **Open candidate profile** switches to Candidate Search and opens that candidate's saved profile.
- Single-JD hard deletion requires typing `DELETE`. Bulk-JD deletion requires an administrator, a fresh count preview, a reason and typing `DELETE ALL JOB DESCRIPTIONS`. JD rows and import-history rows are removed; audit events remain to record accountability. The operation **never deletes candidates, applications, or job-opening rows.**

**Permissions:** HR administrator (`admin`) may change/import/delete JDs; management (`manager` or `admin`) may view/search/export and calculate advisory matches; employees cannot access JD or candidate database endpoints.

## Safely upgrade an existing 241-table MySQL installation

1. Back up the MySQL database and confirm restoration is possible. Do not delete or reset volumes.
2. Confirm the deployment is already on the complete 241-table schema. For an older Saritha install, apply and verify the previous incremental migrations from `SARITHA_105_TO_241_DATABASE_UPGRADE_CHECKLIST.md` before continuing.
3. Apply **only** `database/20_RECRUITMENT_JD_LIBRARY_ADD_ONLY.sql` to the **configured SASS HRM database** (not the whole fresh-install script). It creates `jd_import_batches` and `recruitment_job_descriptions`; no existing tables are altered.
4. Deploy the updated FastAPI backend and React frontend. Keep your existing Railway / Vercel environment settings and secret values. Ensure `server/requirements.txt` is installed (includes `openpyxl` for XLSX input/output) and the frontend's npm dependencies are installed.
5. Run `CHECK_JD_ATS_FEATURES.bat` for offline checks. After verifying the real database/credentials, run `CHECK_JD_ATS_FEATURES.bat /LIVE` for read-only schema/table-access auditing.
6. In the browser, sign in as an HR administrator; open **Recruitment ATS** or **Candidate Search & Database**, use the Excel template, confirm an import, add a manual JD, and calculate matches against candidates you have already imported. Check administrator/manager/employee role separation.

For a *brand-new empty database only*, install `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` (243 tables). **Do not use the fresh installer against a database that contains employee or candidate records.**

## ATS score interpretation

This is a **rule-based comparison estimate, not an officially certified ATS score** and it does not read or rank resumes from PDF/DOCX files, apply an external AI model, or decide hiring suitability. The score depends on what is recorded in the JD and the candidate professional profiles. Missing evidence can lower scores. HR must verify the underlying qualifications and make human-reviewed decisions. Scoring does **not** change pipeline stages, assign offers, or reject candidates.

The baseline categories use nominal weights: job title (25), required skills (45, if present), preferred skills (10, if present), description keywords (10, if any), minimum experience (10, if specified), and education (5, if specified). **Only categories applicable to that JD participate; their weights are normalized to 100%.** If explicit required skills are absent, the system looks for a known vocabulary of technical/business skills in the JD description; it does not treat inferred matches as verified certifications. Common personal attributes are ignored as text keywords. Outputs include a per-component evidence percentage so HR can inspect the ranking.

## Validation achieved offline

- The two table declarations match the authoritative MySQL schema, fresh installer and independent add-only migration.
- Independent API tests cover permission enforcement, synthetic candidate rankings, Excel+CSV upload/preview/commit, duplicates, hard deletion, bulk deletion, export, audit logging and candidate preservation.
- Current source has **243 tables, 2,012 columns, 279 named indexes and 447 foreign keys** in the authoritative schema.
- Navigation / TSX syntax / selected existing module regressions were run offline.

**Not performed in this environment:** Applying the SQL to a live MySQL server, complete Vite production build (npm package tarballs not cached), Railway/Vercel deployment, or browser-driven end-to-end testing. The packaged change is a source upgrade, **not a live website update**.



---


<a id="guide-learning-policy-mysql-connectivity-phase27"></a>

## Source: `LEARNING_POLICY_MYSQL_CONNECTIVITY_PHASE27.md`

# Phase 27 — skills, training compliance and policy exception reviews

Base: SASS_HRM_ENTERPRISE_MYSQL_CONNECTIVITY_PHASE_26.zip. Three existing tables connected to explicit HR-only list/create/finalize APIs and React forms, with three paginated linked-record selectors (12 new API method/path registrations).

- Skills & competencies: record a skill gap with catalog skill, required/current proficiency, priority and assessment date. Required level must exceed current; future dates are rejected. Review or cancel. Does not change official employee skill proficiency.
- Learning & training: select an employee's existing course enrollment, record a due date, finalize compliant (requires Completed enrollment), noncompliant (past due and not completed), or cancel. No automatic enrollment, certification or deadline processing.
- Policies & handbook: record a policy exception with existing policy, category and justification. Approval requires another HR reviewer who is neither the request creator nor the subject. Rejection/cancellation available. A recorded approval does not override or modify the underlying policy.

All three use the shared DB adapter, parameterized SQL, employee scope, locked writes, duplicate-open-case prevention, audit events in the same transaction, and immutable final decisions. No physical deletion of audit evidence. The existing HR role is the permission boundary. No new MySQL tables or migration SQL; existing full schema is required. No production database was accessed or changed.

## Source inventory (not live certification)

| Metric | Phase 26 | Phase 27 |
|---|---:|---:|
| MySQL schema tables | 380 | 380 |
| Tables with detectable SQL references | 251 | 254 |
| Tables without detected SQL references | 129 | 126 |
| Foundation tables | 130 | 127 |
| Implemented extension tables | 91 | 94 |
| API registrations | 699 | 711 |
| Feature contracts | 75 | 75 |

See docs/FULL_INTEGRATION_AUDIT.json, docs/REMAINING_CONNECTIVITY_TABLES.csv, database/FEATURE_TABLE_COVERAGE.csv. Foundation count and static unreferenced count are different metrics. Reference coverage is not proof of complete CRUD or live data persistence.

## Checks in this release

Passed isolated SQLite learning_policy_reviews_test.py (authentication, permissions, linked record ownership, validation, duplicate pending cases, separate approver, finalization, audit rollback, no unintended parent mutations). Passed mysql_connection_audit_test.py, mysql_schema_status_test.py (mocked MySQL/read-only structural checks), feature_records_extended_test.py (SQLite), modified App.tsx and PersonnelReviews.tsx syntax transpilation. Fixed SQLite-only initializer syntax before passing. Updated legacy count assertions, but did not rerun all legacy tests. Live MySQL, full frontend build, browser interactions and complete module regression not verified in this environment.

## Deployment

Back up the existing database and preserve environment configuration, Docker volumes and encryption keys. Extract into a separate directory. Use RESTORE_EXISTING_CONFIG.bat to restore previous configuration where applicable. On a clean test copy without server/.env, run VERIFY_LEARNING_POLICY.bat. With Docker available, run TEST_LEARNING_POLICY_ISOLATED_MYSQL.bat to test in a fresh disposable database. Run CHECK_ALL_DATABASE_CONNECTIONS.bat and CHECK_MODULE_MYSQL.bat --live on staging, and VERIFY_FRONTEND_BUILD.bat. Rebuild with START_DOCKER_FULL.bat after reviewing staging results. Do not reset MySQL volumes or apply fresh-install SQL to existing records.



---


<a id="guide-leave-and-signin-mysql-reporting"></a>

## Source: `LEAVE_AND_SIGNIN_MYSQL_REPORTING.md`

# Leave Management and Administrator Sign-in Review — reporting upgrade

Baseline: SASS_HRM_ENTERPRISE_ADMIN_SIGNIN_ADVANCED_REPORTING.zip. No production database access, credentials or employee data were used. All existing schema files remain unchanged.

## Leave Management
- Team leave balances and reports appears for HR administrators and managers. HR sees non-deleted employees, including inactive employees; managers see themselves and their direct reports only. Personal employee balances remain available separately.
- Search by employee name, employee code or department; select a calendar year and leave category. Server-side pagination returns 25 rows per UI page. Current policy allowance, approved days, pending days, remaining days, and a projected balance if every pending request is approved are displayed. Negative projection is an advisory warning, not a change in approval rules.
- Archived categories are shown if approved or pending usage exists in the chosen year. Reports use the request start year, calendar days, and current category allowances; no accrual, carryover, employee-specific allowances or historical policy reconstruction. Published payroll is not changed.
- Balance CSV and request CSV respect the applied scope and filters across all pages; request CSV also has a status filter. Both are audited and capped at 10,000 rows, with an error if oversized. Leave reasons are omitted. User-entered formula-like text is escaped, while actual numeric values remain numeric.
- New endpoints: GET `/api/leave/reports/balances`, `/api/leave/reports/balances/export.csv`, `/api/leave/reports/requests/export.csv`. Uses employees, leave_entitlements, leave_requests and audit_events.

## Administrator Sign-in Review
- New Daily activity & investigation queue section uses existing account search, role, account status and review-window filters. Daily successful sign-ins and distinct accounts are grouped by UTC date across all matching accounts, not just the active page. Days with no sign-ins are omitted. Rolling periods include partial UTC days at boundaries.
- Cross-account queue can filter open, resolved, dismissed or all recorded findings and finding category. Oldest-opened records first, with employee, sign-in time, category, reviewer, opening/finalization time and status. The HR administrator can resolve or dismiss open findings from the queue, using the existing audited, transaction-protected decision API. Deleted accounts in the explicit historical filter are read-only.
- New endpoint: GET `/api/security/admin/activity/insights`. Uses account_login_events, account_login_investigation_notes, employees; existing decision API writes investigation status and audit_events. Previous CSV exports and individual review are retained.
- Successful sign-ins only, within the existing maximum 180-day retained window. No failed-login/device/IP/location monitoring or automatic threat detection. Findings whose sign-in is no longer retained are not in this queue.

## Verification
Ten targeted scripts passed using isolated SQLite / source compatibility checks: leave_signin_insights_test.py, leave_management_test.py, leave_categories_test.py, leave_policy_controls_test.py, admin_signin_reporting_test.py, admin_signin_pagination_test.py, phase18_login_review_test.py, security_center_v45_test.py, exports_v24_test.py, mysql_sql_compat_test.py. All 77 TS/TSX source files (excluding declaration files) passed syntax transpilation. No full type-check or production browser verification: npm ci --offline failed because vite 5.4.21 was not cached. MySQL launcher returned BLOCKED because Docker is unavailable; no live MySQL verification. The full repository suite was not run.

Refreshed source audit: 75 feature contracts, 578 API registrations, 380 tables, 214 tables with detected SQL references, 167 remaining foundations. New endpoints use the existing main.db() MySQL adapter and bound query parameters. This is not production certification.

## Deployment
Back up production MySQL and preserve the environment and data volumes. In a clean staging copy run `VERIFY_LEAVE_SIGNIN_REPORTS.bat`, install frontend dependencies and build, and run `TEST_LEAVE_SIGNIN_ISOLATED_MYSQL.bat` with Docker Desktop and Python requirements. The latter launches a temporary MySQL 8.4 database using the existing isolated runner; it is included but not live-tested. Deploy frontend and backend together after staging passes. No migration or reset needed. Hard-refresh and check Leave management and Account sign-in review with test role accounts.



---


<a id="guide-leave-category-release-notes"></a>

## Source: `LEAVE_CATEGORY_RELEASE_NOTES.md`

# SASS HRM Enterprise: Leave categories

In **Leave management → Organization leave entitlements**, an HR administrator can select from 16 suggested names or choose **Add custom leave category**. Suggestions include Annual, Casual, Sick, Personal, Emergency, Bereavement, Family Care, Maternity, Paternity, Parental, Adoption, Marriage, Compensatory, Study, Medical, and Unpaid Leave.

1. Select a suggested category and click **Configure selected category**, or add a custom name.
2. Set the approved annual allowance in whole days. Click **Save changes**.
3. The saved category appears in **Request leave** and in the floating SASS AI Assistant’s **Assisted actions → Submit my leave request**. The existing approval flow and per-category limits apply.

Suggested names do not activate automatically and carry no preset days. Zero days means the current approval rules cannot approve a positive-duration request in that category. Choosing a label such as Unpaid Leave does not automatically change payroll, deduct pay, override eligibility or create a separate statutory policy. Confirm company policy before enabling any category. Existing categories, requests and balances are not changed. This release uses the existing leave entitlement table and adds no leave schema migration.

## Updating

This full source ZIP includes the prior worldwide time-zone update. Back up the app and database, extract separately, merge files into your project while keeping the existing `.env` files and MySQL volume, and rebuild with your usual launcher. Do not rerun setup or reset MySQL.

Verify with `python server/leave_categories_test.py`, `node tests/leave_category_suggestions_render.mjs`, and `npm run build` from `web`. The browser click-through and live MySQL were not tested for this release.



---


<a id="guide-leave-management-release-notes"></a>

## Source: `LEAVE_MANAGEMENT_RELEASE_NOTES.md`

# SASS HRM Enterprise: Leave management update

Open **Compensation → Leave management**. Use the status, category and start-date filters to find requests. **View available leave categories and rules** shows the active allowances and limits.

## Requests
- Employees can edit or cancel their own pending requests. HR administrators can edit pending requests with an audit reason. A saved edit still needs approval. A manager can review their team’s requests as before.
- The owner or an HR administrator can permanently delete a pending or cancelled request with a reason. Approved and rejected requests and requests with dependent records are protected. Cancel instead if you want to keep the request in history.
- New or rescheduled requests must follow the configured category, notice period and duration. When an existing request has not changed dates or category, its reason can still be edited even if HR has changed or archived its category.
- Existing approved requests and balances are not rewritten by the upgrade. Existing pending requests can still be decided when their category is archived. Reducing a category's allowance below already approved usage for the current year is blocked.

## Leave settings (HR administrator)
- Add a suggested or custom category. Edit its description, annual allowance, max calendar days per request (1–365), and minimum calendar days’ notice (0–365). Leave spanning two calendar years still needs separate requests. The upgrade preserves the previous defaults of 30 days per request and no advance notice.
- Archive or restore categories. Archived categories cannot be used for new requests, including in the AI Assistant.
- Rename only unused categories. Permanently delete only archived categories without history, after supplying a reason.
- These settings do not implement accrual, payroll changes, working-day or half-day calculation, carryover, or jurisdiction-specific eligibility.

## Upgrade
This full source ZIP includes the earlier worldwide time-zone and leave-category updates. Back up your project and database, extract separately, merge while keeping your existing `.env` files and MySQL volume, then rebuild the API and frontend with your normal launcher. The API automatically adds four fields to existing category records at startup without changing allowances. MySQL schema migration requires the normal database permissions. Do not rerun first-time setup or reset the database.

The build, isolated API flows, legacy SQLite upgrade and MySQL schema/migration checks were exercised. A live MySQL upgrade or browser click-through was not verified.



---


<a id="guide-leave-policy-controls"></a>

## Source: `LEAVE_POLICY_CONTROLS.md`

# SASS HRM Enterprise: leave policy controls

This full source package builds on **People Controls**. It adds no schema changes and contains no production records or credentials.

## What's changed

- Under **Organization settings → Company identity**, save a recognized IANA time zone. **Leave management** uses it to decide the local date when a request is drafted and validated, including notice periods. AI-assisted requests use the same validation, including on confirmation. UTC is the fallback when the organization time zone has not been saved or is unusable. Changing the setting does not change dates already on record.
- **Leave management → My leave balances** shows approved days, current allowance, and days remaining by category. Select the current, previous, next, or any year with one of your requests. These are estimates; historical views use today's policy and do not include accruals or carryover. Pending requests do not reduce the displayed balance. Both personal assistant entry points use the same current-year balance service.
- Date filters include requests that overlap the filter period, even if they began before it.
- HR cannot lower a category's allowance below days already approved for any employee in the current or a future calendar year. The test compares each person's usage within each year, not the combined usage across years. Earlier years' approved records are preserved even if the current policy changes.

## Verify before deploying

1. Use a staging copy and back up your MySQL database. Do not delete or reset existing volumes. Upgrade frontend and backend together.
2. Set your organization's zone. As an employee, verify it appears in Leave management, open **Request leave**, and verify the initial date. Check a category's minimum notice in the form and through the assistant.
3. Seed synthetic approvals for two calendar years in staging. Select each year, including the current and next year, and confirm the balances are separated. A request spanning the selected filter start should appear.
4. As HR, try to cut an allowance below synthetic approved days in a future year. The change should be rejected and the old allowance retained.

Automated checks: run `python scripts/test-consolidation.py --jobs 8`, `node tests/leave_controls_review.mjs` (after installing frontend dependencies), and `npm run build` in `web`. Automated backend tests use isolated SQLite. They do not prove browser, SMTP, or live MySQL behavior.



---


<a id="guide-lifecycle-compliance-mysql-connectivity-phase23"></a>

## Source: `LIFECYCLE_COMPLIANCE_MYSQL_CONNECTIVITY_PHASE23.md`

# Phase 23 — Employee lifecycle, leave and payroll compliance review connectivity
Base: SASS_HRM_ENTERPRISE_MYSQL_CONNECTIVITY_PHASE_22.zip. Partial integration release, not full connectivity certification.

## New features
- Employee HRIS: personnel action review (promotion, designation change, transfer or other), proposed effective date, justification and approve/reject/cancel. Does not apply any change to the employee HRIS.
- Profile management: contact change review by field and authorized internal request reference; approve/reject/cancel. Does not store new contact details or update private contact records.
- Employee HRIS: work authorization review by jurisdiction, category and optional expiry; expired records cannot be verified. No automated legal eligibility determination.
- Employee HRIS: employment letter register by letter type, internal document reference and optional expiry; mark issued or cancelled. No document generation, delivery or storage; record only documents separately approved and issued. Expired letters cannot be marked issued.
- Payroll Workbench: tax residency declarations by year, jurisdiction and declared category; verify/reject/cancel. Does not change statutory tax treatment or payroll.
- Leave Management: encashment review by existing active leave category, requested days and period; approve/reject/cancel. No automatic payment or deduction from balances.
- Leave Management: entitlement adjustment review by existing active category, date, signed day delta and reason; approve/reject. Does not apply the adjustment to the official balance. The existing schema stores the actor/time of these decisions in the audit trail rather than the adjustment row.

All seven workflows expose separate GET/POST/PUT APIs with HR-only access, employee-scoped selection, pagination, duplicate pending prevention through employee locks, validation, audit logging in the same transaction and finalized record protection. Leave approvals revalidate the category; numeric day inputs support up to two decimal places and are constrained to 366 days (positive for encashment, signed nonzero for adjustment). Deleted employees are excluded from current selectors; existing records remain stored. Existing source schemas are unchanged. No generic database editor or automated statutory changes.

## Verification
13 targeted backend scripts passed using isolated SQLite databases: lifecycle_compliance_reviews_test, payroll_attendance_reviews_test, personnel_review_workflows_test, followup_review_workflows_test, leave_categories_test, leave_management_test, mysql_connection_audit_test, mysql_schema_status_test, mysql_sql_compat_test, module_mysql_provisioning_test, feature_records_test, feature_records_extended_test, phase9_workflow_test. The new test checks authorization, ownership, duplicate concurrency, all seven finalization flows, expiry and decimal validation, active category checks, audit rollback, unchanged employee/leave/payslip state and deleted employee exclusion. Other existing audit count assertions were updated but not all of those scripts rerun. 219 server Python files parsed; 78 non-declaration frontend TS/TSX files transpiled without syntax errors; all three existing frontend logic tests passed. Full frontend production build attempted but missing React/Lucide/Vite types/dependencies; not certified. Disposable MySQL test attempted but Docker unavailable; live MySQL and deployed browser behavior unverified. Full backend regression suite not rerun.

## Source audit
380 schema tables unchanged; 235 with detected backend SQL references (was 228), 145 without (was 152); 146 foundation classification (overlaps with reference coverage); 75 implemented extensions (was 68); 647 registered APIs (was 626); 75 representative feature routes registered. All original SQL files unchanged. docs/REMAINING_CONNECTIVITY_TABLES.csv contains outstanding review inventory. SQL reference coverage is not equivalent to full end-to-end functionality. Some foundations may not need a UI or implementation. Review required business rules before connecting them.

## Deployment
Back up existing MySQL, configuration and uploaded files. Preserve .env, server/.env, MySQL volumes and storage. Deploy frontend and backend together in staging first. No reset or new migration if the full existing 380-table schema is installed. Run VERIFY_LIFECYCLE_COMPLIANCE_REVIEWS.bat only from a clean test extraction without server/.env; run TEST_LIFECYCLE_COMPLIANCE_ISOLATED_MYSQL.bat with Docker installed; run VERIFY_FRONTEND_BUILD.bat after installing dependencies. Do not delete volumes.



---


<a id="guide-module-controls-release"></a>

## Source: `MODULE_CONTROLS_RELEASE.md`

# SASS HRM Enterprise: module controls update

This full source ZIP continues from the Modules & Settings release. It keeps existing modules, role restrictions, database tables and audited API endpoints.

- **Employee Services → Employee documents → Document register:** Search by title or employee, and combine search with document type and review status. Reset the filters without leaving the register. Controls only filter rows already returned for that account. HR edit/delete actions and review history are unchanged; the Secure Document Vault is separate.
- **People Management → Organization settings → Workspace preferences:** Unsaved preferences survive the page's Refresh data action. Save is unavailable until the current settings load; invalid numeric values are blocked. Discard returns to the latest loaded values.
- **Expenses & claims → Expense policy settings:** The policy form also preserves unsaved changes on refresh. Claim forms still use the last saved policy, not the administrator's draft. Save validates amounts, the submission window and allowed categories. If the active policy could not load, refresh before submitting or editing a claim.
- **Saving:** Organization preferences and Expense policy recheck current settings before writing. They merge edits to different fields and warn when the same field changed elsewhere. This check is not a server lock; role checks and audits remain on the original endpoints.

## Verify before installing

Run `CHECK_FULL_SYSTEM_AUDIT.bat` from the extracted full bundle. In `web`, run `npm ci` then `npm run build`. With web dependencies available, run `node tests/module_settings_review.mjs` from the project directory for frontend coverage of filtering, permission-aware links, and draft/merge behavior.

This update adds no new migration. Back up your current MySQL database and verify the new build on a separate staging database. Keep your existing volumes. As documented in the previous releases, older backends may show entries you removed with Employee Documents Delete. Do not point those builds at live data after using that feature.



---


<a id="guide-module-mysql-provisioning"></a>

## Source: `MODULE_MYSQL_PROVISIONING.md`

# Latest expansion

See [330-table upgrade](RELEASE_HISTORY.md#guide-enterprise-mysql-330-upgrade). Counts in earlier release notes are historical.

# SASS HRM — module database provisioning

The original 290-table schema is retained. No speculative or duplicate tables have been added. The new tools create the complete relational schema for a new database and audit representative dependencies for 75 canonical screens. The CSV and JSON plans cover 115 distinct representative tables; the full schema inventory covers all 290. 131 tables are classified as foundations, and the offline source scanner finds 160 tables with direct SQL references (overlap is possible). These counts are not workflow certifications.

## Existing installation (recommended)
1. Back up and verify restoration using the existing backup workflow. Keep the existing Docker volume.
2. Run `CHECK_MODULE_MYSQL.bat` for the offline module plan, or `CHECK_MODULE_MYSQL.bat --live` from a configured backend Python environment for read-only live checks. Alternatively use `python server/module_mysql_provisioning.py --live --expected-database sass_hrm`.
3. If there are missing tables, stage the existing guarded `INSTALL_FULL_MYSQL_SCHEMA.bat` procedure. It refuses unreviewed missing columns and prompts for the expected database and APPLY. See DATABASE_PROVISIONING_CONTROLS.md. Do not run fresh-install SQL on a populated database.
4. Repeat the live check and test authorized API/UI workflows. No table-count check certifies CRUD or permissions.

## New installation
Use existing Docker setup, or use a privileged provisioning account with the new CLI. Install backend requirements first. Example dry run:

```shell
python scripts/create-module-mysql-database.py --database sass_hrm_staging --user root
```

To actually create a NEW database, append `--confirm CREATE`. A password is requested securely (or set SASS_MYSQL_PROVISION_PASSWORD in the process environment). Default host/port are local 127.0.0.1:3307; use explicit flags for other endpoints. Do not use a remote non-TLS connection for credentials. This CLI creates the schema, not MySQL accounts/grants. Configure the normal least-privilege application account and MYSQL_DATABASE separately, then start the app to perform normal initialization. Alternatively import `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` into a new database using the MySQL client; do not use --force.

MySQL DDL is nontransactional. A failed fresh install may leave a partially created database. The CLI never drops it automatically. Check errors and inspect the database before retrying. Existing databases are refused by CREATE DATABASE without IF NOT EXISTS.

## Files
- `database/MODULE_MYSQL_PLAN.csv` and `.json`: module dependency plan.
- `database/ALL_MYSQL_TABLES.csv`: complete existing inventory.
- `server/module_mysql_provisioning.py`: offline/live report; optional --csv and --json exports must use new filenames.
- `scripts/create-module-mysql-database.py`: explicitly confirmed fresh provisioning.
- `server/module_mysql_provisioning_test.py`: isolated plan tests.

The global tax calculator has no persistent table mapped in the original contract. No unnecessary table was added. The audit uses representative dependencies only, and does not claim full persistence for any feature. No live MySQL instance was available during package preparation.



---


<a id="guide-module-settings-release"></a>

## Source: `MODULE_SETTINGS_RELEASE.md`

# SASS HRM Enterprise: modules and settings update

Open **People Management → Administration settings center → Modules & settings directory**. Search by feature, setting, or task and open the original module. For example, search for “document”, “payroll”, or “time zone”. The directory labels controls that live inside their modules, such as pipeline-stage settings and expense policy settings. Related-settings shortcuts in relevant modules show only pages the signed-in user can open. They do not add another copy of a setting.

## Settings editor fixes

The following existing administration forms now share the same load, refresh, validate, discard, and save behavior:

- **Workflow settings:** action-center notice and HR reminder windows.
- **Talent & employee services settings:** hiring, service cases, people development, learning, and other review guidance.
- **Compensation settings:** attendance, shifts, leave, timesheets, expense review, benefits, and payroll guidance.

The forms require a successful settings load before saving. An empty number isn’t converted to zero. Refresh keeps your unsaved edits. Before saving, the form reads the current stored settings, merges edits to different fields, and blocks changes that conflict on the same field. Discard loads the latest known values. This pre-save check does not add a server-side lock across different administrators. The backend still checks permissions, validates inputs, and retains its audit behavior.

These changes do not alter payroll calculations or permissions, and they do not add blanket edit or delete actions to unrelated modules. The earlier Employee Documents edit/delete, employee code ordering, inbox consolidation, upload and leave changes are included. The module settings update itself adds no API route or database migration.

## Verification

Run the source and isolated backend tests with `CHECK_FULL_SYSTEM_AUDIT.bat`. In `web`, install locked dependencies with `npm ci` and build with `npm run build`. With web dependencies installed, run `node tests/module_settings_review.mjs` from the project root. It checks directory search results, permission-gated links, draft merge and conflict logic, blank number handling, and initial save guards.

Nothing was deployed to the live system. Before replacing an existing instance, back up MySQL, stage the new build against a separate database, and keep the existing volume. Do not point an older build at a database where you have used Employee Documents Delete, as older builds may show those removed register entries.



---


<a id="guide-mysql-237-table-release-report"></a>

## Source: `MYSQL_237_TABLE_RELEASE_REPORT.md`

# SASS HRM Enterprise — Operational Evidence Schema Expansion

**Release:** 17 November 2026  
**Base:** HR Data Quality Import & Settings, 217 tables  
**Output:** 237 MySQL table definitions (20 new), 1,962 columns, 271 named indexes, 436 foreign-key relationships.

## What changed

| Module | New tables | Examples |
|---|---:|---|
| Employee lifecycle | 4 | Contact-change reviews, employment letters, exit clearance, consent evidence |
| Attendance and leave | 4 | Manual punch approval, device clock drift, supporting-doc review, timesheet batches |
| Payroll | 4 | ESI/PF eligibility specialist reviews, off-cycle requests, payment exception cases |
| Recruitment ATS | 4 | Structured job skills, interview scorecards, offer acceptance events, candidate tags |
| Assets & data quality | 4 | Custody acknowledgements, disposal approvals, row-level import issues, import approvals |
| **Total** | **20** | Database structures only |

The 20 new tables contain **178 columns, 40 indexes and 53 foreign keys**.

## Included files

- `server/mysql_schema.sql`: authoritative 237-table backend schema
- `database/01_application_schema.sql`: byte-identical application schema
- `database/02_FRESH_INSTALL_ALL_IN_ONE.sql`: 237-table schema for *new empty* MySQL only
- `database/18_ADDITIONAL_OPERATIONAL_EVIDENCE_ADD_ONLY.sql`: 20 add-only tables for existing 217-table installations
- `database/ALL_MYSQL_TABLES.csv`: 237-table inventory with all required columns
- `database/FEATURE_TABLE_COVERAGE.csv`: static backend-reference map, **not** workflow certification
- `server/mysql_evidence_extension_test.py`: new integrity and migration tests
- `CHECK_ADDITIONAL_MYSQL_EVIDENCE.bat`: offline and optional live database verification
- `MYSQL_237_TABLE_UPGRADE_GUIDE.md`: upgrade procedure and limitations

## Verification performed

- **PASS:** Exact prior 217 table definitions and original creation order retained, all previous named indexes and foreign keys retained.
- **PASS:** Canonical schema / manual schema / fresh-installer / inventory parity.
- **PASS:** 20 new tables, all FKs refer to existing correctly typed columns, and each parent is created before its child.
- **PASS:** No candidate, employee or payroll records seeded; no destructive SQL or cascade deletes in migration 18.
- **PASS:** 18 selected schema/HR regression suites, plus 5 payroll/compensation regression suites; 73-page routing audit.
- **PASS:** Read-only fake-MySQL check detects missing table, index, FK, wrong schema and denied table privileges.
- **PASS:** Feature coverage inventory lists all 237 tables (123 with detectable static SQL references; 115 in the schema-foundation inventory, which can overlap with existing use).
- **NOT TESTED:** Real MySQL installation/privileges, full frontend build, authenticated browser E2E actions, and new 20-table operational workflows.

## Upgrade and safety

Back up and test restoration before modifying production. After confirming the current database matches the 217-table release, apply **only** `database/18_ADDITIONAL_OPERATIONAL_EVIDENCE_ADD_ONLY.sql` on the intended MySQL database. Validate with `CHECK_ADDITIONAL_MYSQL_EVIDENCE.bat /LIVE` (read-only), then an HR administrator can use the Developer Console database audit. Do not run fresh-install SQL against an existing deployment and **never reset MySQL volumes**.

**Schema-only warning:** The 20 new tables have no new user-facing screens, CRUD APIs, role authorization logic, or automated HR decisions. Existing HRM workflows were preserved in the source package; implementing those new workflows would be a separate engineering task. No changes were made to the user’s running production MySQL server or website.



---


<a id="guide-mysql-237-table-upgrade-guide"></a>

## Source: `MYSQL_237_TABLE_UPGRADE_GUIDE.md`

# SASS HRM Enterprise — MySQL 237-table upgrade

## What is included

20 additive MySQL tables (4 each across Employee HRIS, Attendance/Leave,
Payroll, Recruitment, and Assets/Data Quality). Earlier 217 table definitions
remain unchanged; there are **zero preloaded candidate records**.

Schema release totals: 237 tables, 1,962 columns, 271 named indexes, and
436 foreign-key references. The 20 new tables contain 178 columns, 40 named
indexes, and 53 foreign-key references.

## Upgrade an existing 217-table installation

1. Make and verify a restorable MySQL backup. Confirm that the 217 existing
   tables and columns match the previous release, including required indexes.
2. Confirm environment variables point to the intended database name. Do
   not remove MySQL named volumes or execute the fresh-install file.
3. Review `database/18_ADDITIONAL_OPERATIONAL_EVIDENCE_ADD_ONLY.sql`. Apply
   this **only** on the intended existing MySQL 8 database using an authorized
   database administrator account. Example (PowerShell or bash with `mysql`
   available and an already-configured client):

   `mysql --database=sass_hrm --user=<authorized_user> -p < database/18_ADDITIONAL_OPERATIONAL_EVIDENCE_ADD_ONLY.sql`

   Do not paste passwords into commands or log files. Adjust database name to
   match your deployment; do not run until you have tested restoring a backup.
4. Run `CHECK_ADDITIONAL_MYSQL_EVIDENCE.bat /LIVE` on Windows, or:

   `python server/mysql_feature_schema_integrity.py --live --expected-database sass_hrm`

5. Open Developer Console and use **Verify all database tables** as an HR
   administrator. The successful schema checker should report 237 tables and
   no missing columns/indexes/FKs; the table-access checker additionally
   verifies app-user privileges without reading confidential rows.
6. Rebuild and redeploy application services using your usual rollout process.

## New empty installations

Run `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` on a **new empty schema only**.
Never apply it over production data.

## Scope and limitations

The new tables are database foundations only. They do **not** authorize ESI/PF
changes, payroll payments, document processing, biometric verification or
candidate assessments. Corresponding forms, API operations, role-based
permissions, data retention controls and tests would be required before use.

This release is validated offline. It has not been installed into your live
MySQL server, nor has the full browser build been verified here. No live
employee, candidate, attendance, asset or payroll records have been changed.



---


<a id="guide-mysql-263-tables-release-report"></a>

## Source: `MYSQL_263_TABLES_RELEASE_REPORT.md`

# SASS HRM — SASS INNOVATIONS ENTERPRISE
## Database expansion report — 18 November 2026

### Scope

The **243-table** application package was preserved and extended with 20 add-only
InnoDB/utf8mb4 MySQL tables (migration 21). These are **schema-only foundations**;
there are no new frontend screens, APIs, persistence for ATS scores, or seeded
records from this change.

| Metric | Previous release | This release | Added |
|---|---:|---:|---:|
| Tables | 243 | 263 | 20 |
| Columns | 2,012 | 2,174 | 162 |
| Named indexes | 279 | 320 | 41 |
| Foreign keys | 447 | 497 | 50 |

### New tables by domain

**JD matching and reviewer history (5):**
- `recruitment_match_runs`
- `recruitment_match_results`
- `recruitment_match_review_notes`
- `recruitment_jd_revision_markers`
- `recruitment_jd_approval_requests`

**Candidate applications and interview operations (3):**
- `candidate_application_links`
- `candidate_interview_schedule_changes`
- `candidate_shortlist_decisions`

**Employee lifecycle and verification (3):**
- `employee_onboarding_task_assignments`
- `employee_employment_verification_requests`
- `employee_policy_exception_requests`

**Attendance and leave (2):**
- `attendance_location_exception_reviews`
- `leave_request_approval_steps`

**Payroll compliance (2):**
- `payroll_preflight_validation_results`
- `payroll_statutory_filing_receipts`

**Expenses (1):**
- `expense_receipt_verification_cases`

**Assets (2):**
- `asset_stocktake_sessions`
- `asset_stocktake_items`

**Integration data quality (2):**
- `integration_import_batches`
- `integration_import_row_errors`

### Database integrity and safety

- SHA-256 of the previous 243-table canonical schema is retained and verified:
  `495038839c9715fdebc3b8feba9a00c019de210dd3675e5352741ef0f359dc42`.
- `server/mysql_schema.sql` equals `database/01_application_schema.sql`.
- The fresh installer and additive migration contain the same exact 20 new table
  statements, in dependency-safe order.
- Migration 21 has 20 `CREATE TABLE IF NOT EXISTS` statements, with no `DROP`,
  `ALTER`, `TRUNCATE`, `INSERT`, `UPDATE`, `REPLACE` or `DELETE` statements.
- New FK types match their referenced columns. There are no cascading delete
  constraints in migration 21. Nullable references to JD rows use `SET NULL`
  to preserve the existing hard JD-deletion operation.
- `database/ALL_MYSQL_TABLES.csv` and `database/FEATURE_TABLE_COVERAGE.csv`
  have been regenerated. The static inventory reports 135 database-foundation
  tables; static references alone do not prove end-to-end workflows.
- The existing Saritha 105-table baseline DDL hash check and deployment-file
  preservation check passed.

### Tests completed offline

**Passed (selected):** main schema integrity, the new migration guard,
all named index/FK metadata checks, full schema, pre-existing advanced/
workflow/operational/planning/control/evidence migration checks, read-only
MySQL audit fakes, schema status, JD library, Candidate Search import,
Expenses & Claims, Asset Management, HRIS import, Hiring Stage Settings,
Payroll Workbench, Organization Setup and MySQL readiness tests. Python
module syntax compilation and merge-preservation checks passed.

**Not established:** full 64-script backend test suite (a broad run was
interrupted), route-audit completion, live MySQL migration / table permissions,
full frontend Vite production build and browser workflows.

### Deployment

Read `MYSQL_263_TABLES_UPGRADE_GUIDE.md`. Back up the existing production
MySQL database; apply only `database/21_RECRUITMENT_HR_OPERATIONS_ADD_ONLY.sql`
for a 243-table existing schema. Run `CHECK_MYSQL_263_TABLES.bat /LIVE` only
after staging and deploying. Do not reset database volumes or run the fresh
installer over production data.



---


<a id="guide-mysql-263-tables-upgrade-guide"></a>

## Source: `MYSQL_263_TABLES_UPGRADE_GUIDE.md`

# SASS HRM — SASS INNOVATIONS ENTERPRISE
## MySQL 243 → 263 table upgrade (18 November 2026)

This release adds **20 schema-only foundation tables** to the previous branded
SASS HRM 243-table project. It **does not** connect these foundations to new UI
screens or API workflows. Your existing Candidate Search, Recruitment ATS, JD
Excel/CSV imports, asset, HRIS and expenses features remain as before.

### 1. Back up and verify the existing database

1. Confirm your application is already at the previous **243-table** schema.
2. Back up the **intended** MySQL database and verify that you can restore it.
3. Check the configured MySQL database and Railway environment variables. Do
   not reset Docker/Railway volumes.
4. Apply the migration in **staging** first, and inspect any unexpected existing
   table of the same name before deployment.

### 2. Apply the *add-only* migration

For an existing populated database, apply **only**:

`database/21_RECRUITMENT_HR_OPERATIONS_ADD_ONLY.sql`

Example using the MySQL client (adapt host, port, user and database):

```bash
mysql --host=YOUR_HOST --port=3306 --user=YOUR_USER --password sass_hrm < database/21_RECRUITMENT_HR_OPERATIONS_ADD_ONLY.sql
```

This migration contains only `CREATE TABLE IF NOT EXISTS` statements. It
never inserts test candidates or changes employee/asset/expense/payroll rows.
`IF NOT EXISTS` does *not* repair existing incompatible table definitions.
MySQL DDL is not transactional; it can partially apply on failure.

For a **new empty database only**, use `database/02_FRESH_INSTALL_ALL_IN_ONE.sql`.
Do **not** use the fresh installer to upgrade an existing database.

### 3. Verify after deployment

On Windows (from the extracted project root):

```bat
CHECK_MYSQL_263_TABLES.bat
CHECK_MYSQL_263_TABLES.bat /LIVE
```

Offline checks verify exact schema/inventory/migration parity and FK types.
`/LIVE` makes read-only MySQL `INFORMATION_SCHEMA` checks and optional
`SELECT 1 FROM table LIMIT 0` table probes. This requires a reachable MySQL
server and valid configured credentials. It does not perform a migration.

For Linux/macOS or CI:

```bash
python server/mysql_operations21_extension_test.py
python server/mysql_feature_schema_integrity.py --file-only
python server/database_feature_coverage.py --check
python server/mysql_feature_schema_integrity.py --live
python server/check_all_mysql_connections.py --probe-tables
```

### 4. User-facing functionality and privacy

- The new matching, shortlisting, verification, payroll, stocktake and integration
  tables are **database foundations**. Dedicated permissions, APIs, screens,
  retention policies, and workflow validations have **not** been implemented.
- ATS match percentages remain the existing on-demand, advisory scoring logic;
  the new tables do not automatically record match runs or decisions.
- Nullable JD foreign keys use `ON DELETE SET NULL` so deleting a JD does not
  fail due to new foreign-key references. The new tables do not copy the full
  JD description or candidate resume content.
- Existing employee and candidate information is not bundled in this release.
  MySQL records already on your server are not included in the ZIP.
- All 243 previous `CREATE TABLE` statements are preserved byte-for-byte.

### 5. What remains unverified here

There was no live MySQL server or Docker installation in this environment. The
full Vite frontend build and browser E2E test were not run. Validate staging
before production.



---


<a id="guide-my-calendar-controls"></a>

## Source: `MY_CALENDAR_CONTROLS.md`

# SASS HRM Enterprise: My Calendar controls

This full package builds on **Notification Inbox Controls**. It does not add a database migration or change any saved event.

- My Calendar opens on the organization’s current date and the **Today** button uses the same setting as Leave Management and Team Leave & Coverage. If the company has no saved time zone, the fallback is UTC. A manually selected date stays selected when the organization date changes. **Today** resumes showing the current date.
- All-day HR dates keep their recorded calendar day, regardless of the browser’s time zone. Private event dates and start times also stay as entered. Existing personal entries store a date and a clock time, not a global timestamp.
- Month and Agenda exports are limited to the selected view’s date range. Private events and notes remain excluded by default. If you explicitly enable them in Calendar settings, private times export as entered. Export waits for current data from each source it will include, rather than exporting stale or partial data after a failed refresh.

## Staging checks

Use a disposable test account and a separate database. Do not reset the live MySQL volume.

1. Set the organization to Asia/Kolkata and the browser to America/New_York. At 2026-12-31 18:29 UTC, Calendar Today should be December 31. At 18:31 UTC, Calendar Today should be January 1 even though the New York browser is still on December 31. Compare with Request Leave and Coverage.
2. Add a test approved leave for January 1 and a private entry at 05:15 on January 1. Both should stay on January 1 in Month and Agenda. Neither date nor the entered 05:15 time should shift with the browser zone.
3. Download Month and Agenda exports. Private events and notes must be absent by default. If private export is explicitly enabled, verify the example event is included without a time conversion.
4. Fail a ranged Calendar API request on staging, change the date range, then retry. Export should not use the old range or the summary fallback.

Automated checks: run `node tests/calendar_controls_review.mjs`, `npm run build` in `web`, and `python scripts/test-consolidation.py --jobs 8`. The supplied `tests/personal_calendar_browser_smoke.py` requires a browser and a disposable instance. Automated checks for this release do not establish live browser or MySQL behavior.



---


<a id="guide-official-details-all-roles-release-guide"></a>

## Source: `OFFICIAL_DETAILS_ALL_ROLES_RELEASE_GUIDE.md`

# SASS HRM Enterprise — Official Work Details Editing (Employee, HR Sub-Admin, HR Administrator)

## Location

Go to **My profile & settings → My details → Official work details**. An **Edit official details** button is available to Employees, HR Sub-Admins, and HR Administrators.

## Role behavior

| Account tier | Edit form | Saving behavior | Approval required |
| --- | --- | --- | --- |
| Employee | Yes | Submits proposed details to HR without altering the active employee record | Yes — HR Administrator |
| HR Sub-Admin (stored role `manager`, tier `hr_subadmin`) | Yes | Submits proposed details to HR without altering the active employee record | Yes — HR Administrator |
| HR Administrator (`admin`) | Yes | Directly updates their own existing official record using the existing protected Account Administration handler | No |

Employees and HR Sub-Admins can propose changes to employee code, official name, work email, department, designation, office, work mode, and joining date. A reason (6+ characters) is required. Their current work details **remain unchanged until approval**. Roles, passwords, sign-in email, database IDs, and permissions **cannot** be changed by this form.

## HR approval workflow

1. Employee or HR Sub-Admin opens **Edit official details**, proposes an update, enters a reason, and clicks **Submit for HR approval**.
2. HR Administrator opens **People Management → Profile management → Official work-detail approval requests**.
3. Administrator reviews proposed fields and the reason, then **Approves** or **Rejects**. Rejections require a review note.
4. Approval updates the existing employee record within a single database transaction and generates audit entries. Rejections leave the record untouched. Employee request history shows the decision.
5. If the original employee details changed after submission, approval is blocked to prevent overwriting a newer authoritative record. HR can reject the stale request and ask for a new one.

Changes to work email revoke previous login sessions. The employee must log in again as appropriate. The original employee ID, account role, password, payroll data and historical records remain intact.

## Database changes

A single additive table, `official_work_detail_requests`, holds the proposed-field JSON, original snapshot for stale-change detection, reason, status, reviewing administrator, review note and timestamps. The canonical MySQL source schema now declares **270 tables / 2,226 columns**. Existing table definitions are unchanged. Installer copies and table inventory were synchronized.

For a **fresh installation**, use the updated bundled installation scripts as documented in the main project.

For an **existing production MySQL installation**, after a verified backup, apply only the additive file:

`database/25_official_work_details_all_roles_ADD_ONLY.sql`

Run this migration against the intended SASS HRM database **before** deploying the upgraded backend. Do not reset database volumes, delete existing employees or reinitialize payroll records.

## Verification

From the `server` directory run:

- `python official_work_details_all_roles_test.py`
- `python official_work_details_edit_test.py`
- `python profile_v29_test.py`
- `python accounts_v25_test.py`
- `python full_mysql_schema_test.py`
- `python mysql_feature_schema_integrity_test.py`
- `python mysql_connection_audit_test.py`

The new integration test uses **a disposable SQLite database** and checks all three roles, request approval/rejection, ownership, unauthorized access, audit history, unchanged records before approval, and stale-change conflict protection. It does **not** test production MySQL or a deployed frontend.

Run `npm ci` and `npm run build` inside `web` after installing dependencies, and test each of the three roles against a staging MySQL copy before production deployment. A local TypeScript/TSX parse passed, but the complete frontend build could not be verified in this environment because project npm dependencies were not installed.

## Backend APIs added

- `GET /api/profile/me/official-change-requests`
- `POST /api/profile/me/official-change-requests`
- `GET /api/profile/admin/official-change-requests` — Administrator only
- `POST /api/profile/admin/official-change-requests/{request_id}/decision` — Administrator only

The direct administrator edit continues using `PATCH /api/admin/accounts/{employee_id}/profile`, with its validations centralized for reuse by the approval flow.

**Deployment status:** Only the downloadable source package was updated. No change was made to the live website or production MySQL.



---


<a id="guide-official-work-detail-request-delete"></a>

## Source: `OFFICIAL_WORK_DETAIL_REQUEST_DELETE.md`

# Official work-detail approval request deletion

People Management → Profile management → Official work-detail approval requests.

HR Administrators can delete pending or rejected requests using the new Delete request button, entering a reason (5–450 characters) and confirming. The list refreshes after deletion. Approved requests cannot be deleted via this feature because they may already have changed official HRIS information. This is a logical deletion: the existing official_work_detail_requests row retains the submitted and review data, with status Deleted; the HR list excludes it, and the employee's own request history shows Deleted. An audit_events entry records the administrator, request, previous status and reason. Pending requests can be resubmitted after deletion. No employee record, salary, payroll or account is removed.

New API: DELETE /api/profile/admin/official-change-requests/{request_id}, JSON body {"reason":"Duplicate request","expected_status":"Rejected"}. HR admin only. Status checked on the server; approved/deleted or stale states return 409. Approval and deletion serialize on the request row (MySQL FOR UPDATE; SQLite BEGIN IMMEDIATE for tests). No schema changes or migration required.

Verification executed: official_work_detail_delete_test.py, official_work_details_all_roles_test.py, official_work_details_edit_test.py, profile_v29_test.py, profile_photo_v44_test.py — all passed with isolated SQLite. Modified ProfileCenter.tsx transpilation passed. Full production build, live MySQL and deployed browser behavior not tested. No live records modified. Existing deleted-employee visibility fix retained.

Deploy both updated frontend and backend using existing configuration; preserve the database and back up before deployment. Refresh browser after rollout. Run VERIFY_OFFICIAL_REQUEST_DELETE.bat for the new isolated regression.



---


<a id="guide-operational-evidence-mysql-connectivity-phase26"></a>

## Source: `OPERATIONAL_EVIDENCE_MYSQL_CONNECTIVITY_PHASE26.md`

# Phase 26 — operational evidence workflows

Based on Phase 25. Five existing MySQL tables now have explicit HR-only list/create/finalize API workflows and frontend forms:
- Asset custody acknowledgement: select an owned assigned asset, record evidence, finalize or cancel. Not an employee signature.
- Asset return confirmation: select an owned asset; confirmation requires the existing asset lifecycle Return action and a non-future actual return date plus evidence note. Does not itself change asset status.
- Expense receipt verification: select an owned expense and enter an internal receipt reference; reject with exception code. No document upload or payment approval.
- Employee exit clearance: employee-level register (schema has no exit request FK), approved/closed exit required, assigned to creating administrator, evidence required for completion. Does not close exit or revoke account.
- Transfer handover checklist: linked pending/applied department transfer, checklist reference, due date and HR verification. Does not execute transfer; rejected/cancelled transfers cannot be verified.

Three employee-scoped linked-record lookup endpoints plus 15 review endpoints. Parameterized SQL, HR authorization, employee ownership checks, duplicate pending records, locked write transactions, audit rollback, finalized record protection. Existing 40 SQL files unchanged. Existing schema must already be complete. No changes to production records.

## Source audit
380 tables; 251 with detected SQL references, 129 without (66.05%); 130 classified foundations (different metric); 699 API registrations; 75 feature contracts; 91 implemented extension tables. See docs/REMAINING_CONNECTIVITY_TABLES.csv. These are source metrics, not live certification.

## Verification
Passed: operational_evidence_test.py, financial_exit_reviews_test.py, operational_lifecycle_test.py, employee_services_v20_test.py, asset_management_test.py, expense_management_test.py, mysql_connection_audit_test.py, mysql_schema_status_test.py, mysql_sql_compat_test.py, feature_records_extended_test.py. The schema status test initially failed due to the outdated 135 count and passed after correction to 130. Other fixed audit expectations updated for new counts (not all rerun). 225 server Python files parsed, 78 non-declaration TS/TSX source files syntax-transpiled without errors, three frontend logic scripts passed. Backend tests use isolated SQLite or mocked MySQL metadata. Docker unavailable, live MySQL untested. Production frontend build attempted and failed for missing React/related dependencies; browser tests and full regressions not run.

Use VERIFY_OPERATIONAL_EVIDENCE.bat on an extracted test copy without server/.env, and TEST_OPERATIONAL_EVIDENCE_ISOLATED_MYSQL.bat for the disposable MySQL container regression. Back up existing database and keep .env and volumes. No database reset required. Run VERIFY_FRONTEND_BUILD.bat and live stack verification before deployment.



---


<a id="guide-operational-lifecycle-mysql-connectivity-phase24"></a>

## Source: `OPERATIONAL_LIFECYCLE_MYSQL_CONNECTIVITY_PHASE24.md`

# Phase 24 — Operational lifecycle and HR review connectivity
Base: Phase 23. Partial implementation, not full live connectivity certification.

## Implemented
- Employee HRIS: department transfer request and explicit application on or after the proposed date, with actual employee department update and append-only job history in the same transaction. Ordinary employees only; manager, administrator and department-head transfers are not applied through this workflow. Recheck source and destination, prevent duplicate pending requests, reject stale changes. Existing manager, salary, role, designation and location remain unchanged; review reporting lines separately.
- Job history: read-only transfer history for current employees; previous and new department, date, reason and actor.
- Employment contract versions: one open draft per employee, immutable recorded versions, cancel drafts, validate dates and nonoverlap. Record metadata only; does not generate signed documents or change employment status.
- Contract renewals: validate ownership and dates, prevent duplicate requests, approve to create next nonoverlapping draft atomically; HR separately records the signed contract. Original version unchanged.
- Attendance: remote-work review and recorded decisions; no automatic attendance or pay change.
- Leave: supporting document reference and verification decisions, no upload or document content storage; no automatic leave approval or balance change. Linked leave requests protected against physical deletion.

HR-only authorization, scoped lists, pagination, parameterized SQL, audit rollback, deleted employee exclusions and immutable finalized records. Uses existing MySQL 8.4 tables; SQLite test-only schema definitions added.

## Verification
14 targeted backend scripts passed using isolated SQLite databases, including operational lifecycle, lifecycle compliance, payroll attendance, personnel, follow-up reviews, leave categories and management, connection audit, schema status, SQL compatibility, module provisioning, feature records, extended feature records and phase 9 workflows. New regression verifies actual department update, job history, rollback on audit failure, concurrent duplicate prevention, future application guard, contract overlap and renewal draft, remote work and leave document review, authorization and deletion protection. 78 frontend TS/TSX source files transpiled successfully; three existing frontend logic tests passed. Full frontend production build and live browser behavior not verified. Docker unavailable; live MySQL test not run. Full regression suite not rerun.

## Source audit
380 schema tables, 241 with detected backend SQL references, 139 without, 81 implemented extensions, 140 foundation classification (overlaps with reference coverage), 664 registered APIs, 75 representative feature contracts. See docs/REMAINING_CONNECTIVITY_TABLES.csv. Static reference coverage is not live workflow certification. Existing SQL files unchanged.

## Deployment
Back up existing MySQL database, .env files and uploaded storage. Deploy to staging first; preserve existing data and volumes. No reset or new migration is required if the complete 380-table schema is already installed. VERIFY_OPERATIONAL_LIFECYCLE.bat runs isolated SQLite tests from a clean test copy; TEST_OPERATIONAL_LIFECYCLE_ISOLATED_MYSQL.bat runs disposable MySQL tests when Docker is installed. Run VERIFY_FRONTEND_BUILD.bat with dependencies installed. Do not delete volumes. 



---


<a id="guide-organization-controls-release"></a>

## Source: `ORGANIZATION_CONTROLS_RELEASE.md`

# SASS HRM Enterprise: company identity and office settings

Open **People Management → Organization settings**.

- **Company identity:** Refresh data keeps unsaved company details and time-zone edits. Discard restores the latest loaded values. Save validates the fields, checks whether another administrator edited the same field, and rechecks that the matching MySQL backend is active before writing. The overview shows the saved display name, not the draft. The existing HR administrator access and audit trail are unchanged.
- **Office locations:** Search by code, name, city, country, address or time zone. Filter active and inactive offices without changing records. A new office starts with the saved company country and time zone. On an existing office, **Use company time zone** copies the saved company time zone into that office's draft, without affecting any other location. The time-zone picker still supports the full bundled IANA list.
- **Loading and updates:** Company identity, office list, readiness, and preferences load separately. A failed office load disables office actions until a refresh succeeds. Existing linked-record checks still protect office renames, deactivation and deletion.

This source release continues from the Module Controls ZIP; no new database migration or API route is required. Nothing was installed on the running HRM instance. Back up MySQL and test against a separate staging database before installing. Do not delete existing volumes, and do not downgrade a database where Employee Documents Delete was used against that same data.

For source and isolated tests run `CHECK_FULL_SYSTEM_AUDIT.bat`. For frontend checks run `npm run build` from `web` after installing the locked dependencies, and `node tests/module_settings_review.mjs` from the project root.



---


<a id="guide-our-organization-upgrade-guide"></a>

## Source: `OUR_ORGANIZATION_UPGRADE_GUIDE.md`

# Our Organization — CRUD and Settings Upgrade

SASS HRM — SASS INNOVATIONS ENTERPRISE
Release: 2026-11-23. Base: 266-table MySQL application.

## Changes

Open **People Management → Organization** (`/people/organization`).

* **Departments:** create, edit name/location/head, delete after a typed confirmation and a written reason. A department cannot be renamed or deleted while employees, recruitment job postings or JD-library records refer to its name. Database foreign-key constraints also prevent deleting departments referenced by operational records (for example transfer requests or leave blackout periods). Reassign linked records first; the app does **not** silently move staff or rewrite existing job records.
* **Holidays:** create, edit name/date/location, delete with reason and confirmation; optionally include previous holidays in the list. Current schema permits only one holiday record per date.
* **Announcements:** publish, edit title/body, permanently delete with reason and confirmation; published notices remain visible to employees and appear in the existing dashboard data feed. The current listing reads the most recent 100 announcements.
* **Settings:** an inline admin-only preferences editor (currency, date format, week start, fiscal year start, workday hours) reuses `/api/admin/organization/settings`. The Offices & company profile button opens existing `Organization settings`, where administrators manage company identity and office locations.
* **Access controls:** only `admin` may create, edit, delete or update preferences. Employees and managers can read the organization listings. Each mutation writes to `audit_events`.

## Database and deployment

The feature reuses `departments`, `holidays`, `announcements`, `organization_preferences`, `organization_offices`, `employees`, `jobs`, `recruitment_job_descriptions` and `audit_events`. **No new tables or migrations** are needed if your existing database has all 266 previous tables and their migrations.

1. Back up the current MySQL server/database. **Do not reset the MySQL volume.**
2. Deploy the updated backend (new PUT/DELETE routes under `/api/organization/`) and rebuild/redeploy the updated frontend (new `OrganizationWorkspace` component).
3. Ensure your Railway environment has the existing MySQL connection, JWT secret and CORS configuration; keep your Vercel API URL configured as before.
4. Sign in as HR administrator, visit the Organization page and verify create/edit/delete and Settings. Sign in as an employee to verify that write controls are hidden and endpoints respond 403.
5. Review the audit trail and test on a staging MySQL database with a realistic company before production.

Run `CHECK_OUR_ORGANIZATION.bat` for isolated, temporary SQLite integration tests. It does **not** upgrade production MySQL and does not contain sample personnel records for import.

## Current limitations

* The UI exposes individual-record deletion, **not** a dangerous bulk-delete-all action.
* Department record renames are intentionally blocked for linked staff and recruitment records; data migration must be planned separately.
* Existing MySQL schema allows one holiday per calendar day. Supporting multiple location-specific holidays for one day requires an additional schema change.
* A full Vite production build and real Railway/Vercel browser tests were not run in this offline environment. No live production records were changed.



---


<a id="guide-payroll-attendance-mysql-connectivity-phase22"></a>

## Source: `PAYROLL_ATTENDANCE_MYSQL_CONNECTIVITY_PHASE22.md`

# Phase 22 — Payroll and attendance review connectivity
Base: SASS_HRM_ENTERPRISE_MYSQL_CONNECTIVITY_PHASE_21.zip. This is a partial integration release, not full connectivity certification.

## Added workflows
- Time & attendance: HR overtime review requests, work date, requested minutes, reason, approve/reject/cancel, review note and reviewer/time. One pending request per employee/day. Approval is a review decision only; it does not create attendance entries, overtime pay or payroll adjustments.
- Attendance corrections: HR missing-punch cases for an employee and work date, check-in/check-out, explanation, existing attendance link when available, resolve/dismiss. A case may only be resolved if the canonical attendance entry now contains the missing punch. Correct attendance separately through the existing corrections or manual-entry flow. This register never writes attendance.
- Payroll workbench: tax-document check register, tax year and category, verify/reject/cancel, evidence reference required on verification. Reference only; no tax document upload or statutory tax rule change.
- Payroll workbench: manual PF eligibility review by effective date, reviewer decision and reference. Manual ESI eligibility review by contribution month, gross wages (INR, up to two decimal places), reviewer decision and evidence reference. No statutory eligibility or rate is calculated automatically; no payroll deductions, salary packages or published payslips change. HR must independently verify applicable rules.
- Five tables already present in the canonical schema; 15 explicit GET/POST/PUT operations. HR-only permissions, employee-scoped search/list, pagination, input validation, duplicate pending/open prevention using employee locks, finalized record protection, transaction rollback and audit records. Current employee lists exclude permanently deleted accounts. Historical rows remain in the database. No automatic downstream employment, payment or attendance changes, no generic database editor.

## Verification
13 targeted backend scripts passed on isolated SQLite databases: payroll_attendance_reviews_test, followup_review_workflows_test, personnel_review_workflows_test, biometric_attendance_test, payroll_esi_review_test, payroll_workbench_controls_test, mysql_connection_audit_test, mysql_schema_status_test, mysql_sql_compat_test, module_mysql_provisioning_test, feature_records_test, feature_records_extended_test, phase9_workflow_test. New test covers HR access, cross-employee IDs, concurrent duplicate creation, missing-punch validation, amount/date validation, finalization, audit rollback and deleted-employee protection. The missing-punch correction was simulated using a canonical attendance row in the isolated fixture; live browser flow was not tested. 217 server Python files parsed; 79 TS/TSX source files passed syntax checks; three existing frontend logic tests passed (not browser tests of new forms). Full backend suite not rerun; other tests with stale audit-count expectations were updated but not rerun in this release. Production frontend build blocked by missing React/Vite dependencies. Disposable MySQL launcher attempted; Docker unavailable. Live MySQL and deployed browser behavior remain unverified.

## Source-only audit
380 schema tables unchanged, 228 with detected backend SQL references (was 223), 152 without detected references (was 157), 153 foundation classification (overlaps reference coverage), 68 implemented extensions (was 63), 626 API registrations (was 611), 75 representative feature routes. All SQL files remain unchanged. See docs/REMAINING_CONNECTIVITY_TABLES.csv for remaining review list. Source references do not certify end-to-end workflows or live database connections.

## Deployment
Back up MySQL, configuration and uploads. Preserve existing .env and server/.env, MySQL volumes, and deployed file storage. Deploy frontend and backend together; no reset or new migration if all existing schema tables are installed. Use VERIFY_PAYROLL_ATTENDANCE_REVIEWS.bat in a clean extracted test copy without server/.env. With Docker available run TEST_PAYROLL_ATTENDANCE_ISOLATED_MYSQL.bat, and with frontend dependencies installed run VERIFY_FRONTEND_BUILD.bat. Validate in staging before production. Do not remove MySQL volumes.



---


<a id="guide-payroll-branding-and-corrections-guide"></a>

## Source: `PAYROLL_BRANDING_AND_CORRECTIONS_GUIDE.md`

# Advanced Payroll & Payslip Management — editable logo and salary controls

## How to use
Open Payroll processing workbench with an HR administrator account. The new **Advanced Payroll & Payslip Management · Logo settings** card appears above the archive.

1. Choose a PNG or JPEG (maximum 2 MB, 16–4096 pixels per side, maximum 8 million pixels). Review the selected image, then Upload & save logo or Save replacement logo. The server checks the actual image, strips metadata, fits within 1024 × 1024 pixels, flattens transparency to white, and saves a PNG (up to 1 MB). The original bundled SASS logo is unmodified.
2. Delete logo removes the active custom image (or suppresses the original logo) from future exports. To use a different logo, upload and save the desired image. The restore-original button has been removed from the workbench; the existing default branding and legacy API behavior are unchanged. Refresh settings after a conflicting edit.
3. Monthly PDF, monthly editable DOCX, annual PDF, annual DOCX and all corresponding bulk ZIP downloads use the active logo at generation time. The proportions are preserved. Existing files already downloaded do not change. Published employee salary snapshots and their saved company name/address are not changed by logo operations.
4. The salary package table now has an explicit Edit button. Select an employee in a draft run and click Edit individual payslip to change earnings, deductions, paid days, LOP and pay date. Add or remove custom components. Click Save individual correction with a reason. To undo a saved correction, reopen its editor and click Delete manual correction. A reason and confirmation are required. The original draft is restored, not removed; other employees' corrections are untouched. If source amounts changed, recalculate first. In manual-only runs, undoing a correction restores the requirement to enter verified amounts before review. Published pay runs remain immutable, and reviewed runs must be reopened before draft edits. Existing salary package, adjustment and unpublished run deletion safeguards are preserved. There is no destructive deletion or amendment of published payslips.

## Data and permissions
The branding record uses the existing `compensation_workflow_settings` table, with row ID 2 reserved for this feature. Row ID 1 remains reserved for compensation workflow guidance; neither workflow overwrites the other's data. The settings JSON stores the mode (default/custom/none), normalized PNG bytes encoded as base64, and optimistic revision token; updated_at and updated_by use the existing columns. Removal replaces custom bytes with null in the active record, but backups may retain historical bytes. The application audit records the administrator and action, not image contents. No new tables or SQL changes are needed. Do not reset the existing MySQL volume.

Endpoints (HR admin only): GET/PUT/DELETE `/api/payroll-v2/branding`; DELETE `/api/payroll-v2/runs/{run_id}/employees/{employee_id}/correction`. Changes require the latest revision or correction token. The default logo is the exact bundled `server/payslip_brand.png` supplied previously.

## Deployment and verification
Back up your existing database and retain your existing configuration. Rebuild and start using `START_DOCKER_FULL.bat` with the normal deployment procedure. Verify in staging first. Run `VERIFY_PAYROLL_DOCUMENTS.bat` in a clean test copy (no deployment .env). The new logo functionality is included in that isolated regression script. See `verification_payroll_branding/` for the seven current test logs. Prior verification directories are historical results, not reruns for this release.

Current test results: seven targeted Python scripts passed, including actual PDF/Word export checks (pixel comparison in PDF, image bytes in DOCX), monthly and annual ZIP content checks, PNG/JPEG validation, removal/restoration, concurrent replacement conflict, HR-only authorization, unchanged compensation guidance, immutable published pay, individual draft correction deletion and audit checks. 74 TypeScript source files passed syntax transpilation, 566 unique API registrations were inventoried, and 380-table schema parity passed. Live MySQL, full frontend build and live browser testing were not performed. No production salary records were accessed or changed.



---


<a id="guide-payroll-connected-workflow-audit"></a>

## Source: `PAYROLL_CONNECTED_WORKFLOW_AUDIT.md`

# Payroll workbench connectivity audit and upgrade

Baseline: SASS_HRM_ENTERPRISE_PAYROLL_LOGO_SETTINGS_UPDATED.zip. All changes are source-only; no production database accessed.

| Section | API and data path | Result |
|---|---|---|
| Salary structures (HR restricted) | GET/PUT/DELETE /api/payroll-v2/salary-packages; employees, salary_packages | Existing authorization/version checks retained; active non-deleted roster selection now matches snapshot eligibility. |
| Configured salary packages | GET /api/payroll-v2/salary-packages; salary_packages joined to employees | Active status returned; only eligible employees can edit; historical snapshots retained. |
| Monthly adjustments & attendance corrections | GET/PUT/DELETE /api/payroll-v2/adjustments; pay_adjustments_v2; preflight review evidence from attendance, attendance_corrections, leave_requests, timesheet_entries, expenses, expense_claim_details | Employee/month-specific records and review context shown; inactive/deleted employees and manual-only existing runs cannot receive new estimate adjustments. |
| Create monthly payroll snapshot | GET /api/payroll-v2/preflight; POST /api/payroll-v2/runs; pay_runs_v2, pay_items_v2, payroll_run_events_v2 | Preview validation, recalculation, review and publication preserved; deleted employees excluded. Saved salary/adjustment writes refresh the selected unpublished run so stale flags and review checklist update. |
| Payroll preparation controls | Same month-specific preflight API; source tables above and compensation_workflow_settings | Counts for active employees in selected month; roster includes missing packages and direct Salary/Adjustment controls; configured cutoff shown as guidance. Old organization-wide checklist clearly labelled separately. |
| Monthly & yearly payslip archive | /api/payroll-v2/payslip-employees, /payslip-archive, /payslip-archive-status/{employee_id}, PDF/DOCX/bundle endpoints; pay_runs_v2, pay_items_v2, employees, compensation_workflow_settings | Archive status includes run_id; workbench archive opens associated payroll run. Existing private PDF/DOCX and ZIP exports, logo upload/replace/delete and published-only protection retained. |

## Boundaries
- Source review counts are advisory and live at query time, not frozen payroll evidence. Attendance records are not necessarily payable workdays; no records is not evidence of absence. Leave counts represent overlapping requests, not leave days; expense date uses actual detail date when available, otherwise submission date. Approved expenses are not automatically added to payroll, because doing so could duplicate prior reimbursements. HR must reconcile and save the actual amounts. No automatic salary deductions based on pending requests or missing attendance.
- Automated reference calculations limited to Apr 2026–Mar 2027; manual verified draft workflow outside this period. Published records remain immutable; post-publication amendments are not implemented. Previous version/token compatibility remains unchanged. Current active roster is not an effective-dated historical employment roster. No payments, legal tax certification or external payroll service integration.
- All seven targeted backend scripts passed using isolated SQLite (including a corrective retest after expanding the fixture from three to four employee records); the two existing frontend logic scripts passed; all 76 TS/TSX files transpiled without syntax errors. Full production frontend build, live MySQL transactions/concurrency, full repository regression suite and deployed browser workflows were not run. No Docker/MySQL executables or installed frontend dependencies were available. See verification_payroll_connected/ for logs.
- All SQL files preserved byte-for-byte. No migrations or reset required. Back up and deploy to staging first using the existing configuration; rebuild both frontend and backend with START_DOCKER_FULL.bat; verify selected-month data, HR-only controls, draft review and published documents in staging.



---


<a id="guide-payroll-monthly-yearly-documents-guide"></a>

## Source: `PAYROLL_MONTHLY_YEARLY_DOCUMENTS_GUIDE.md`

# SASS HRM — monthly payroll and individual salary documents

This update builds on Phase 19 and preserves all 380 existing MySQL table definitions. It uses existing `salary_packages`, `pay_adjustments_v2`, `pay_runs_v2`, `pay_items_v2`, and `payroll_run_events_v2` tables. No new schema is needed for this release. No actual employee salary data or reference employee PDF is bundled. Only the company logo and header address were reused from the supplied reference. Company name comes from Company Setup; address is configurable via `PAYSLIP_COMPANY_ADDRESS` in server/.env. New publications store the company header in their snapshots; older publications use current branding if no historical header was saved.

## Payroll workbench
1. Configure salary packages for every employee who is to receive payroll. Enter exact monthly adjustments where applicable. The Create draft screen defaults to requiring packages for all active accounts; only uncheck if finance explicitly verifies the intended exclusions.
2. Select a month and click Create draft. The system saves a separate salary snapshot for each configured active employee. Automatic tax estimates are limited to April 2026–March 2027, the existing reviewed reference ruleset, not a production statutory calculator. For other months select Manual-only payroll; current salary package amounts are starting placeholders and each employee needs an explicit correction with verified amounts before review. Do not treat placeholders as salary payments.
3. Inspect run → Individual employee payslip management → select employee → Edit individual payslip. Enter exact earned basic, HRA, special allowance, additional earnings/deductions, reimbursement, employee and employer PF/ESI, PT, TDS, paid days, LOP days, optional confirmed pay date, and a correction reason. Net is calculated from entered components. Amounts cannot be negative; deductions cannot exceed payable earnings. Save each correction. If a run is Reviewed, reopen before editing. Recalculate draft replaces all draft items, including manual edits; edit history remains in run events while the run exists. Published runs are immutable; post-publication replacement/amendment workflow is not implemented. Use a separate finance correction process rather than changing published records.
4. Complete the HR review checklist, then publish after finance has validated the rule set and configured `PAYROLL_PUBLICATION_ENABLED=1` in server/.env. Retain dual approval (`PAYROLL_DUAL_APPROVAL_ENABLED=1`); a second HR administrator publishes. No bank payments or statutory filings are initiated.
5. Once published, all employee statements are immediately available as individually generated PDF and editable Word DOCX exports. In the inspected published run, select an employee to download, or choose the all-employee ZIP (one PDF and one DOCX per employee). Documents are generated on demand from stored snapshots, not pre-rendered BLOBs. Pay period and confirmed pay date are separate; an absent pay date is labeled Not recorded. The source PDF filename and printed period disagree, so no source salary, date or employee record was imported.
6. The Monthly & yearly payslip archive is available in Payroll workbench and Payslip archive. HR may select any employee with published workbench records; employees/managers may only access their own. Select a calendar year to download the annual salary statement in either format; the annual totals sum published months only and identify missing months. HR can download all employee annual statements as ZIP. Bulk downloads support 500 employees per export; larger populations require individual downloads. Annual statements are not Form 16. Legacy historical payslips remain in their existing list and are not automatically converted to workbench snapshots.

## Monthly scheduled draft creation (optional)
From a clean deployed Docker project folder, run readiness only:

```
GENERATE_MONTHLY_PAYROLL_DOCKER.bat --admin-code YOUR_HR_ADMIN_CODE
```

To create the current month draft once:

```
GENERATE_MONTHLY_PAYROLL_DOCKER.bat --admin-code YOUR_HR_ADMIN_CODE --run
```

Use `--month YYYY-MM` to choose a specific month; use `--manual-only` to create manual-entry placeholders for periods outside the automated ruleset. Non-Docker deployments with the backend dependencies and configuration can use `GENERATE_MONTHLY_PAYROLL.bat` with the same arguments. The local command uses an active administrator code and requires trusted server/OS access; it is not a publicly exposed API. Create a Windows Task Scheduler job on your trusted payroll server that runs this command monthly on the chosen payroll date, with the project directory as Start in. The scheduler is NOT installed by this package. A successful run creates drafts only; finance review and publication are always required. Existing months are skipped without rewriting records. Missing active employee salary packages block scheduled generation. Set a schedule appropriate to your payroll closing date. Automatic estimates beyond March 2027 remain unsupported; use a reviewed updated tax engine or `--manual-only`.

## Deployment and verification
- Back up existing MySQL data with `BACKUP_MYSQL.bat`. Preserve existing `.env` configuration and the MySQL Docker volume. Install the new reportlab and python-docx backend dependencies by rebuilding the stack with `START_DOCKER_FULL.bat` (or pip install -r server/requirements.txt for a local non-Docker installation).
- In a clean test-only copy without server/.env, run `VERIFY_PAYROLL_DOCUMENTS.bat`. To run the complete isolated regression suite, run `python scripts/run-payroll-release-regression.py`. Never execute isolated tests against live production records.
- See `verification_payroll_documents/` for new test logs. Phase 19 logs are historical. This release's 11 targeted scripts passed in isolation; 74 frontend TS/TSX syntax files passed; 380-table schema and representative feature routes passed. Sample monthly and annual PDF/DOCX documents were rendered and visually inspected. No live MySQL, Docker, complete frontend production build, browser workflows, scheduled execution or complete backend regression suite was verified in this environment. External AI/SMTP/hardware were not changed or tested.
- Exports contain confidential salary information. Limit access to authorized HR accounts and employee self-service, and store downloaded documents securely. PDF and Word files are not proof of bank payment or statutory compliance. Word documents are editable outside the HRM; editing an exported file does not update MySQL.



---


<a id="guide-payroll-snapshot-archive-upgrade"></a>

## Source: `PAYROLL_SNAPSHOT_ARCHIVE_UPGRADE.md`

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



---


<a id="guide-payroll-workbench-adjustment-safety"></a>

## Source: `PAYROLL_WORKBENCH_ADJUSTMENT_SAFETY.md`

# Payroll workbench – monthly adjustment safety

Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_READINESS_UPGRADE.zip.

- Selecting another employee or month loads the corresponding existing adjustment, or a clean form with calendar-correct day counts. No previous employee's amounts/notes carry over. Unsaved edits are discarded on a selection change (shown in the form). Added month selection, adjustment search and reload button. The month selector is synchronized with payroll generation. After saving, the adjustment selection clears to avoid repeated or stale edits.
- Updated client includes `expected_updated_at` on saves (empty string means no existing record). The API rejects stale versions with HTTP 409, and uses SQLite write locking / MySQL row locking reads for the run, salary package and adjustment. Older API clients can omit the token for backward compatibility. MySQL concurrency remains untested; this is not a comprehensive transaction-race certification.
- Adjustment form is for the existing estimate period (Apr 2026–Mar 2027). Manual-only runs require editing each draft payslip with verified figures instead. Published and reviewed adjustment editing remains locked. Existing delete confirmation and draft recalculation controls retained. No post-publication amendment support.
- Payslip archive, uploaded branding, monthly/yearly PDF and DOCX exports and all prior features retained. No SQL migration or changes to production data.

## Verification
Four isolated SQLite payroll regressions passed (workbench controls, deletion, ESI review and documents), including stale adjustment create/update conflicts and role restrictions. Two frontend logic test scripts passed (adjustment isolation and archive). TypeScript syntax transpilation and ZIP/SQL integrity checks recorded in `verification_payroll_adjustment_safety/`. No live MySQL, full frontend production build, browser interaction or full regression suite run in this release.

## Deploy
Back up production data, preserve existing environment settings, extract to staging and rebuild with START_DOCKER_FULL.bat. Test employee/month switches, adjustment saves, conflict responses, review/publication and document downloads before promotion. Do not reset the existing MySQL volume.



---


<a id="guide-payroll-workbench-fix-report"></a>

## Source: `PAYROLL_WORKBENCH_FIX_REPORT.md`

# Payroll Processing Workbench – reliability release

Baseline: SASS_HRM_ENTERPRISE_PAYSLIP_DOWNLOAD_FIX.zip. All previous application modules and database schema files are retained. No production database was accessed.

## Changes
- Monthly & yearly archive: refresh in place after successful workbench reloads and individual draft corrections, even when the run status is unchanged. Selected archive employee/year/month remain intact. Open payroll run carries the archive employee into the run editor. The seven-column table stays unchanged.
- HR annual preview summary includes the saved draft/reviewed and published months, deduplicated by month and calculated in cents; unverified manual placeholders are identified separately. Official published-only totals and downloads remain separate.
- Individual payslip management: download HR-only draft/reviewed PDF and Word previews directly from the selected run; official documents remain published-only. Preserve selected employee after a correction; prevent a late correction callback from jumping to a different run. Existing logo upload/replace/delete remains; no restore-original button was added.
- Run recalculation, reopen and deletion: updated client supplies the snapshot review token, validated against locked current rows before writes. Legacy API calls without a token remain compatible. Recalculation still intentionally discards manual corrections, after explicit confirmation.
- HR CSV export includes reimbursements, total earnings and total deductions, so net pay reconciles. Personal and HR CSV responses use no-store and nosniff headers. Browser CSV download retains the object URL long enough to initiate the download.
- Reviewed run: show publication blockers for disabled server configuration, independent approval and changed salary inputs. Do not bypass any finance or authorization checks.

## Verify and install
1. Back up existing database (BACKUP_MYSQL.bat); use a separate staging copy and preserve environment configuration.
2. Rebuild frontend/backend using existing deployment procedure (START_DOCKER_FULL.bat for the Docker configuration). If running development servers separately, restart both and hard-refresh the browser.
3. In Payroll workbench select employee/year/month; check the saved salary package and adjustment; open or generate the monthly snapshot. Use HR preview PDF/Word before publishing. If no saved snapshot exists, there is no valid document to download. If pay date is unset, enter the actual date in the individual draft correction editor.
4. Review checklist and publication require qualified finance review, PAYROLL_PUBLICATION_ENABLED=1 after verification, and a second authorized HR administrator when dual approval is enabled. Do not disable controls merely to expose a document; HR previews are available before publication.
5. Run the existing payroll document and backend regression launchers on clean staging test data. Do not reset or delete the existing MySQL volume.

## Limitations
- Targeted tests use isolated SQLite, not real MySQL. No concurrent MySQL, complete browser, or full production frontend build certification. Offline npm install fails because Vite 5.4.21 is not cached. The entire repository regression suite was not run.
- No new post-publication correction workflow, automated attendance deductions, automatic payment or statutory filing. Existing tax rules and salary packages still require qualified finance verification.
- Company-wide ZIP exports remain published-only; employee official documents are published-only. HR previews are explicitly unofficial. Existing 380 table definitions and all 40 SQL files retained.
- See verification_payroll_workbench_fix/ for actual current-run logs; older logs are historical evidence, not current verification.



---


<a id="guide-payroll-workbench-layout-upgrade"></a>

## Source: `PAYROLL_WORKBENCH_LAYOUT_UPGRADE.md`

# Payroll Processing Workbench — layout and usability upgrade

Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_ROSTER_ROUNDING_FIX.zip.

## Changes
- Scoped white/blue payroll styling; responsive cards, metrics, form controls, wrapping action rows, checkbox alignment, logo preview and file-picker containment.
- Quick links to all eight sections: preparation, salary structures, configured packages, monthly adjustments, monthly snapshots, review/publish, archive and logo settings. Payroll processing precedes archive/branding. Clicking a salary or adjustment edit scrolls to its form. Opening a run (including archive links) scrolls to a dedicated review area with a loading/empty state.
- Preserve exactly seven archive columns. Right-align financial amounts; compact status and download controls; contain horizontal scrolling inside tables, with keyboard-accessible scroll areas. Retain existing draft/reviewed HR preview downloads, published employee downloads and annual/bulk published exports.
- Independent payroll list requests: a failed salary package, employee, run or adjustment read no longer discards successful responses from other endpoints; error reports name failed reads. Previous data is retained if its refresh fails. Server authorization, existing snapshot version guards and payroll policies are unchanged.
- No restore-original-logo button added. No changes to document generators or salary amounts. No schema changes. No production database access.

## Verification on this release
- Eight targeted backend scripts (SQLite synthetic fixtures): all passed; logs in verification_payroll_layout/. Backend code unchanged from baseline. No full repository suite run.
- Two frontend logic scripts: passed. 76 TS/TSX source files transpiled with no syntax diagnostics (not full typecheck).
- Chromium CSS regression at 360, 768, 1024 and 1440 px: passed using a synthetic structural HTML fixture and project CSS, not the live React application. Checks cover exact headers, no outer horizontal overflow, table scrolling and section anchors. See scripts/check-payroll-layout.py. Requires Python Playwright and Chromium.
- Full frontend build blocked: npm ci --offline failed ENOTCACHED for Vite 5.4.21. Live React/browser interactions and actual MySQL transactions not verified. All 40 SQL files byte-identical to baseline.

## Deployment
Back up the existing MySQL database first. Extract separately; preserve deployment configuration and MySQL volume. Install dependencies/build using the normal deployment workflow, restart backend/frontend, then hard-refresh. Check salary edits, draft generation, review, official PDF/DOCX and HR previews in staging. Use the quick links or table actions to navigate. No migration needed.



---


<a id="guide-payroll-workbench-package-safety"></a>

## Source: `PAYROLL_WORKBENCH_PACKAGE_SAFETY.md`

# Payroll Workbench: salary package conflict protection

Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_ADJUSTMENT_SAFETY.zip.

- Salary package save now locks the employee and package and checks expected_updated_at when supplied. Empty version means create only; nonempty means edit the specific version. The updated workbench sends it on every save and updates its token after success. Reload saved salary package refreshes the form and discards unsaved changes.
- Salary package and adjustment deletes from the workbench send the displayed version and reject stale records. Adjustment deletion locks the pay run first, then the salary package and adjustment, and refuses reviewed/published periods. Historical pay items are not removed by these operations.
- Existing integrations that omit the optional version field remain backward compatible; conflict protection is not mandatory for those clients.
- Existing schema, monthly/yearly archives, company branding and PDF/DOCX generators retained. No migration required. This release does not implement post-publication amendments or statutory payroll payments.

Verification: five isolated SQLite payroll backend tests, two frontend logic scripts and TypeScript syntax transpilation. See verification_payroll_package_safety/. Live MySQL, full browser/build, and full backend suite not run. The new concurrency test exercises SQLite, not MySQL. Docker unavailable in this environment.

To test, use a clean staging copy without server/.env. Run `python payroll_package_version_test.py` from server/ or VERIFY_PAYROLL_PACKAGE_SAFETY.bat from the root. Preserve existing deployment configuration and MySQL volumes when upgrading; back up first and rebuild with START_DOCKER_FULL.bat after staging tests.



---


<a id="guide-payroll-workbench-readiness-upgrade"></a>

## Source: `PAYROLL_WORKBENCH_READINESS_UPGRADE.md`

# Payroll Processing Workbench – readiness and review upgrade

Based on SASS_HRM_ENTERPRISE_PAYSLIP_ARCHIVE_STATUS_UPGRADE.zip.

## Changes
- Readiness API accepts `manual_only` and `require_all`. Manual-only previews can use years 1900–9999; reference estimates retain April 2026–March 2027. Missing salary packages block readiness when require-all is selected. Manual preview totals are placeholders, not verified net amounts.
- Workbench requests the matching readiness mode and blocks draft creation until readiness passes. Stale readiness responses are ignored.
- Switching payroll runs clears previous review checks and notes. Stale run-detail responses are ignored. The updated UI sends a snapshot review token, which is checked against the current snapshot and run status before review/publication; stale tokens return HTTP 409. Older API clients may omit the token for compatibility.
- Salary-package search, payroll-run status filters, and pending manual employee verification count. The review button remains disabled while verified manual amounts are missing. Initial adjustment day fields reflect the current calendar month.
- Existing archive, logo management, document downloads and manual draft corrections retained. No new schema or migration. No post-publication amendment feature.

## Verification
Four isolated SQLite backend tests passed: payroll_workbench_controls_test.py, payroll_documents_test.py, payroll_delete_test.py, payroll_esi_review_test.py. Archive view logic tests passed. Syntax-only TypeScript transpilation: 75 files, zero errors. Logs: verification_payroll_workbench_next/. Live MySQL, concurrent MySQL behavior, browser operation, full production frontend build and complete backend regression suite not verified. Existing automatic tax-estimate period and publication/dual-approval configuration safeguards unchanged.

## Deployment
Back up the existing database and retain deployment configuration. Test in staging, rebuild the frontend/backend using START_DOCKER_FULL.bat, then verify payroll creation, correction, review and document downloads. Do not delete the MySQL volume. No SQL changes are required.



---


<a id="guide-payroll-workbench-recalculation-safety"></a>

## Source: `PAYROLL_WORKBENCH_RECALCULATION_SAFETY.md`

# Payroll workbench — correction-preserving recalculation

Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_LAYOUT_FIX.zip.

## What changed
- Recalculation previously deleted and recreated every pay item, discarding all manual corrections. Unchanged source snapshots now retain their complete corrected record, including the pay date, earnings, deductions, manual verification and reason. Existing included employees retain pay-item IDs. New employees receive new items; removed employees are deleted from the draft only.
- When a corrected employee's underlying salary/adjustments differ, or that employee is no longer included, the HR run details show the affected employee(s). Default recalculation rejects those conflicts without modifying any items. Explicitly typing `DISCARD CORRECTIONS` in the new client permits those specific corrections to be discarded, after validating both the current review token and a token binding the calculated inputs and saved records. The affected employees must be rechecked before review. Previously published runs remain immutable. No automatic reconciliation of changed manual values is attempted.
- HR run history records the counts and affected IDs; prior correction audit records remain. No new amounts are put in the general audit log. Manual-only verified entries survive recalculation when their source remains unchanged.
- Run details and history load independently; a history request failure does not hide the salary records or payslip controls. Reload payroll run is available; old overlapping list reads are ignored. Existing archive layout, logo management, and PDF/DOCX endpoints are unchanged.

## Verification for this release
- Nine targeted isolated SQLite backend scripts passed, including new correction-preservation, changed/removed employee, stale token, authorization, audit and manual-only tests. Existing salary item IDs and unaffected correction JSON are asserted in the new test. Two existing frontend logic scripts passed; all 76 source TS/TSX files passed syntax transpilation. Four viewport Chromium CSS fixture checks passed (360/768/1024/1440); not a deployed React browser test. Logs in verification_payroll_recalculation/.
- Full frontend build blocked by offline npm cache missing Vite 5.4.21. No Docker or MySQL executable available; live MySQL/concurrent transactions and complete browser interactions not verified. Full repository regression not rerun. New frontend confirmation behavior inspected and syntax-checked, not end-to-end browser tested.
- No schema migration, no changes to 40 existing SQL files, no changes to production salary records. Existing post-publication amendment and automatic attendance deduction gaps remain.

## Deploy and verify
Back up MySQL and extract into a separate directory. Preserve your deployment configuration and existing volume. Do not reset MySQL. Run VERIFY_PAYROLL_RECALCULATION.bat in a clean test copy (without server/.env) with backend dependencies installed. Rebuild using START_DOCKER_FULL.bat (or restart both backend and frontend in local development); hard refresh the browser. Inspect a draft run, reload it and review the new Recalculation impact panel. Verify with synthetic payroll data in staging before production.



---


<a id="guide-payroll-workbench-roster-rounding-fix"></a>

## Source: `PAYROLL_WORKBENCH_ROSTER_ROUNDING_FIX.md`

# Payroll workbench – full-roster and rounding safeguards
Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_FULL_FIX.zip.

## Changes
- New runs created with Require salary packages for all active employees retain that selection in their existing creation audit event. No new tables or migrations. Recalculation, review and publication recheck the active non-deleted roster for missing packages. The workbench displays the blocker and disables recalculation/review until salary packages are configured. Existing runs without a recorded requirement retain their earlier partial-roster behavior; no retroactive policy is inferred.
- Estimated salary calculation rounds displayed earnings and deductions to the paise before summing. Gross earnings, reimbursements, employee deductions, net pay and employer cost reconcile from these rounded values. Previously published snapshots are not rewritten. Existing unpublished runs whose calculated amounts differ under the new rounding rule may require explicit recalculation and re-entry of manual corrections; review the current draft before doing so.
- Existing seven-column archive, HR-only draft PDF/DOCX previews, employee-specific official published downloads, annual documents, branding upload/replace/delete and prior edit safeguards are retained. The removed Restore original SASS logo button remains removed.

## Verification in this release
- Eight targeted payroll/compensation scripts passed; country tax calculator script also passed (nine backend scripts total). New isolated test covers 36 fractional calculation combinations, full-roster changes during Draft and Reviewed, no destructive change on a blocked recalculation, partial roster compatibility, permissions and published archive access.
- Both frontend logic scripts passed; 76 TypeScript source files transpiled with zero syntax errors. This is not a full build or browser interaction test.
- No live MySQL, concurrent MySQL, full backend regression suite or deployed browser test. Docker/MySQL executables unavailable in this environment; no production data accessed. Prior release documented missing Vite dependencies. No change to statutory rules, automatic deductions, post-publication amendments, payments or external filing.
- New logs: verification_payroll_roster_rounding/. Other logs refer to previous releases.

## Install
Back up existing database, extract in a separate staging copy, preserve existing environment settings and MySQL volume. Restart both backend and frontend (START_DOCKER_FULL.bat for Docker). Hard refresh with Ctrl+Shift+R. Test a saved draft, adjust the employee record if needed, and verify the seven archive columns and PDF/Word downloads before deploying. Never reset the MySQL volume. Review recalculations before discarding any saved manual corrections. Existing publication controls stay enabled/disabled according to your existing deployment configuration.



---


<a id="guide-payroll-workbench-upgrade-guide"></a>

## Source: `PAYROLL_WORKBENCH_UPGRADE_GUIDE.md`

# SASS HRM Enterprise — Payroll Processing Workbench Update

## Scope and safety

This release preserves the existing India-only payroll *estimation* rules for April 2026–March 2027, salary packages, PF/ESI/TDS reference estimates, payroll deletion protections, monthly adjustments, reviewed/published payslips, and country tax **reference** calculator. It does not transfer money, submit government returns, create a bank file, or claim statutory payroll compliance.

### New workbench capabilities

1. **Payroll readiness and exception preview:** authenticated HR admins can preview the month's configured salary packages, excluded active employees, entered adjustments, simulated pay totals and ESI/TDS flags before creating a run. Available via `GET /api/payroll-v2/preflight?month=YYYY-MM`.
2. **Edit monthly adjustments during Draft:** edit or remove bonus, reimbursements, payable days, attendance proration, deductions and TDS overrides while the run is Draft. Reviewed and Published runs remain locked.
3. **Manual draft recalculation:** after a change, press **Recalculate draft** and provide a reason plus `RECALCULATE` confirmation. Replaces only draft line items and retains salary/adjustment records. API `POST /api/payroll-v2/runs/{id}/recalculate`.
4. **Out-of-date snapshot protection:** a Draft or Reviewed run is considered out of date if employee salary packages or adjustments differ from its snapshot. Review and publication are blocked until correction and recalculation. Published runs are immutable.
5. **Review and approvals:** the workbench requires three explicit review attestations and an HR review note. The backend also requires these fields on `/runs/{id}/transition` for `action=review`. Role access is HR-admin-only. Optionally enforce a second HR administrator for publication with `PAYROLL_DUAL_APPROVAL_ENABLED=1`.
6. **Return Reviewed to Draft:** a reason and `REOPEN` confirmation are required. Published payroll cannot be reopened. `/runs/{id}/reopen`.
7. **Audit and variance:** append-only per-run review/correction history (deleted only when a Draft/Reviewed run is explicitly deleted) and previous Published-month net-pay comparisons, flagging changes over 20% **and** INR 1,000. This is an investigation aid, not a compliance check.
8. **Search pay-run employees** by code or name, **Edit** monthly adjustment form, CSV export of full HR run and CSV download of each employee's *own* published simulated statement.

## Database changes — additive only

New table: `payroll_run_events_v2` (run ID, actor, event, note, checklist JSON, timestamp). The full MySQL schema now covers **117 tables**. New installs automatically create this table. For an existing installation, the MySQL bootstrap applies `CREATE TABLE IF NOT EXISTS` without truncating employee, candidate or payroll data. If applying manually, use `database/08_payroll_workbench_controls_ADD_ONLY.sql` **after a verified database backup**. Do not reset or remove MySQL volumes.

No existing payroll amounts, employee profiles, candidate data, or published pay runs are modified by deploying the ZIP. Existing data will remain until HR explicitly changes it in the running application.

## Safe upgrade

1. Take a verified backup of the existing MySQL database (`BACKUP_MYSQL.bat`) and copy your `.env` files. Do **not** run `docker compose down -v`.
2. Deploy the updated project. Keep existing runtime secrets and MySQL volumes.
3. In `server/.env`, keep `PAYROLL_PUBLICATION_ENABLED=0` until an authorized finance/legal review of the actual local payroll rule set. For independent review and publication, set `PAYROLL_DUAL_APPROVAL_ENABLED=1` and provision **two** distinct authorized HR administrator accounts.
4. Start the normal Docker/full-stack environment and allow the MySQL schema to add its single new table. Alternatively, run the additive SQL file after backing up.
5. Run `CHECK_PAYROLL_WORKBENCH_COMPLETE.bat`; then run `VERIFY_FRONTEND_BUILD.bat` on a machine with npm registry access. Check `VERIFY_DOCKER_FULL.bat` and test payroll scenarios against a *non-production* MySQL database.
6. Open **Compensation → Payroll processing workbench**. Check Readiness, configure salary packages, enter monthly adjustments, create Draft, inspect net-pay changes, complete checks/notes, approve, and publish only after independent statutory review and explicit enablement.

## Known limitations and compatibility

- **Payroll snapshots are only implemented for India FY 2026–27.** The five-country tax calculator is separate, illustrative and is not a multi-country payroll engine.
- Salary calculation remains illustrative. Correct state professional tax, tax declarations, ESI continuation, PF applicability, payroll cutoffs, leave/attendance reconciliation, deductions, statutory filings, remittances and bank disbursements require real-world verification and external integrations.
- New backend review requests require `note` (at least eight characters) and `checklist` keys `roster`, `adjustments`, `statutory`, all `true`. Deploy frontend and backend together.
- Existing `PAYROLL_PUBLICATION_ENABLED=1` deployments should be reviewed carefully before enabling two-person approval. When `PAYROLL_DUAL_APPROVAL_ENABLED=1`, a payroll reviewer cannot publish their own reviewed run.
- Optional review notes may contain confidential employee information; they are accessible only to HR admins.
- Browser production build, Docker/MySQL end-to-end operation and actual statutory verification were **not** completed in this offline environment.



---


<a id="guide-payslip-archive-preview-fix"></a>

## Source: `PAYSLIP_ARCHIVE_PREVIEW_FIX.md`

# Payroll archive — HR-only preview downloads

In the previous version, a saved Draft or Reviewed run deliberately showed blank amounts and no downloads in the employee archive. This release exposes the existing saved snapshot to HR administrators only, with no salary recomputation or publication. The seven table columns remain Month, Status, Pay date, Total earnings, Deductions, Net pay, Downloads. Dates not saved in the snapshot display Not set. Missing records show no amounts or documents.

- The HR-only status API now supports `?include_preview=true` to return amounts from the selected employee's draft/reviewed record. The default response remains metadata only.
- The two new HR-only endpoints generate monthly preview and annual preview PDF/DOCX files with a repeated disclaimer. The annual preview includes saved months (including published ones) with lifecycle labels, not fabricated missing months. Manual-entry-required snapshots remain provisional.
- Official employee-facing downloads, published annual totals, and bulk company ZIP exports still require published payroll. Preview endpoints reject unauthorized roles and do not change payroll status. The uploaded branding is reused. The restore-original-logo button remains removed.
- Rebuild both frontend and backend from this source. Preserve deployment configuration and MySQL volumes. No database migration is needed. In Payroll Workbench, refresh archive, select the employee and year/month, and use PDF or Word in the Downloads column. For a missing pay date, open the draft payroll run and edit the individual payslip. Review and publish according to the configured approval workflow to enable official files.
- Verification: isolated SQLite payroll document tests, targeted payroll regressions, frontend logic tests, TypeScript syntax transpilation, visual review of synthetic monthly/annual PDF and Word previews, and SQL file comparison. Live MySQL, full frontend build, and deployed browser interaction were not tested.



---


<a id="guide-payslip-archive-reliability"></a>

## Source: `PAYSLIP_ARCHIVE_RELIABILITY.md`

# Monthly & yearly payslip archive — reliability update

Base: SASS_HRM_ENTERPRISE_PAYSLIP_EMPLOYEE_SELECTOR_FIX.zip.
- Replaced the payroll-workbench component remount on run changes with a refresh trigger, retaining employee, search, year and month selection when the employee remains available.
- Roster reload failures retain the selected ID for retry, but hide salary details until the roster is successfully verified. Download errors are separate from archive-loading errors.
- After selecting an employee, the archive offers current year, previous five years, next year, and any older/newer published years. All 12 months are available even when no published salary exists. Empty totals display a dash instead of implying zero salary; downloads are disabled for empty years.
- Search accepts multiple name/code terms, keeps the selected employee visible, and has a clear-search action.
- Existing HR-only roster and published-only document APIs, logo settings, salary correction controls and all SQL definitions are unchanged.

Verification: `server/payroll_documents_test.py` passed in isolated SQLite; `node web/tests/payslip-archive-view.test.cjs` passed; frontend syntax results are in verification_archive_reliability. The helper tests do not exercise React rendering or browser interaction. Live MySQL, frontend production build, and deployed browser tests not run. No production data changed.

Deploy in staging: back up MySQL, retain deployment configuration and existing MySQL volume, rebuild backend/frontend together, open Payroll Workbench or Payslip Archive as administrator. Select an employee without a published run, choose a year, confirm empty months and disabled downloads, then publish a verified payroll run and confirm that selection remains and downloads become available. No schema migration is required.



---


<a id="guide-payslip-archive-status-upgrade"></a>

## Source: `PAYSLIP_ARCHIVE_STATUS_UPGRADE.md`

# Monthly & yearly payslip archive — employee filters and lifecycle status

Based on SASS_HRM_ENTERPRISE_PAYSLIP_ARCHIVE_RELIABILITY.zip.

- HR roster now includes department, with department and active/inactive filters alongside name/code search. Selected employees stay visible when filters change; Clear employee filters resets all filters.
- HR-only GET /api/payroll-v2/payslip-archive-status/{employee_id} returns month, run status and employee inclusion only. No draft pay amounts are returned. An employee not available to the archive returns 404; non-admins receive 403.
- Monthly table distinguishes No payroll run, Draft, Reviewed, Not included (run status), and Published. A published status without a loaded snapshot shows Published — refresh required; never enables downloads. Status loading/error is independent of published salary retrieval; if unavailable the archive retains the published-only view.
- Calendar year options include historical payroll run years. Annual totals, downloads and ZIP exports still use only published snapshots; branding and correction protections retained. Employees see their own published salary archive only.
- All original SQL files unchanged. No production data access or modifications.

Verification: payroll_documents_test.py passed using isolated SQLite, including status transitions, no-package employee, missing employee, role and no-store header tests; frontend helper test passed; changed TS/TSX syntax transpilation passed; refreshed static audit reports 380 tables, 75 feature contracts, 569 API registrations. Full frontend production build, deployed browser, live MySQL and full regression suite not run. This is not a claim of production certification.

Deployment: back up database, keep existing configuration and MySQL volume, rebuild frontend and backend together in staging. Open Compensation > Payroll Processing Workbench > Monthly & yearly payslip archive. Refresh archive, filter and choose an employee, select year, check statuses and download published records. No schema migration required.



---


<a id="guide-payslip-archive-upgrade-guide"></a>

## Source: `PAYSLIP_ARCHIVE_UPGRADE_GUIDE.md`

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



---


<a id="guide-payslip-employee-selector-fix"></a>

## Source: `PAYSLIP_EMPLOYEE_SELECTOR_FIX.md`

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



---


<a id="guide-payslip-official-logo-update"></a>

## Source: `PAYSLIP_OFFICIAL_LOGO_UPDATE.md`

# Official payslip logo update

The exact uploaded SASS Innovations PNG (747 x 759 pixels) replaces server/payslip_brand.png. The shared renderer uses it in monthly and annual PDF and DOCX exports, including individual and bulk downloads. Header widths were adjusted to accommodate the larger image without changing the logo aspect ratio.

Rebuild the backend image using the existing START_DOCKER_FULL.bat deployment workflow; preserve your environment configuration and MySQL volume. Existing downloaded documents remain unchanged; download again for the new logo. No schema or salary data changes are necessary.

Verification: payroll_documents_test.py passed on isolated SQLite; Word image bytes checked for individual and bulk exports; both sample PDF image pixel arrays match the original upload; all four sample pages rendered and visually reviewed. Live MySQL and deployed browser were not tested for this branding-only release.



---


<a id="guide-people-controls-release"></a>

## Source: `PEOPLE_CONTROLS_RELEASE.md`

# SASS HRM Enterprise: Employee HRIS and Account Provisioning

## Employee HRIS

Open **People Management → Employee HRIS**. Search by employee name, code or designation and combine it with department, location and work-mode filters. Employee-code order remains the default, before pagination: SASS2 sorts before SASS10. The filters operate only on employee records the user already has access to.

HR administrators can select **Manage sign-in** directly from an employee row. This opens **Account Provisioning** and narrows the list to that employee. Select **Show all accounts** to remove the focus. This is navigation only and does not change the employee account. The employee record and sign-in controls are still managed separately.

## Account Provisioning

Search by employee code, name or email. Filter by account status and access tier. Sign-in email is not displayed or matched by the filter after permanent account deletion; the work email remains visible to HR administrators as before.

The labels distinguish **Not activated**, **Invitation pending**, **Active**, **Suspended** and **Permanently deleted**. An active account can also have an outstanding invitation. Before replacing an invitation, the confirmation explains that its previous unused link will stop working. While sending, controls prevent a second send from the same screen. Existing permission checks, password behavior, account deletion confirmation and audit history remain unchanged. The ZIP does not configure SMTP or send an invitation.

## Install and verify

The full ZIP includes the previous release's company identity and office settings. There are no new APIs or schema migrations in this update. Back up MySQL and stage the new build before changing the running app; preserve your existing database volume.

Run `CHECK_FULL_SYSTEM_AUDIT.bat`, and run `npm run build` in `web` after installing the locked dependencies. With web dependencies present, run `node tests/people_controls_review.mjs` and `node tests/employee_hris_code_order.mjs` from the project root for filter, state and natural sort checks.



---


<a id="guide-personnel-mysql-connectivity-upgrade"></a>

## Source: `PERSONNEL_MYSQL_CONNECTIVITY_UPGRADE.md`

# SASS HRM connectivity upgrade — 10 December 2026

Base: SASS_HRM_ENTERPRISE_COMPANY_HRIS_COMPLETE_UPGRADE.zip. This is a partial, additive feature release, not certification of all remaining tables.

## New workflows
- Employee HRIS: emergency contacts (add/edit/archive; at most one active primary contact through this API); probation review scheduling and final decisions; employment verification requests with manual evidence references and immutable decisions.
- Interviews: HR-authored interview feedback, rating 1–5, recommendation, one final submission per administrator per interview. No automatic candidate stage changes.
- All screens use HR-only authenticated endpoints and existing MySQL tables through `main.db()`. Search/pagination, field validation, parent checks, transaction locking and audit events are implemented. Permanently deleted employees cannot be selected or modified in new personnel registers. Historical rows are retained. No official letters, employment changes, external verification, or offers are issued automatically.
- SQLite startup fixtures are test-only; production MySQL schema unchanged. No new migration when the full 380-table schema already exists.

## Audit
Before/after: 215 -> 219 tables with SQL references, 165 -> 161 without, 55 -> 59 implemented extension tables, 166 -> 162 schema foundations, 585 -> 598 API registrations. All 75 feature contracts still registered. SQL references are not certification of complete live workflows. See `docs/FULL_TABLE_INTEGRATION_AUDIT.csv` and `docs/REMAINING_CONNECTIVITY_TABLES.csv`.

## Checks actually observed
12 targeted scripts reported PASS (personnel_review_workflows_test.py, feature_records_test.py, feature_records_extended_test.py, feature_records_phase3_test.py through feature_records_phase8_test.py, phase10_workflow_test.py, mysql_connection_audit_test.py, module_mysql_provisioning_test.py). The larger run timed out before all selected scripts reported; no claim of a full regression pass. New test checks concurrent scheduling, duplicate feedback, archived contact protection, evidence requirement, cross-parent writes, unauthorized access, rollback and deleted-employee protection. All 213 backend Python files parsed; 78 frontend TS/TSX sources transpiled without syntax errors. Full type-check/build and deployed browser testing were not performed. Disposable MySQL test launcher was blocked because Docker is unavailable here; live MySQL remains unverified. Existing SQL files remain unchanged.

## Deployment
Back up the existing MySQL database and configuration first. Deploy updated frontend and backend together. Preserve `.env`, `server/.env`, document storage and existing MySQL volumes. Do not use Docker volume deletion or database reset commands. Test on a clean extracted copy without `server/.env`: `VERIFY_PERSONNEL_REVIEWS.bat`; with Docker and server dependencies installed: `TEST_PERSONNEL_REVIEWS_ISOLATED_MYSQL.bat`. `VERIFY_FRONTEND_BUILD.bat` verifies frontend build when dependencies are installed. Remaining 161 tables need individual review and implementation where required; no arbitrary CRUD was created for payroll, credentials, privacy or other sensitive schemas.



---


<a id="guide-phase12-verification-guide"></a>

## Source: `PHASE12_VERIFICATION_GUIDE.md`

# Phase 12 — regression and live verification

This release adds QA tooling to Phase 11; it does not change application business logic or the 380-table schema. All 116 existing backend `*_test.py` scripts exited 0 using isolated SQLite test databases. The separate concurrency probe passed on SQLite. These are not live MySQL results. The original suite was run with six parallel workers and a scrubbed environment; the included rerun utility uses four workers and refuses a server/.env file. Logs and individual script exit codes are in verification_phase12. Frontend source syntax (70 files) and 76 route registrations passed static checks. Chromium itself launched, but application rendering was not exercised. `npm ci --offline` failed ENOTCACHED for Vite 5.4.21. Docker and MySQL are unavailable here. External service configuration was absent. Existing historical schema-hash mismatches and 175 foundation tables from Phase 11 remain unresolved; no production changes were made.

## Windows staging sequence

1. Extract a CLEAN separate copy (no server/.env) and install Python dependencies: `python -m pip install -r server/requirements.txt`. Run `VERIFY_ALL_BACKEND_REGRESSIONS.bat`. Run `python server/phase12_concurrency_probe.py` for SQLite races and rollback. Use synthetic data only.
2. Start Docker Desktop. Run `TEST_PHASE12_ISOLATED_MYSQL.bat`. The script creates a randomly named MySQL 8.4 container with an isolated database, local random port, generated credentials, and no production bind mounts or named volumes. It executes Phase 11 API read/write tests and the Phase 12 concurrent timesheet/benefit and rollback probe, then removes only its own container and anonymous volumes. This launcher was blocked before Docker startup here; the MySQL branch is unverified. It is not a complete MySQL regression for every module.
3. In a separate configured staging deployment, run `VERIFY_FRONTEND_BUILD.bat` (requires network or complete npm cache), then start the stack using its documented configuration. Verify health and DB schema with `VERIFY_BUILD_AND_LIVE_STACK.bat`. Back up before deployment. Never use `docker compose down -v` on your existing environment.
4. Install Playwright with `python -m pip install playwright` and `python -m playwright install chromium`. Use an authorized synthetic admin with developer access; run `python scripts/verify-browser-phase12.py --all`. Optional `SASS_CHROMIUM_PATH` selects an existing Chromium binary. This exercises registered URLs and read-only payroll readiness. A navigation pass is not full CRUD certification. Sign-in can write security/audit records. Separately test create/edit/delete/import/export on synthetic staging data for each role and verify reload persistence and denied access. Do not run destructive tests on production.
5. In the configured staging copy, run `python scripts/verify-external-services.py` for configuration checks. For a real AI request run `python scripts/verify-external-services.py --ai`; only a synthetic arithmetic prompt is sent after explicit confirmation (provider charges possible). For SMTP run `python scripts/verify-external-services.py --smtp`; confirm one message to your authorized test inbox, then confirm actual receipt. Use environment variables or server/.env locally; never share credentials or employee records. The SMTP server accepting the message does not prove inbox delivery.
6. Physical biometrics: consult ATTENDANCE_BIOMETRIC_INSTALL_GUIDE.md. Configure the approved device gateway with device-specific secret, synchronized clock and TLS. Use a consenting synthetic/test account; verify actual device-side match and check-in/out events for fingerprint and iris separately, rejection of unsuccessful matches, replay protection, access controls, and event visibility. For photo verify consent and encrypted evidence, then retention/deletion policy. No raw fingerprint or iris templates should enter HRM. This system ingests signed assertions; vendor matching hardware and SDK are separate and require on-site validation. Manual, photo and signed-device simulation tests passed but no physical hardware was available.

## Acceptance gates

Only mark each live gate passed after collecting its actual logs: MySQL engine/version, committed read/write and rollback, concurrent races, production frontend build, staging browser workflows for each role, live AI response, SMTP inbox receipt and actual scanner assertions. Preserve the production volume and backups. All added verification scripts are syntactically checked; live paths remain untested here.



---


<a id="guide-phase13-upgrade-guide"></a>

## Source: `PHASE13_UPGRADE_GUIDE.md`

# Phase 13 — policy revision and verification upgrade

This release builds on Phase 12 and changes policy management, acknowledgement safety, feature inventories and verification tooling. It does not rewrite all modules. Existing 380 MySQL table definitions and all 40 SQL files are byte-identical to Phase 12. No production data was accessed or modified.

## Policy workflow
- New policy publication and edits record SHA-256 fingerprints of the text in `policy_revision_versions`, in the same transaction as the policy change and audit event.
- Existing policies without a fingerprint are recorded at their current revision on the next edit; earlier unknown content is not reconstructed. Legacy publication dates remain unknown.
- Administrators can view revision fingerprints in Policies & handbook. Fingerprints are not archived copies of historical content, nor proof of legal approval or tamper-proof signatures.
- The updated web client passes the displayed revision when editing or acknowledging. A stale revision returns HTTP 409; refresh and reopen the form. Legacy API callers may omit the revision for compatibility; their acknowledgement still targets the current version rather than guaranteeing that it was displayed. Duplicate acknowledgements no longer add duplicate audit events. MySQL row locks and SQLite immediate transactions serialize writes; real MySQL behavior is not tested here.

## Verification
22 targeted backend checks (21 test scripts and the Phase 12 concurrency probe) passed in isolated SQLite/static test environments. All 71 frontend TypeScript files transpiled without syntax diagnostics. 76 frontend URLs and 75 representative feature API contracts are registered; 536 API method/path registrations were inventoried. 207/380 tables have detectable source SQL references, 47 table extensions are implemented, and 174 foundation tables require review. Source references do not certify end-to-end functionality. Earlier Phase 12 logs are historical evidence only: its 116-script full regression pass is not a full regression pass for Phase 13. The new full suite contains 117 scripts and was not rerun in full. Inventory count assertions in older tests were updated to reflect the additional implemented extension, with workflow assertions retained. Docker is unavailable; npm offline restore failed due to uncached Vite. Live AI, SMTP and physical biometric integrations remain unverified, as do the inherited historical schema hash mismatches. See `verification_phase13` for current test results and logs.

## Safe staging upgrade
1. Back up your existing deployment and keep the existing MySQL volume. Do not run `docker compose down -v`.
2. Extract a clean copy; install Python requirements and run `VERIFY_ALL_BACKEND_REGRESSIONS.bat` before copying deployment configuration. The runner writes new results under verification_phase13. The clean test copy must not have server/.env.
3. With Docker Desktop running, use `TEST_PHASE13_ISOLATED_MYSQL.bat` in the clean test copy. The launcher runs previous Phase 11 and Phase 12 tests plus the new policy test against a disposable MySQL container, not a production database. This launcher is unexecuted beyond its Docker availability check here.
4. In a separate staging deployment, restore existing configuration with `RESTORE_EXISTING_CONFIG.bat "path-to-old-project"`, check required schema, install missing schema only as necessary using the existing installer, and verify the build with `VERIFY_FRONTEND_BUILD.bat`. Start the staging application and use `VERIFY_BUILD_AND_LIVE_STACK.bat` and `CHECK_ALL_DATABASE_CONNECTIONS.bat`.
5. Follow PHASE12_VERIFICATION_GUIDE.md for live browser, external AI, SMTP, and physical biometric device tests. Manually validate policy publication, stale edits, old and new acknowledgements, role restrictions, and persistence after browser reload on staging. Do not certify any live gate without its actual evidence.



---


<a id="guide-phase14-upgrade-guide"></a>

## Source: `PHASE14_UPGRADE_GUIDE.md`

# Phase 14 — policy campaign management and verification

This release builds on Phase 13. It adds an HR-admin-only manual policy acknowledgement campaign register, corrects the active workforce coverage calculation, and refreshes source inventories and verification tooling. It is not a rewrite of all modules.

## Features
- Create draft campaigns against existing policies, with opening and due timestamps converted to UTC. The due timestamp must follow the opening timestamp. The UI uses the browser's local time zone.
- Open and close campaigns manually; stale/invalid transitions are rejected, as is opening a campaign whose deadline has passed. Opening is a manual administrative status, not an automated scheduler; an administrator can open a campaign ahead of its planned start.
- Delete drafts only. Closed and open records are protected from deletion. Changes are logged to the existing audit trail. To change draft fields, delete and recreate the draft; there is no editing endpoint in this release.
- Policy acknowledgement coverage counts receipts from active, nondeleted employees for the current revision, using the same population as the denominator.
- Campaign coverage is live current-revision coverage, including receipts recorded before the campaign. It is not a frozen roster, date-bounded receipt count, revision-pinned campaign, automatic reminder service or historical compliance snapshot. Closed campaigns also display current coverage; historical revision fingerprints remain separately available.
- New controls appear under Policy acknowledgements for HR administrators only. Existing employee policy receipts remain unchanged.

## Verification results
23 targeted scripts passed (including the new campaign test and the Phase 12 SQLite concurrency probe), 6 schema/provisioning unit tests passed, 72 TypeScript files passed syntax transpilation, 76 unique frontend URLs and 540 unique backend method/path combinations were inventoried. The role-scoped read audit performed 364 calls across 182 static GET endpoints, allowing expected authorization responses. The 380 MySQL table definitions and all 40 SQL files match Phase 13 byte-for-byte. 208 tables have detectable SQL references, 48 extensions are implemented, and 173 foundation tables remain for review. Count assertions were updated for the new extension; the workflow assertions were retained. The Phase 12 full regression pass is historical evidence, not a Phase 14 full-suite pass. The complete current 118-script suite has not been rerun. Live MySQL testing was blocked by unavailable Docker; offline frontend dependency restoration failed because Vite is not cached. Full production build, browser operations, live AI/SMTP and physical biometrics remain unverified, as do inherited historical schema mismatches. No production data was accessed or altered.

## Safe staging procedure
1. Back up your existing database and deployment configuration. Never delete the MySQL volume.
2. In a clean test copy without server/.env, install requirements and run VERIFY_ALL_BACKEND_REGRESSIONS.bat. Use TEST_PHASE14_ISOLATED_MYSQL.bat with Docker Desktop for disposable MySQL tests; this includes the new campaign test and previous policy/concurrency tests.
3. Restore configuration in a separate staging deployment using RESTORE_EXISTING_CONFIG.bat with the path to the old project. Verify schema and install only missing schema if needed. Run VERIFY_FRONTEND_BUILD.bat, start staging, and verify with CHECK_ALL_DATABASE_CONNECTIONS.bat and VERIFY_BUILD_AND_LIVE_STACK.bat.
4. Manually test the campaign UI and policy coverage in staging, plus the remaining verification gates in PHASE12_VERIFICATION_GUIDE.md. Do not promote to production until relevant live checks pass.

See verification_phase14 for targeted logs and static verification output.



---


<a id="guide-phase15-upgrade-guide"></a>

## Source: `PHASE15_UPGRADE_GUIDE.md`

# Phase 15 — Action Center and policy campaign improvements

This release is a targeted upgrade of Phase 14, not a rewrite of all modules. It preserves all 380 existing MySQL tables and all 40 SQL files. No production data was accessed or modified.

## Implemented changes
- Action Center: authenticated users can temporarily hide their own HR tasks, onboarding and helpdesk workflow shortcuts. The UI offers one hour, one day or seven days; API validates integer hours 1–168. Snoozes use UTC and expire automatically in the displayed view (15-second local clock refresh). Users can restore shortcuts immediately. Actual HR records, deadlines, notices and approvals are unchanged. The backend locks the employee row before updating or deleting the unique employee/action record; expired records are excluded from reads. No automatic reminder delivery is introduced.
- Policy acknowledgements: HR administrators can edit a draft campaign's policy, name and dates, with a required state-derived edit token, transactional stale-write protection and audit history. The new client also sends tokens when opening, closing and deleting campaigns; older clients can omit tokens for transition/deletion to retain compatibility. Open and closed campaigns are not editable. Tokens detect changes to the current fields, not an intervening change that restores the identical state. Campaign coverage is still live current-revision coverage, not a historical roster. No automatic scheduling or reminder delivery is added.
- Disposable MySQL test launcher: each of five test scripts now gets a separate temporary container and database. This avoids duplicate synthetic account codes across the Phase 13 and 14 tests. Launcher control-flow was checked with mocks; actual Docker execution is not verified.
- Inventory: 544 unique API method/path registrations, 75 representative feature contracts, 76 frontend URLs, 209/380 tables with detectable SQL references, 49 implemented extensions, 172 remaining database foundations. Static reference counts do not prove operational integration.

## Current verification
All 119 backend `*_test.py` scripts passed in isolated SQLite/test environments; the separate Phase 12 concurrency probe also passed. The Phase 15 workflow tests cover concurrent draft updates, stale transition/deletion tokens, role checks, owner isolation, snooze expiration, idempotent restore and audit history. All 73 TypeScript source files passed syntax transpilation (not full TypeScript type checking or a production build). Static feature registry, page checks and database inventory checks passed. All 40 SQL files are unchanged from Phase 14. Existing test count assertions were updated for the newly implemented table; feature assertions were retained. See verification_phase15 for test evidence. Historical logs for other releases remain historical evidence only.

Docker and live MySQL were unavailable. Offline npm restoration failed because Vite was not cached; full frontend build and browser functionality remain unverified. Actual AI/SMTP services and physical biometrics remain unverified. Historical schema hash mismatches remain unresolved. No claim of full production readiness is made.

## Staging procedure
1. Back up the production database and configuration; never reset/delete the existing MySQL volume.
2. Extract into a separate clean test copy without server/.env. Install Python requirements, run VERIFY_PHASE15_REGRESSIONS.bat, and run TEST_PHASE15_ISOLATED_MYSQL.bat with Docker Desktop running. The latter starts a fresh disposable container per script and removes only those containers and their anonymous volumes.
3. Restore configuration into a separate staging deployment using RESTORE_EXISTING_CONFIG.bat with the previous project path. Verify missing schema tables; use INSTALL_FULL_MYSQL_SCHEMA.bat only if needed. Install frontend dependencies and run VERIFY_FRONTEND_BUILD.bat, then start staging and verify CHECK_ALL_DATABASE_CONNECTIONS.bat and VERIFY_BUILD_AND_LIVE_STACK.bat.
4. Manually exercise the new draft editor and personal shortcut controls in the browser, including separate employee logins. Follow PHASE12_VERIFICATION_GUIDE.md for external-service/hardware checks. Deploy only after relevant staging gates pass.



---


<a id="guide-phase16-upgrade-guide"></a>

## Source: `PHASE16_UPGRADE_GUIDE.md`

# Phase 16 — Personal dashboard layout and manual saved-search reviews

This is a targeted upgrade of Phase 15, not a rewrite or full production certification of all modules. All 380 MySQL tables and all 40 existing SQL files are preserved byte-for-byte. No production data or credentials were accessed.

## Implemented
- Overview: the authenticated user can show/hide and reorder the four existing summary cards, save the layout, or reset defaults and save. The server persists these preferences in `employee_dashboard_widgets`; no employee ID is accepted from the client. Only the four known card keys and genuine boolean flags are allowed. The user can hide every card. Writes are serialized per employee and committed atomically; concurrent complete layout saves use last-write-wins. Defaults show all four cards. The other dashboard sections, permissions, business records and calculations are unchanged.
- Global HR Search: `employee_search_alert_subscriptions` stores daily/weekly manual review preferences for saved searches. The user can enable/disable, change frequency, check due status and explicitly run a review. Checking reuses the existing role-scoped source query, returns a capped matching-record count, updates the last checked timestamp and records an audit event. The next review is calculated in UTC, 24 hours or seven days after the last successful check; never-checked enabled reviews are due immediately. Status is refreshed on a read, not in the background. This is NOT a scheduled search, change detector, email or notification delivery service. Counts are limited to 60 matches per source and do not represent new records since the previous check. Deleting a saved search removes its corresponding personal review preference. Existing saved-search creation/deletion now uses owner-row locking. Users cannot view or modify another user's preference, even as HR admin. The current user's category restrictions apply on each check.
- Frontend: summary-card editor and manual review controls, duplicate mutation protection for these controls, loading and retry states, and latest-request-only Global HR Search results. Reopening the same saved search refreshes results. Other modules are retained, not individually rewritten.
- Inventory: 549 unique API method/path registrations, 75 representative feature contracts, 76 frontend URLs, 211 of 380 tables with detectable SQL references, 51 implemented extensions, 170 foundation tables remaining. Static references do not prove live operations.

## Verification
New Phase 16 synthetic tests cover role and owner isolation, malformed requests, dashboard order and visibility, concurrent layout saves, duplicate review prevention, role-scoped result counts, review due dates, disabling, deletion cleanup and audit records. The 25 targeted scripts passed using isolated SQLite/test databases. Full regression run: 120/120 scripts passed. See verification_phase16 for individual logs and runtime results. 73 frontend TypeScript files passed syntax transpilation, not a full TypeScript type check or production build. Source route/schema checks and generated inventories were refreshed. Existing inventory count assertions were updated for two new active extensions; business assertions retained.

Docker is unavailable here, so real MySQL transactions and concurrent MySQL transactions remain unverified. Offline npm restoration failed because Vite is not cached. Full browser operation, external AI/SMTP, physical biometric hardware and historical schema hash mismatches remain unresolved. Prior release logs are historical evidence, not current results.

## Safe staging procedure
1. Back up the existing database and deployment configuration. Never reset/delete the production MySQL volume.
2. Extract to a separate clean test directory without server/.env. Install server requirements. Run `VERIFY_PHASE16_REGRESSIONS.bat` and `TEST_PHASE16_ISOLATED_MYSQL.bat` (requires Docker Desktop; new temporary database container for each script). This does not use the production data volume.
3. Restore existing settings into a separate staging deployment with `RESTORE_EXISTING_CONFIG.bat "path-to-previous-project"`. Verify schema; use `INSTALL_FULL_MYSQL_SCHEMA.bat` only if necessary. Restore frontend dependencies, run `VERIFY_FRONTEND_BUILD.bat`, start staging, run `CHECK_ALL_DATABASE_CONNECTIONS.bat` and `VERIFY_BUILD_AND_LIVE_STACK.bat`.
4. Test new dashboard and saved-search controls under two separate employee accounts and administrator/manager roles. Confirm reload persistence and role boundaries. For external AI, SMTP and hardware verification, follow `PHASE12_VERIFICATION_GUIDE.md`. Deploy only after applicable staging gates pass.



---


<a id="guide-phase17-upgrade-guide"></a>

## Source: `PHASE17_UPGRADE_GUIDE.md`

# Phase 17 — Session security and release verification

Targeted cross-module upgrade of Phase 16. This is not a complete implementation of every foundation table or a production certification. All 380 existing MySQL tables and all 40 SQL files remain unchanged. No production data, credentials or deployed services were accessed.

## Changes
- New signed session IDs (`jti`) prevent newly issued logins from sharing identical tokens, including same-second logins. The ordinary browser Sign out uses `POST /api/auth/logout-current`. It revokes the signed token body through the existing `employee_security_session_revocations` table. All authenticated requests check the persisted digest as well as the employee's account state and session version. A valid alternate signature encoding cannot bypass the digest lookup. No raw tokens are persisted or returned by the logout endpoint. Duplicate writes are serialized on the employee record and logged once. Other distinct sessions remain valid. Older tokens remain supported, but identical old tokens cannot be distinguished. Already-running requests may finish; revocation is enforced on subsequent authentication. Revocation rows are retained (no automatic cleanup in this release).
- The existing `/api/auth/logout` endpoint and My Account Security's `/api/security/me/revoke-all` preserve their all-session behavior for backward compatibility. The updated frontend clearly warns when server logout cannot be confirmed, while still clearing the browser session. Password and role change revocation semantics are unchanged.
- MySQL readiness checks the session revocation table; missing core security data produces HTTP 503. SQLite test schema is created at application startup. Install existing schema tables if missing; no new production DDL migration is required for a complete Phase 16 database.
- Updated API and database inventories: 550 registered API method/path combinations, 75 feature contracts, 76 frontend URLs, 212 of 380 tables with static SQL references, 52 implemented extensions and 169 remaining foundation tables.
- New `VERIFY_PHASE17_RELEASE.bat` runs the backend suite, disposable MySQL probes and frontend build when prerequisites are present. It reports pass/fail/blocked distinctly and always lists manual production gates. Run with `--install-frontend` to restore npm lockfile dependencies online. Requires a clean test copy without deployment .env files. The release gate was syntax-checked and its help executed, but the entire combined command was not run in this environment. Its underlying backend and MySQL checks were run separately.

## Current verification
- Initial full backend suite: 120/121 passed. The only failure was an outdated expected core-table read count in `mysql_readiness_test.py` after adding the security table to readiness. The assertion was corrected, a missing-session-table case was added, and the test passed on rerun. Thus 121 distinct scripts have passing results; no second complete suite was run after the test-only correction. Initial results and retest log are preserved separately in `verification_phase17`.
- Individual revocation regression passed: distinct tokens, concurrent duplicate requests, signature encoding variation, replay rejection, legacy token compatibility, other-user and same-user session isolation, and both all-session endpoints.
- 73 frontend TS/TSX files passed syntax transpilation; 76 URL registrations passed static checks. Full TypeScript build/Vite build not verified; offline npm ci failed because Vite was not cached.
- MySQL test launcher includes the new session regression in a disposable container. Docker unavailable here; live MySQL, MySQL concurrency, browser operation, external AI, actual SMTP delivery, physical biometric devices, remaining foundation workflows and historical schema drift remain unresolved. The existing Phase 12–16 reports are historical, not evidence of current live operation.

## Safe staging
1. Back up production database and deployment configuration. Never delete/reset the existing MySQL volume.
2. Extract to a new clean test directory. Install backend requirements, start Docker Desktop, and run `VERIFY_PHASE17_RELEASE.bat --install-frontend`. Or run `VERIFY_PHASE17_REGRESSIONS.bat`, `TEST_PHASE17_ISOLATED_MYSQL.bat`, and `VERIFY_FRONTEND_BUILD.bat` separately. The disposable MySQL launcher never targets the production volume.
3. Only after isolated checks pass, restore staging configuration, verify schema, install missing existing tables if necessary, rebuild staging and verify live connectivity. Use the Phase 12 guide for browser, external service and hardware checks; include two browser sessions for the same test employee and verify normal signout revokes one, all-session signout revokes both.
4. Do not deploy until applicable staging checks and the historical schema mismatch review are completed.



---


<a id="guide-phase18-upgrade-guide"></a>

## Source: `PHASE18_UPGRADE_GUIDE.md`

# Phase 18: account sign-in investigation and release checks

This is an incremental upgrade of the Phase 17 source, not a claim that every module is complete.

## New functionality
- Administrator Sign-in Review: choose an account, view up to 100 recent successful sign-ins, open a manual review using a fixed finding category (employee reported, unexpected time, manual review), then resolve or dismiss it.
- The existing `account_login_investigation_notes` table persists the record; audit events record who opened and closed it. No free-text credentials, devices, IP addresses, locations or automated risk decisions are collected.
- HR-only access, event/account relationship validation, 180-day recent-event filtering, account and event locks, duplicate protection, and finalized-record protection. The existing sign-in retention mechanism prunes events at the next login; orphan review rows may remain according to existing SET NULL foreign keys. Automatic archival/cleanup is not implemented.
- Phase 18 release, regression and disposable MySQL launchers are included. No existing SQL file was changed. No production database was contacted.

## Verification
19 targeted backend scripts passed, including review lifecycle, concurrent requests, permissions, previous security workflows, account deletion, schema diagnostics and integration inventory assertions. All 73 frontend TypeScript source files passed syntax transpilation, not full type checking or browser testing. All original SQL files were byte-identical. The full suite of 122 scripts was not rerun for this release. Historical logs in earlier phase folders are not evidence of Phase 18 execution.

Docker/MySQL are absent; the disposable MySQL launcher reports blocked. Vite is not installed, so the full frontend build was not run. External AI, actual SMTP delivery, physical biometric hardware and browser interaction remain unverified. 168 database foundation tables require implementation or review. Historical schema hash mismatches and expired session cleanup remain unresolved. No automatic remediation is performed by the sign-in review workflow.

## Deployment
Use a clean staging copy with no deployment .env files for `VERIFY_PHASE18_RELEASE.bat --install-frontend`. Requires Python server dependencies, Docker Desktop, Node/npm and network access for dependencies. `VERIFY_PHASE18_REGRESSIONS.bat` runs the full SQLite suite; `TEST_PHASE18_ISOLATED_MYSQL.bat` launches disposable MySQL instances for selected tests. Back up production data before any deployment; preserve the existing MySQL volume and configuration. Install missing schema only if needed using the existing installation process. Run live app checks separately after configuring staging.



---


<a id="guide-phase19-upgrade-guide"></a>

## Source: `PHASE19_UPGRADE_GUIDE.md`

# Phase 19 — Atomic reminder delivery and personal delivery history

Incremental upgrade of Phase 18. Not a claim that every module is complete.

## Changes
- Workflow reminder dispatches now claim the existing unique (kind, record, employee, day) key before creating a notification. A duplicate-key conflict is only handled as already sent if the exact key exists. SQLite uses an immediate write transaction; MySQL uses its unique constraint and locking read on a collision.
- Notification and `notification_delivery_attempts` are written in the same transaction as the dispatch and audit event. Delivery is explicitly in-app only; it does not mean that the employee read the notification. No email, push, or automated retries are added. Prior notifications are not backfilled with invented receipts.
- Small batches select unsent eligible records by deadline priority, and acquire unique keys in consistent order. Concurrent requests may send fewer than the batch maximum; a subsequent explicit dispatch can process remaining records. Existing 500-per-category preview bounds remain. Reminder delivery requires an explicit HR action.
- Employees can view their own recorded delivery attempts through `/api/workflow/reminders/my-deliveries` and the Workflow reminders panel. Admins cannot use that endpoint to read someone else's history. The personal reminder view now reports whether its own eligible reminder has already been sent today. Deleted accounts are excluded from eligibility.
- Refreshed the SQL reference inventory, feature dependency map, and API catalog. All 380 MySQL tables and 40 original SQL files retained without modification.

## Verification
See `verification_phase19/summary.json`, `targeted_results.json`, and logs for actual results of this release. All 123 backend regression scripts completed successfully in isolated SQLite databases. All 26 targeted checks passed including corrective retests. All 73 frontend source syntax checks passed. Previous phase reports are historical evidence only. Targeted tests include concurrent duplicate dispatch, authorization, owner history, batch progress, and rollback after a forced audit failure. Two audit tests initially failed on stale foundation count expectations and passed on retest after correction. Frontend syntax transpilation is not a full production build or browser test.

## Run in staging
1. Extract to a clean test copy without deployment `.env` files. Install the Python server requirements.
2. Run `VERIFY_PHASE19_REGRESSIONS.bat` for isolated SQLite regression scripts.
3. Run `TEST_PHASE19_ISOLATED_MYSQL.bat` with Docker Desktop for disposable MySQL 8.4 tests, including the Phase 19 probe. The launcher creates separate test containers, not production databases.
4. Run `VERIFY_PHASE19_RELEASE.bat --install-frontend` for the consolidated automated gate. This requires network access for npm packages and Docker images. A blocked check is not a pass.
5. Back up production before any migration or deployment. Preserve your existing MySQL volume and configuration. Install missing schema if necessary through the established installer. Verify authenticated browser flows, actual MySQL read/write and concurrency, real AI/SMTP, and hardware separately in staging.

## Remaining scope
167 database foundation tables require further review or implementation; 166 tables lack detectable SQL references. No live MySQL server, full frontend build, browser operation, external AI/SMTP or physical biometric integration was verified here. Docker is unavailable and the offline npm install failed because Vite was not cached. Historical schema hash mismatches and expired-session cleanup are still unresolved. This release does not implement automated background dispatch or retries. No production database was contacted or changed.



---


<a id="guide-products-projects-release-notes"></a>

## Source: `PRODUCTS_PROJECTS_RELEASE_NOTES.md`

# SASS HRM: Connected Overview, Products and Projects

- Dashboard metrics and shortcuts open the real, role-appropriate modules: staff/profile, attendance, leave, recruitment or learning, organization, calendar, reporting, and HR support. The supporting browser test checks the route or action reached.
- Products has a dedicated catalog with code, name, description, category and status. It is separate from the equipment register; the dashboard keeps its equipment preview and Asset Management link.
- Projects has a separate register with an optional employee owner and start/end dates, distinct from Project Timesheets. The two screens link to each other; existing timesheet project names are left untouched and are not re-mapped.
- An HR administrator can add, edit, filter and delete records, and configure categories and a default status in each register. Delete asks for confirmation and archives the record, keeping its code reserved and its audit history intact.
- Both modules are available from Overview and under Employee Services. HR administrators also find the module links in the Administration settings center. Existing staff access to their equipment and timesheets is unchanged.
- The approved borderless White and Blue sign-in is included.

## Updating your existing installation

1. Back up your existing project and database. Stop the SASS HRM frontend and backend.
2. Merge this ZIP's project files into the existing **White and Blue** project folder (the one containing START_LOCAL_DEV.bat). Keep the existing root and server environment files, MySQL volume and any custom deployment configuration. The archive does not contain .env credentials or a database dump.
3. Restart using the existing startup method. Do not run initial setup again, remove volumes, or reset the database. The regular backend startup installs the two new tables without rewriting existing records. If the application's MySQL account lacks CREATE permission, have your DBA run only database/26_PRODUCT_PROJECT_CATALOG_ADD_ONLY.sql on the existing database, then retry startup.
4. Open Overview and select Products or Projects.

Testing used a disposable SQLite database; offline MySQL schema and SQL adapter checks are included. It was not deployed to or run against your live MySQL database.



---


<a id="guide-readme"></a>

## Source: `README.md`

> **Upload audit:** Use **Administration settings → Company setup, HRIS import & upload readiness** to see file types, limits and prerequisites. See [Upload audit release notes](RELEASE_HISTORY.md#guide-upload-audit-release-notes).

**30 November 2026:** See the [current consolidation and regression audit](RELEASE_HISTORY.md#guide-consolidation-audit-2026-11-30) for the unified controls, verification and deployment safeguards.

## Full checked White and Blue release

Start with [the release and update guide](RELEASE_HISTORY.md#guide-full-release-notes) for the borderless signup, first-admin launcher, and safe upgrade steps.

---

## Workspace workflow upgrades

See the [workspace controls and upgrade guide](RELEASE_HISTORY.md#guide-workspace-workflows-release-notes). Migration 29 adds two account-owned view preference tables.

---

## Persistent workspace settings release

See the [database links, update steps and testing guide](RELEASE_HISTORY.md#guide-workspace-persistent-settings-release-notes). Migration 28 adds six workspace tables.

---

## Workspace manual controls release

See the [workspace upgrade and safe installation guide](RELEASE_HISTORY.md#guide-workspace-manual-controls-release-notes). The eight new MySQL tables are additive.

---

## Service Center Plus release

See [what changed, how it was tested, and staging instructions](RELEASE_HISTORY.md#guide-service-center-plus-release-notes).

---

## Consolidation release (based on V9)

See [Consolidation release notes](RELEASE_HISTORY.md#guide-consolidation-release-notes) for the new HR Service Center, Recruitment Workspace, verification and safe deployment steps. No database migration is required for these changes.

---

## 25 November 2026 — Floating AI icon and window

The SASS AI Copilot is now launched from a floating robot icon at the bottom-right of the HRM workspace. Its chat window is non-modal (no overlay/backdrop), desktop-draggable, keyboard-positionable, resizable, expandable and minimizable. The left sidebar and main HRM layout never shrink to make room for the bot. Chat and unfinished forms remain mounted while the window is minimized or while navigating features. Existing GenAI/RAG and confirmed HRM action APIs remain unchanged. See `AI_FLOATING_WINDOW_RELEASE_GUIDE.md` and run `CHECK_AI_FLOATING_BOT.bat` for source-level tests. Full frontend build and browser deployment still require verification.

---

# SASS HRM — SASS INNOVATIONS ENTERPRISE

**24 November 2026 — AI Control Center v2:** The original AI Copilot now provides 73 role-filtered feature guides, nine confirmed and audited own-record operations, published-source lexical RAG, optional external GenAI, personal calendar CRUD and AI admin health monitoring. All other HRM edits/deletes remain in their own permission-checked modules. See [v2 source guide](SASS_AI_COPILOT_GENAI_RAG_INSTALL.md) and [73-feature capability matrix](AI_COPILOT_FEATURE_CONTROL_MATRIX_2026-11-24.csv). No live MySQL, external LLM or complete frontend build was verified.

---


**24 November 2026 — AI Control Center v2:** The original AI Copilot now provides 73 role-filtered feature guides, nine confirmed and audited own-record operations, published-source lexical RAG, optional external GenAI, personal calendar CRUD and AI admin health monitoring. All other HRM edits/deletes remain in their own permission-checked modules. See [v2 source guide](SASS_AI_COPILOT_GENAI_RAG_INSTALL.md) and [73-feature capability matrix](AI_COPILOT_FEATURE_CONTROL_MATRIX_2026-11-24.csv). No live MySQL, external LLM or complete frontend build was verified.

---


**24 November 2026 — AI Control Center v2:** The original AI Copilot now provides 73 role-filtered feature guides, nine confirmed and audited own-record operations, published-source lexical RAG, optional external GenAI, personal calendar CRUD and AI admin health monitoring. All other HRM edits/deletes remain in their own permission-checked modules. See [v2 source guide](SASS_AI_COPILOT_GENAI_RAG_INSTALL.md) and [73-feature capability matrix](AI_COPILOT_FEATURE_CONTROL_MATRIX_2026-11-24.csv). No live MySQL, external LLM or complete frontend build was verified.

---


**24 November 2026 — AI Copilot / GenAI / RAG release:** The existing AI Assistant has been extended with role-scoped navigation for all 73 inventoried feature pages, keyword RAG over published policies and administrator-published knowledge with citations, optional externally configured generative answers, personal read-only record lookups, and two explicitly confirmed and audited self-service actions (leave and Request Desk). The MySQL schema now contains **268** table definitions (+2 additive AI tables). Feature navigation does **not** give the AI autonomous control or full CRUD across all modules. See [AI Copilot installation and security guide](SASS_AI_COPILOT_GENAI_RAG_INSTALL.md). A live MySQL connection, external LLM call, and complete frontend build have not been verified in this environment.

---

**24 November 2026 — Feature audit, consolidation and CRUD upgrade:** The existing 73 frontend pages and 413 API method/path definitions were inventoried and indexed through the centralized Administration settings center. Organization preferences now use one shared editor. The office directory and shift templates/schedules have audited Edit/Delete controls with dependent-record safeguards. Existing employee code editing (e.g. `SASS0047`) is retained. The 266-table MySQL schema remains unchanged, and no live records have been modified. See [Feature consolidation release guide](RELEASE_HISTORY.md#guide-feature-consolidation-deployment-guide) and [full audit report](RELEASE_HISTORY.md#guide-feature-audit-and-consolidation-report). Run `VERIFY_FEATURE_AUDIT_AND_CRUD.bat` for offline regression checks.

---


**23 November 2026 — Employee HRIS directory editor:** The **All employees → Edit** action now supports employee-code changes (for example `SASS0047`), official identity, emails, designation, department, office, work mode, joining date and reporting manager. Account Administration → Edit details also exposes staff code and joining date. HR-only validation, unique-code checks, reason logging, session revocation for email edits, and stable linked database IDs are retained. No live employee data is bundled or modified. [Upgrade and deployment guide](RELEASE_HISTORY.md#guide-employee-directory-code-edit-guide). Run `VERIFY_EMPLOYEE_DIRECTORY_CODE_EDIT.bat` for isolated regression tests.

---

**Branding update · 18 November 2026**

This source distribution is named **SASS HRM — SASS INNOVATIONS ENTERPRISE**.
The login, mobile login, application sidebar, browser title, footer, API display name,
account invitation/reset mail labels and payroll statement heading have been updated.
The prior Saritha merge and Job Description Excel/ATS candidate matching features
remain in the project. Database identifiers, SQL schema, API endpoints, JWT issuer,
existing organization settings, Railway/Vercel configuration and user data are unchanged.

**Schema:** 243 MySQL tables. **For existing installations:** do not run fresh-install
SQL or reset database volumes. The name update itself needs no new migration.
Deploy updated frontend/backend to make the new name visible on a hosted site.
See `SASS_INNOVATIONS_ENTERPRISE_BRANDING_CHANGELOG.md` for exact scope.

---

# SASS HRM Enterprise — Saritha merged release (17 November 2026)

This distribution starts from the newer SASS HRM Enterprise feature/database release and
**retains the uploaded Saritha edition's Railway/Vercel deployment files and MySQL environment compatibility**.

- **241 MySQL tables** (1,986 columns, 274 named indexes, 442 foreign keys); existing data is not included.
- Added candidate search, hiring stage configuration, payroll workbench, biometric attendance options,
  detailed Asset Management, Employee HRIS CSV/XLSX import settings and Expenses & Claims policy/claims workflows.
- Railway app startup reads either explicit `MYSQL_HOST`/`MYSQL_PORT` or Railway MySQL plugin's
  `MYSQLHOST`/`MYSQLPORT` variables. Configure a fresh 40+ character `JWT_SECRET` and permitted `CORS_ORIGINS`.
- Read **`SARITHA_MERGE_DEPLOYMENT_GUIDE.md`** and **`SARITHA_MERGE_COMPARISON_REPORT.md`** before deploying.
- Back up existing MySQL first. **Never run the fresh-install SQL on a populated database** or reset MySQL volumes.
- Several advanced tables are foundations without completed user-facing APIs. Live production readiness remains unverified.

---

# Previous milestone — 237-table database (17 November 2026)

This update adds **20 additive, schema-only operational evidence tables** for
employee records, attendance/leave approvals, payroll ESI/PF reviews, recruitment
assessments, asset acknowledgements, and HR Data Quality import exceptions.

- Current schema: **237 tables, 1,962 columns, 271 named indexes, 436 foreign keys**.
- Existing MySQL (only after backup): `database/18_ADDITIONAL_OPERATIONAL_EVIDENCE_ADD_ONLY.sql`.
- New empty database only: `database/02_FRESH_INSTALL_ALL_IN_ONE.sql`.
- Verification: `CHECK_ADDITIONAL_MYSQL_EVIDENCE.bat` (add `/LIVE` to check a running MySQL service).
- Upgrade instructions: `MYSQL_237_TABLE_UPGRADE_GUIDE.md`.
- **No candidate records preloaded**; no live data was modified.
- These new tables do not yet have corresponding CRUD screens, APIs or automation.

Do not reset MySQL volumes. The previous release notes follow for historical context.

---

# Previous release: Asset Management — inventory and inspections (16 November 2026)

> **HR Data Quality Center Import Settings (November 16, 2026):** The administrator-only data-quality page now includes a reviewed employee CSV/XLSX import with saved column mapping, duplicate strategy, date and worksheet settings, strict row validation, preview confirmation, import history, and inactive-account creation. It never overwrites existing employees. See [HR Data Quality Import Upgrade Guide](RELEASE_HISTORY.md#guide-hr-data-quality-import-upgrade-guide).

That release contained **217 tables** (1,784 columns). The Asset Management module now uses
`asset_profiles` and `asset_inspections` for full descriptions, vendor/warranty information,
condition checklists and maintenance requests, with administrator-only modifications and audit records.
See `ASSET_MANAGEMENT_UPGRADE_GUIDE.md`. Upgrade SQL: `database/16_ASSET_MANAGEMENT_PROFILES_INSPECTIONS_ADD_ONLY.sql`.
**Back up before upgrading; never reset MySQL volumes.** Previous 213-table release notes below are historical.

---

# Current MySQL database extension — 213 tables (16 November 2026)

SASS HRM now includes a 20-table add-only operational-controls migration:
`database/15_ADDITIONAL_CONTROL_TABLES_ADD_ONLY.sql`. The full database schema
contains **213 tables, 1,737 columns, 227 named indexes and 377 foreign-key
relationships**, with zero preloaded candidate records. Existing employee and
payroll data are not changed by simply extracting this release.

For a backed-up **existing 193-table** installation, review and apply migration
15 only, then run `CHECK_CONTROL_MYSQL_EXTENSION.bat /LIVE` for read-only
schema verification. For a **new empty database**, review
`database/02_FRESH_INSTALL_ALL_IN_ONE.sql` instead. Never delete MySQL volumes.

The newest 20 tables do not have corresponding operational UI/API workflows;
the same is true of 75 earlier foundation tables. Full MySQL execution and
end-to-end browser behavior have not been independently verified.
See `database/README.md` and `docs/DATABASE_CONTROL_EXTENSION_213.md`.

---

# SASS HRM Enterprise — MySQL 193-table extension (historical)

Database-only addition: `database/14_REVIEW_AND_PLANNING_TABLES_ADD_ONLY.sql` adds 20 tables
(4 each for employee operations, attendance/leave, payroll review, recruitment,
and compliance/services). The authoritative schema now contains **193 tables,
1,539 columns, 187 named indexes and 311 foreign-key relationships**.

This does **not** create new UI pages, API routes, permissions or automatic workflow processing.
Do not grant application access to these tables before implementing server-side role checks,
validation, audit logging, retention rules, and (where needed) confidential data protection.

**Existing MySQL**: Back up and test restoring it. Review and run *only*
`database/14_REVIEW_AND_PLANNING_TABLES_ADD_ONLY.sql` against an existing, verified
**173-table** SASS HRM schema. Run earlier migrations in order if missing. The migration
has only `CREATE TABLE IF NOT EXISTS` statements; it does not delete, seed, alter or
clear existing records. MySQL DDL is not transactional: interrupted execution may be
partial. `IF NOT EXISTS` alone does not repair schema drift.

**New empty MySQL**: Review `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` and apply it
only to a **new, empty** database. It includes no candidate, salary, employee or sample records.

**Verification**: Run `CHECK_PLANNING_MYSQL_EXTENSION.bat` for offline checks,
`CHECK_PLANNING_MYSQL_EXTENSION.bat /LIVE` for read-only live schema checks.
No production deployment or actual MySQL execution is claimed.

---

# Historical MySQL release — 173 tables (November 16, 2026)

This package includes 20 additional operational database foundations on top of the previous 153-table schema: **173 tables / 1,343 columns / 147 named indexes / 252 foreign keys**. See [current database instructions](../database/README.md). The new tables do not activate new screens or payroll integrations, and existing customer data is not changed until you choose to run the additive migration. Fresh installations begin with **zero candidate records**.

---

# Historical release notes — Advanced MySQL Schema Expansion (133 tables)

The MySQL schema now includes 15 additional, non-destructive **data foundation** tables, raising its total to 133. See `database/README.md` and `docs/ADVANCED_HR_MYSQL_EXPANSION_2026_11_16.md`. **These tables do not add functional screens or automated integrations.** Existing candidates remain zero-preloaded. Preserve the MySQL volume and back up before upgrading.

---

# Current release: EMPTY candidate database (November 2026)

**No candidate Excel workbook or 7,435-row MySQL seed is shipped in this release.**
Fresh installations have **zero candidates**, while all candidate search, Excel upload,
CRUD, filtering, sorting, hiring stages, job-opening records and other HRM modules remain.
The previously bundled 29 job-role suggestions have been removed. The candidate role dropdown derives only from records in MySQL and shows 0 when empty.

**Existing MySQL data is never silently erased by installing this ZIP.** To intentionally
clear your existing library, sign in as HR admin, open **Talent Management → Candidate
Search & Database → Clear all candidates**, review the preview, back up MySQL, enter a
reason and type `CLEAR ALL CANDIDATES`. The operation refuses to delete linked
interviews or recruitment activity. Review the instructions in
`docs/EMPTY_CANDIDATE_LIBRARY.md` before using it.

To import your next workbook, use the in-app upload or pass the explicit path to
`IMPORT_CANDIDATES_TO_MYSQL.bat`; there is no default workbook.

---

> **Payroll Workbench safe deletion (November 13, 2026):** HR administrators can delete salary packages, monthly adjustments, and Draft/Reviewed payroll runs after supplying a reason and typing `DELETE`. Published payroll runs and historic employee payslips are protected. See [Payroll Delete Feature](PAYROLL_WORKBENCH_DELETE_FEATURE_2026_11_13.md) and run `CHECK_PAYROLL_DELETION.bat`. Existing production data is never deleted by installation alone. Backup the MySQL database before upgrading.

> **Candidate Excel Sheet Removal (November 12, 2026):** Administrators can now remove an uploaded Excel workbook from **Candidate Search & Database → Import history** without deleting its MySQL candidate records, or deliberately delete the selected import and its associated candidates after typing `DELETE`. Existing hiring references block bulk deletion. Backup first; the feature does not automatically delete any customer data. See [Candidate Excel Removal guide](V5_0_CANDIDATE_EXCEL_REMOVAL.md). The updated backend applies one additive metadata column migration to existing MySQL installations.

> **2026-11-10 candidate-search audit:** Fixed descending original Excel-row sorting, literal `%`/`_`/`!` search handling, malformed XLSX errors (422 instead of 500), and the duplicate Refresh control. Candidate Search now responds to the application-wide **Refresh data** button. Run `CHECK_FULL_SYSTEM_AUDIT.bat` and `CHECK_CANDIDATE_LIBRARY.bat` to rerun source/API/data tests. Full browser builds and live MySQL deployment must still be verified on your own configured environment; see `docs/V4_9_1_CANDIDATE_AUDIT_FIXES.md`.

> **v4.8 Candidate Database:** Added 7,435-row source workbook, authenticated candidate-library page with MySQL-backed Excel import, full original-workbook archive, skills/education/role filters, sorting, editing, creation and deletion. Follow [v4.8 candidate deployment instructions](V4_8_CANDIDATE_LIBRARY_IMPORT_AND_SEARCH.md), run `CHECK_CANDIDATE_LIBRARY.bat`, and back up the existing database before upgrading. The workbook is included but **not loaded into your live MySQL database until you import it**.

> **Signup settings enhancement:** The `/sign-in` page now has **Create Employee / HR / Admin account**, plus administrator-controlled public signup settings, MySQL persistence, HR approval, role-specific restrictions and expired-request handling. **Read [SIGNUP_INSTALL_GUIDE.md](RELEASE_HISTORY.md#guide-signup-install-guide) before deploying to an existing database.** Backup first; never reset live MySQL volumes.

> **v4.5.0:** Account Security Center and admin sign-in review added. For existing MySQL databases, preserve data and complete a backup-first schema repair; see `docs/V4_5_ACCOUNT_SECURITY_CENTER.md`.

> **v4.4.0 Profile Editing & Photo Upgrade**: See `docs/V4_4_PROFILE_PHOTOS_AND_EDITING.md` for profile-photo upload/delete, safe optional-profile reset and additive MySQL migration.

> **v4.3.1 reliability update:** Shared 25-second API timeout, clearer session expiry and connection warnings across frontend pages; 72 individual URLs (as of v4.6) and the single **Refresh data** button retained. See `docs/V4_3_1_CROSS_MODULE_RELIABILITY.md`. This release requires live browser and MySQL testing before production.

> **v4.3.0 employee performance upgrade:** Private/shareable evidence portfolio and auditable goal check-in journal. See `docs/V4_2_PERFORMANCE_EVIDENCE_GOAL_JOURNAL.md`. Run `CHECK_PERFORMANCE_V42.bat` to check source workflows.

> **v4.0.0 performance upgrade:** Development plans with milestones and role-scoped manager feedback requests have been added. See `docs/V4_0_EMPLOYEE_PERFORMANCE_DEVELOPMENT.md`.

**v3.9 Employee Performance Upgrade:** New review cycles, self-assessments, human manager evaluations, employee acknowledgements and 1:1 check-ins. See `docs/V3_9_EMPLOYEE_PERFORMANCE_UPGRADE.md`.

# SASS HRM Enterprise v3.9.0 — HR Data Quality and Follow-Up

New: administrator-only Data Quality Center at `/people/data-quality-center`: six read-only diagnostics, four saved threshold settings, assigned human reviews, audit records, filters and formula-safe CSV export. Run `CHECK_DATA_QUALITY_V38.bat` and see `docs/V3_8_DATA_QUALITY_UPGRADE.md`. Existing source records are never auto-edited and no legal compliance certification is implied.


New route: **`/workspace/global-search`**. Search live HR records by authorized account scope in People, Tasks, Leave, Helpdesk, Expenses, Policies, Announcements, Recruitment and Request Desk. Each result opens the respective existing module. HR managers see only their direct team for workforce search; sensitive HR tickets and expense records remain personal except for admins. Leave reasons, confidential messages, salaries and passwords are not returned. Up to eight private search presets per employee are saved to a new **additive** MySQL table. Find records from the header or Ctrl+K; the single top-bar **Refresh data** remains.

On Windows, run `CHECK_GLOBAL_SEARCH_V37.bat` and `START_DOCKER_FULL.bat`. See [`docs/V3_7_GLOBAL_HR_SEARCH.md`](V3_7_GLOBAL_HR_SEARCH.md) for safe upgrade steps and verified limitations. **Back up MySQL, preserve existing `.env` settings and Docker volumes, and do not run fresh-install SQL on an existing database.** Live Docker/MySQL/browser checks remain necessary.

---

# SASS HRM v3.6.0 — Workforce Planner and HR Task Templates

Two dedicated, permission-scoped pages were added: approved-leave coverage planning and reusable HR task templates. See `docs/V3_6_WORKFORCE_PLANNER_AND_TASK_TEMPLATES.md` for the safe upgrade procedure, database changes, verified tests and remaining limitations. Keep your existing private credentials and MySQL volume; never run fresh-install schema on populated data.

**v3.5.0 workflow reminders:** See [`docs/V3_5_WORKFLOW_REMINDERS.md`](V3_5_WORKFLOW_REMINDERS.md). This release adds a role-scoped reminders center, manual in-app delivery, once-per-day deduplication and dispatch audit records. It does not automatically approve HR requests or send emails. Keep MySQL volumes and private `.env` files when upgrading.

**v3.4 administration settings upgrade:** The new admin Settings Center links to existing HRM configuration pages; Talent & Employee Services Settings saves 22 validated values across recruitment, onboarding, HR service cases, HR tasks, offboarding, documents, assets and policies. See `docs/V3_4_ADMIN_SETTINGS_AND_QA.md`. Settings are advisory: they do not automate payroll, case closure, retention or HR decision-making.

## v3.2.0 Compensation Settings and Review UX

Added a separate administrator-only **Compensation settings** page (`/compensation/organization-settings`) for 11 database-backed guidance fields covering attendance, shift duration, timesheets, leave notice, expenses, benefits, payslips and payroll review cutoff. Existing compensation modules now display contextual workflows rather than repeating the same generic summary. This does not enforce statutory tax, salary, paid breaks, insurance coverage or attendance corrections automatically. Run `CHECK_COMPENSATION_SETTINGS.bat` for isolated tests; see `docs/V3_2_COMPENSATION_SETTINGS.md` for safe upgrades.

# Latest release: v3.1.0 — My Requests & personal shortcuts

**New:** Read-only employee-specific activity timeline across leave, HR helpdesk, expenses, attendance corrections, offboarding, work arrangements, Request Desk and assigned HR tasks; filters, pagination, authenticated CSV export, and up to eight saved quick links. Each module still has its own page and URL. See [v3.1 upgrade guide](V3_1_SELF_SERVICE_HUB.md). An additive `employee_workspace_shortcuts` MySQL table is created automatically. No existing employee or payroll data is replaced.

# Latest release: v3.0.2 — individual module URLs, navigation and refresh

**v3.0.2 navigation release:** Every HRM module and settings feature now has its own shareable browser URL, with reload-at-same-page behavior, Back/Forward, and right-click/Open in new tab sidebar links. The top bar has separate **Refresh data** and **Reload page** actions. Use `CHECK_PAGE_NAVIGATION.bat` and see [`docs/V3_0_2_SEPARATE_PAGES_AND_REFRESH.md`](V3_0_2_SEPARATE_PAGES_AND_REFRESH.md). This is a client-side routing update only: it does **not** reset MySQL, replace backend JWT rules, or create separate standalone HTML files for each screen. Full Docker/browser verification is still needed.

# Previous release: v3.0.1 — maintenance and compatibility corrections

**v3.0.1 audit/compatibility patch:** See [`docs/V3_0_1_FULL_PROJECT_AUDIT.md`](V3_0_1_FULL_PROJECT_AUDIT.md). Fixes the MySQL attendance approval label, distinguishes local development checks from distributable ZIP checks, and adds missing regression suites. Run `CHECK_V3_0_1_FIXES.bat` before Docker startup.



**New:** Role-scoped action dashboard, notification inbox (archive/restore, mark all read, saved preferences), and HR-only workflow settings (helpdesk target days, task/onboarding warning windows and organization notice). Existing HRM modules and account security remain unchanged. See [v3.0 release notes](V3_0_ACTION_CENTER_AND_WORKFLOW_SETTINGS.md). Run `CHECK_WORKSPACE_V30.bat` for isolated API and package tests; the full production frontend build and live Docker checks still need to run in your environment.

**v2.9.0 — Profile Settings & Management:** Personal professional profiles, optional staff directory visibility, HR-only profile overview, and audited HR approval/rejection of official name-correction requests. See [`docs/V2_9_PROFILE_MANAGEMENT.md`](V2_9_PROFILE_MANAGEMENT.md) and run `CHECK_PROFILE_MANAGEMENT.bat` to verify isolated permission and persistence tests. No existing MySQL employee data should be reset.

**v2.8.1 Talent workspace update:** Search/stage filters, authenticated talent panels, candidate/template/task edit dialogs, archived template restoration, and isolated access-control regression tests. See [`docs/V2_8_1_TALENT_FEATURES_AND_QA.md`](V2_8_1_TALENT_FEATURES_AND_QA.md). On Windows, run `CHECK_TALENT_WORKFLOWS.bat` after installing Python backend dependencies.

**v2.7 update:** Read `docs/V2_7_CALENDAR_WORKSPACE_UX.md` for the private personal calendar, live setup checklist, improved dashboard empty states, and developer readiness diagnostics. Existing MySQL volumes are preserved; do not run fresh-install setup against existing employee data.

**v2.6.0 organization settings upgrade:** See [`docs/V2_6_ORGANIZATION_SETTINGS.md`](V2_6_ORGANIZATION_SETTINGS.md) for organization setup, office management, security and migration notes.

**v2.5.0 account administration and JWT security upgrade:** See [`docs/V2_5_ACCOUNT_ADMINISTRATION.md`](V2_5_ACCOUNT_ADMINISTRATION.md). Adds administrator-created accounts, role changes, token revocation, developer-grant management, secure password recovery, server-side logout, and audit logging. Existing HRM modules and MySQL volumes are preserved; no passwords are hard-coded into the ZIP.

**v2.4.0 upgrade (new exports and safe distribution):** See [`docs/V2_4_SECURITY_EXPORT_RELEASE.md`](V2_4_SECURITY_EXPORT_RELEASE.md). This ZIP omits credentials and Windows-only dependencies. Fresh installs run SETUP_SASS_HRM.bat. Existing deployments must preserve credentials and MySQL volume outside the upgrade archive; exposed secrets must be rotated separately. Two role-scoped CSV exports are available.

# SASS HRM v2.3 — MySQL connection diagnostics and HR setup improvements
**Upgrade note (v2.3):** See `docs/V2_3_CONNECTION_DIAGNOSTICS.md`. If the dashboard shows SQLite, run `DIAGNOSE_CONNECTION.bat`; the backend you are viewing may be an older test instance. Updated Company setup blocks MySQL-unverified profile saves and employee import, exposes the backend release version, and links to unfinished setup sections. No existing MySQL records are removed. Use original `.env` files and Docker database volume when upgrading.


**Recommended local launch:** After installing Docker Desktop and configuring a fresh instance with `SETUP_SASS_HRM.bat`, run **`START_DOCKER_FULL.bat`** to launch the MySQL, FastAPI, and built React frontend containers together. On a new empty MySQL database only, create your first administrator using `CREATE_ADMIN.bat` (uses the running Docker API container; no Windows Python needed). Open **http://localhost:5173**. Run **`VERIFY_DOCKER_FULL.bat`** for health/proxy/schema checks, **`BACKUP_MYSQL.bat`** for a binary-safe backup, and **`VERIFY_EVERYTHING.bat`** for isolated API tests and a real frontend build.

**Existing deployments:** Keep the same persistent Docker volume and previously generated `.env` and `server/.env`; never rerun first-time setup, never reset passwords, and never use `docker compose down -v`. Back up and test restoration before making changes. The v2.4.0 distribution contains no `.env` files, secrets, databases or bundled `node_modules` (older v2.3.0 ZIP copies may contain exposed secrets).

Read **[Docker and MySQL stability notes](V2_2_DOCKER_MYSQL_STABILITY.md)** for operating instructions, troubleshooting and verification limits. This is a local development stack, not a certified production HR/payroll service.

---

# SASS HRM Enterprise v2.1 — Demo design + all-module UI usability

This edition retains the original 40 SASS demo screens and their white/lavender/violet design while improving shared data tables, validation, keyboard usability, and API refresh behavior across the real SASS HRMS. It preserves the no-demo-data organization setup, administrator/developer permissions, and the existing People, Talent, Compensation, Culture, Payroll, Employee Services and AI modules.

**Full upgrade, tests, limitations, and safe Windows setup:** [`docs/V2_1_DEMO_DESIGN_AND_FEATURE_UPGRADE.md`](V2_1_DEMO_DESIGN_AND_FEATURE_UPGRADE.md). `VERIFY_EVERYTHING.bat` now includes v2.1 UI checks; `CHECK_ALL_SCREENS.bat` adds a read-only MySQL-backed browser audit when configured locally.

**This is not a certified live HR/payroll deployment.** Browser builds and MySQL deployment tests remain required.

---

# SASS HRM Enterprise v1.9 — Culture Operations

Read `docs/V1_9_CULTURE_WORKFLOWS_QA.md` for changes, verification and production limitations.

# SASS HRM Enterprise v1.8 — Compensation Operations

**New:** Compensation Operations panels, HR-reviewed expenses and benefits, Monday-based timesheet reporting, payroll-readiness checks, leave quota safeguards, shift/approved-leave conflict checks, custom leave category support and improved salary entry. Existing Talent, People, Culture and Admin/Developer modules remain.

For detailed implementation scope, migration notes, tests, access controls and exclusions, see [`docs/V1_8_COMPENSATION_WORKFLOWS_AND_QA.md`](V1_8_COMPENSATION_WORKFLOWS_AND_QA.md). For a new database use the standard setup process. For an existing database, **back up your real MySQL data and keep your existing secret `.env` files in their secure location**. Start the upgraded backend and run `CHECK_COMPENSATION_MYSQL.bat`. This release does not restore demo data or preset passwords.

**Verification:** Eight backend test scripts passed against isolated test SQLite. React TSX parsing succeeded. Live MySQL, the full npm/Vite build, mobile/browser flows and payroll compliance still require verification.

---

# SASS HRM Enterprise v1.7 — Talent Operations

**New:** Candidate activity, onboarding templates, support triage/targets, private Request Desk messages, offboarding clearance, task comments, and interview overlap prevention. The existing SASS HRM real-organization setup is retained; **no demo accounts or sample employee records are seeded**.

Read `docs/V1_7_TALENT_WORKFLOWS_AND_QA.md` for a module-by-module change log, MySQL migration instructions, permissions, tests and limits.

For an existing company database, **back up MySQL first, keep your real `.env` secure, restart the backend so the six additive tables are created, then run `CHECK_TALENT_MYSQL.bat`**. For a new installation, follow the original setup order below.

---

# SASS HRM Enterprise v1.5 — People, Talent, Compensation & Culture

**Upgrade from v1.4.** This edition keeps all existing SASS HRMS/HRIS modules, the white/lavender/violet palette, SASS Admin & Developer console, production-oriented MySQL setup and no-demo-data behavior. It adds **Career Development, Employee Voice, Discipline & Conduct, and Request Desk** workflows with connected React screens, protected FastAPI routes, and eight additive SQL tables. The dashboard and sidebar are organized around the four requested solution areas.

**Important scope and security details:** [v1.5 module map, upgrade instructions and safeguards](MODULES_AND_SECURITY_v1.5.md). Employee relations cases are sensitive; do not use these case records with live employee data before an independent privacy/security/HR legal review. Full frontend browser build and real MySQL startup were unavailable in this environment.

# SASS HRM Enterprise v1.4 — Demo Theme Parity Edition

This release preserves the integrated real-organization v1.3 backend, admin/developer roles, MySQL configuration and feature screens. It restores the reference demo's white + indigo/violet UI across the entire frontend. **No demonstration accounts, seeded employee data or fake payroll entries have been reintroduced.**

See `docs/DESIGN_PARITY_AND_FEATURE_AUDIT.md` for the precise comparison and scope.

# SASS HRM Enterprise — SASS Suite v1.3 (Demo Feature Merge + UI Redesign)

A SASS-branded HRMS/HRIS application with **empty, organization-owned MySQL data**, React/TypeScript frontend, FastAPI backend, account provisioning, employee self-service, attendance, leave, recruitment, task management, HR helpdesk, reporting and controlled payroll reference calculations. There are **no default users, shared passwords, example employees, sample company policies, sample departments, or synthetic payroll rows** in a fresh database.

## Initial Windows setup (clean installation)

Requirements: Python 3.11+, Node.js 20+, Docker Desktop with MySQL 8.4 image access. Extract to a new directory; do **not** overwrite your previous project or MySQL volume.

1. Run **`SETUP_SASS_HRM.bat`**. It creates separate, cryptographically random database credentials and JWT signing key in ignored local `.env` files. It refuses to overwrite existing configuration.
2. Run **`START_DOCKER_FULL.bat`** and wait for the API and MySQL to be ready.
3. Run **`CREATE_ADMIN.bat`**. Enter your work email, display name, employee code, and office location, then choose your own password at the hidden prompt. It works **only if the employee table is empty**. No default admin exists.
4. Open `http://localhost:5173` and sign in with the administrator account you created.
5. In Organization, create departments, holidays and announcements. In Leave Management, add the organization's leave categories and approved entitlements. In Policies, add approved handbook documents. In Employee HRIS, create employee profiles.
6. Before sending invitations, edit `server/.env` and supply `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`. The invitations API uses TLS SMTP and **never sends an activation token to the browser**. Then use Account Provisioning to email invitation tokens to your staff.

### Key entry points

- Frontend: `http://localhost:5173`
- Backend health: `http://localhost:8000/api/health`
- OpenAPI docs (local): `http://localhost:8000/docs`
- Database check: `CHECK_MYSQL.bat`
- Connection check: `CHECK_CONNECTION.bat`
- Backend isolated clean-install tests: `scripts/test-backend.ps1`
- Backend + frontend build: `VERIFY_EVERYTHING.bat`

MySQL Workbench (Docker default): host `127.0.0.1`, port `3307`, database `sass_hrm`, account `sass_hrm_app`, password from the **locally generated** `server/.env`. Avoid committing secrets. MySQL schema is in `server/mysql_schema.sql` and is installed automatically when the backend first connects.

### Existing installations

**No user data is automatically deleted or imported.** This ZIP is a new empty installation. The prior MySQL volume and demo projects are left intact; do not re-use that volume if you do not want those records. Back up any existing organization records before manually migrating. The former synthetic seed SQL and legacy SQLite import tool are excluded.

## Modules retained

Employee HRIS / organization chart, account and invitations management, leave and policy approvals, attendance and correction approvals, shift calendar, timesheets, recruitment ATS and interviews, onboarding/offboarding, goals and reviews, training, HR helpdesk and conversation threads, HR tasks and consolidated approval inbox, expenses, assets, document metadata, benefits, surveys, workforce analytics, and role-scoped HR assistant.

Reference tax calculators (India 2026–27, UK 2026–27, US 2026 federal single filer) and India payroll workbench remain for **estimation and manual review only**. Payroll publication is **disabled unless** `PAYROLL_PUBLICATION_ENABLED=1` is explicitly configured following finance/legal verification; it is not a bank-transfer or government-filing facility. No real payout or statutory filing is made. Legacy manual payslip entry is retired; the historical payslip archive is restored as read-only, and current approved statements remain in the payroll workbench.

### File upload setup and validation

See [`docs/FILE_UPLOAD_QA_AND_SETUP.md`](FILE_UPLOAD_QA_AND_SETUP.md) for the profile photo upload, employee CSV import and private encrypted document vault workflows, setup and limitations. The Settings Center now links to the vault and reports whether the secure upload prerequisites are ready. **Do not overwrite the encryption key for an existing vault.**

### Security and deployment limitations

This is a **deployment-oriented foundation, not a production-certified HR platform**. The bundled password-based authentication and role checks are not substitutes for SSO/MFA, security review, penetration testing, access reviews, encrypted backups, managed secrets, audited storage, privacy compliance, incident response, monitoring or disaster recovery.

The secure document vault UI is restored. **New installations generate a vault encryption key during setup and include a private-network ClamAV scanner container**. Existing installations still require manually configuring `VAULT_FERNET_KEY` and reachable ClamAV (`VAULT_AV_HOST`, `VAULT_AV_PORT`); uploads and downloads fail closed when either is missing or unavailable. With those prerequisites, each upload is malware-scanned and Fernet-encrypted before storing the ciphertext in the database; the owner or authorized HR can access it. Historical unencrypted blobs cannot be downloaded through this API. This is a development implementation, not enterprise DLP, key rotation, malware assurance, retention, access governance or compliance certification. Metadata-only registration remains available. Do not store sensitive personnel records, medical information or regulated payroll/identity information before independent security/legal review and deployment hardening.

The read-only AI assistant does not autonomously approve hiring, payroll or termination decisions; any configured external LLM requires a data processing/privacy review. The application has no preinstalled official SASS HR policies or company payroll regulations. Local legal and tax expertise must validate all country/state statutory calculations before live use.

## Merged feature scope and design

- Original v1.0 MySQL demo routes and HR functionality are retained through v1.2 where compatible, including recruitment, leave, timesheets, attendance, goals, training, helpdesk, expenses, onboarding, offboarding, benefits, surveys, approvals, and tax/payroll estimate workflows.
- Restored **read-only payslip archive** and **secure document vault** navigation; no sample credentials, demo-data importer, legacy unsafe manual payslip writer or automatic synthetic seeding.
- SASS blue / white visual system: responsive grouped navigation, clearer module families, polished headers, and unified component accents.
- Data loading in the payroll and operations modules uses the same Vite `/api` proxy as the main React app, avoiding direct browser calls to `localhost:8000` in development.
- For a module-by-module breakdown and secure vault prerequisites, see `docs/MERGE_AND_DESIGN_GUIDE.md`.

## QA completed here

- Clean no-seed startup against isolated test-only SQLite storage; initial admin creation; second bootstrap rejected.
- No access via prior default credentials; actual admin login; scoped employee account; SMTP-only invitation API with no returned token; one-use account activation; role-based denial; document upload fail-closed.
- Frontend TypeScript/TSX syntax parsing; Python compile checks and merged release role/security integration tests.

**Not yet verified here:** actual MySQL 8.4 Docker startup, full `npm run build`, browser interactions, actual SMTP provider delivery, or production compliance/security. Use the supplied scripts on Windows before any real operational rollout.


## SASS administrator and developer diagnostics

For a new empty database, start the full Docker stack before running `CREATE_ADMIN.bat`. It creates one HR administrator with the email supplied at the prompt. It does not grant developer diagnostics. See [administrator setup](ADMIN_DEVELOPER_SETUP.md).

The Developer console is shown only for users with a database-backed developer grant, and the server independently checks the grant on every diagnostics request. An ordinary employee or manager receives HTTP 403 even when manually calling the API. This grant does **not** provide a second shared login or unreviewed privilege escalation.

**Security:** Do not reuse any password posted in a chat. Change it to a new unique password during creation. Do not use this development build with production payroll data until the deployment and compliance reviews are complete.

If the database already contains employees, the first-admin bootstrap correctly refuses to run. No existing accounts are overwritten; account changes must follow an authorized migration process.

## Release 1.3 checklist

1. Run `scripts/test-backend.ps1` (includes clean-install, developer authorization, encrypted-vault merge tests, and the role-based route audit).
2. Run `VERIFY_EVERYTHING.bat` on Windows after installing Node.js and dependencies.
3. For encrypted document uploads, follow `docs/MERGE_AND_DESIGN_GUIDE.md` and validate the scanner, key custody, backup/recovery, access logs and retention plan.
4. Run `CHECK_MYSQL.bat` and test an authorized manager and employee with locally created accounts. No demonstration users are available.

## New in SASS HRM v1.6 — Company setup & workforce onboarding

The new **Company setup & import** screen appears under People Management for HR administrators. It supports editing the real company profile, viewing configuration readiness, downloading an employee CSV template, validating staff data against configured departments, and committing an all-or-nothing import to the application database. Imported accounts remain pending until an authorized HR administrator sends a secure, one-time invitation using your configured SMTP service. No synthetic people are created.

**Database verification:** Run `VERIFY_LIVE_MYSQL.bat` after startup. It fails if the active backend reports SQLite; SQLite is allowed solely in isolated test executions. If the Developer Console says SQLite while the production workspace is intended to use MySQL, stop that old test backend and start the actual MySQL-configured service.

**Development QA:** `scripts/test-backend.ps1` now includes `organization_setup_test.py`; run `VERIFY_EVERYTHING.bat` for backend tests plus the real React build. Read `docs/V1_6_REAL_HRM_UPGRADE_AND_QA.md` for screenshots mapped to functionality, setup order, CSV specifications and unverified prerequisites. Database schema includes the new additive `organization_profile` table and does not delete or replace your existing staff records.

## v2.0 — Employee Services workflow upgrade

This release adds durable asset returns/transfers/repairs, restricted document metadata review
with expiry history, an HR Employee Services review queue, stored account display preferences
and accurate AI capability status. The existing modules and real-organization (no demo-data)
setup remain intact. See [`docs/V2_0_EMPLOYEE_SERVICES_QA.md`](V2_0_EMPLOYEE_SERVICES_QA.md).

After a database backup, start MySQL and the backend; run `CHECK_EMPLOYEE_SERVICES_MYSQL.bat`
and `VERIFY_EVERYTHING.bat`. No real `.env`, password or employee database is packaged.
**Do not use this build with sensitive production data until live MySQL, full browser,
backup/restore, operational security and payroll compliance checks have passed.**

## Complete MySQL database coverage (schema patch)

The updated SQL inventory is in [`database/README.md`](../database/README.md). It contains 86 application tables, a MySQL Workbench import file, `CHECK_FULL_MYSQL_SCHEMA.bat` (read-only verification), and `INSTALL_FULL_MYSQL_SCHEMA.bat` (explicitly confirmed additive install). This patch adds the previously missing `compensation_workflow_settings` table; it does not replace current HR/payroll data. Back up before applying it.

## Candidate Search + complete MySQL Excel data package

**CURRENT CLEAN RELEASE:** Prior candidate workbook and SQL seed were removed. You can add applicants or upload a NEW Excel workbook in Candidate Search; see `docs/EMPTY_CANDIDATE_LIBRARY.md`. No job-role suggestion list is preloaded. Candidate and job-role counts start at zero for new databases.

## Live verification for MySQL, secure uploads, payroll and browser delivery (11 Nov 2026)

Run `START_DOCKER_FULL.bat`, then `VERIFY_DOCKER_FULL.bat`, and then **`VERIFY_FOUR_LIVE_AREAS.bat`** on the Windows host running SASS HRM. The new verifier checks live MySQL/API connectivity, HTTP frontend delivery, and—when you log in—protected employee, payroll and settings endpoints. A temporary encrypted vault upload/download/delete can be tested by opting in at the prompt. The browser still needs human click-through verification and payroll still needs a controlled dry-run. See `docs/LIVE_FOUR_AREAS_VERIFICATION.md` for instructions and limitations. Database data volumes and security requirements are retained.

### HR-managed official work details editing (2026-11-14)

HR administrators can now edit employee code, official name, work email, department, designation, office, work mode, and joining date directly from **My profile → Official work details**. Role remains restricted to Account Administration; all changes are validated and audited. See `docs/OFFICIAL_WORK_DETAILS_EDITOR_2026-11-14.md` and run `VERIFY_OFFICIAL_WORK_DETAILS_EDIT.bat` for isolated regression checks.


## Biometric and manual attendance extensions (v5.2)

Open **Compensation → Time & attendance** for HR-managed manual attendance, consented photo check-ins, and fingerprint/iris device gateway status. Photo and device attendance are disabled until explicitly configured. No biometric fingerprint or iris templates are stored in MySQL. See [ATTENDANCE_BIOMETRIC_INSTALL_GUIDE.md](RELEASE_HISTORY.md#guide-attendance-biometric-install-guide) for privacy/security setup and the on-site hardware test plan. Existing candidate preload remains empty by default.

### Country tax calculator (November 2026)

The global tax calculator offers illustrative salary income-tax estimates for India, United Kingdom, United States, Australia and United Arab Emirates, with country-specific status selections, progressive band details and CSV export. It does not perform statutory payroll withholding. See `COUNTRY_TAX_CALCULATOR_INSTALL_GUIDE.md` and run `CHECK_COUNTRY_TAX_CALCULATOR.bat` for its test suite.

## Payroll workbench control upgrade (2026-11-16)

The India payroll simulation now includes HR-only preflight readiness, warnings for missing active salary packages, editable Draft-period adjustments, explicit draft recalculation, out-of-date snapshot checks, documented review checklists/notes, optional two-person approval, correction history, net-pay variance review and personal CSV statement export. See `PAYROLL_WORKBENCH_UPGRADE_GUIDE.md`. Published payroll is immutable. Bank transfers and statutory filings remain **unimplemented**.


## Complete MySQL schema (117 tables)

The bundled `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` has been synchronized to `server/mysql_schema.sql` (117 tables / 813 columns). Run `CHECK_ALL_MYSQL_FEATURES.bat` for read-only source checks; run `CHECK_ALL_MYSQL_FEATURES.bat /LIVE` with the Docker stack running for a full MySQL table/column/index/foreign-key audit. For existing databases, back up first and use the approved additive installer, not fresh-install SQL. No candidate Excel data is preloaded. Details: `database/README.md`.

## Hiring-stage requirements and settings
Recruitment ATS > Hiring layout contains 7 configurable stage windows.
HR administrators can edit stage checklists, instructions, reviewer permissions,
review targets and minimum note length within each window; the server enforces
these controls. Existing job-specific requirements remain available.
For an existing MySQL deployment run the **add-only** migration
`database/11_HIRING_STAGE_SETTINGS_ADD_ONLY.sql` after backup, then follow
`docs/HIRING_STAGE_SETTINGS_UPGRADE_2026_11_16.md`.

### MySQL workflow expansion (153-table release)

The database now includes 20 additional **schema-only** workflow tables for
employee reviews, attendance/leave exceptions, payroll reconciliation,
recruitment reviews and data governance. The additive migration is
`database/12_ADDITIONAL_WORKFLOW_TABLES_ADD_ONLY.sql`; the full fresh-install
schema is `database/02_FRESH_INSTALL_ALL_IN_ONE.sql`. See
`docs/WORKFLOW_MYSQL_20_TABLES_2026_11_16.md` before deployment. Run
`CHECK_WORKFLOW_MYSQL_EXTENSION.bat` for offline checks or add `/LIVE` to audit
an existing MySQL deployment. No candidates, employees or payroll records are
preloaded. No new application screens or data-processing features are enabled
by the database expansion alone.

### New: Excel & module data center (2026-11-24)
HR Administrators can open **People Management → Excel & module data center** to download a curated 26-dataset Excel workbook, export approved module worksheets, create office locations/task templates/service categories by previewed Excel import, and open the existing feature's Add/Edit/Archive/Delete/Settings workflow. See `EXCEL_MODULE_DATA_CENTER_RELEASE_GUIDE.md` for tested scope, security rules, and staging rollout. A curated Excel workbook is not a full MySQL backup.



---


<a id="guide-recruitment-quality-mysql-connectivity-phase34"></a>

## Source: `RECRUITMENT_QUALITY_MYSQL_CONNECTIVITY_PHASE34.md`

# Phase 34 — candidate quality and stage deadlines

Base: Phase 33. This release adds an HR-only panel in Recruitment ATS, backed by the existing MySQL schema.

- Talent tags: search candidates by name or role, add manual job-relevant tags, prevent duplicates (case-insensitive), remove tags with an audit event. No AI ranking or automatic screening.
- Duplicate reviews: select two distinct candidates, record a match reason, and record a manual Confirmed duplicate / Distinct / Cancelled decision. A pair is canonicalized and cannot be reopened or duplicated in reverse order. Neither candidate is merged or deleted automatically.
- Stage deadlines: create one open deadline per candidate and current stage, using end-of-day UTC. Stale stages are rejected at creation; listing detects overdue open cases and stage changes. HR may record resolution or cancellation. No notification, automatic escalation, job association or stage transition is triggered.
- Candidate deletion protection: single deletion, bulk clear, and imported-candidate deletion now refuse protected tag, duplicate-review and stage-deadline records. Preview displays linked-record counts; removing an Excel archive only remains possible. Tags can be explicitly removed; review and deadline history is preserved, including finalized records. No new destructive history-purge feature is included.
- All operations require existing HR permission, use bound SQL parameters, and audit writes in the same transaction. Parent locks and deterministic duplicate-pair lock ordering help serialize concurrent creation.

| Metric | Phase 33 | Phase 34 |
|---|---:|---:|
| MySQL tables | 380 | 380 |
| Static SQL references | 271 | 274 |
| Without detected reference | 109 | 106 |
| Foundation-only tables | 110 | 107 |
| Implemented extension tables | 111 | 114 |
| API registrations | 770 | 780 |
| Feature contracts | 75 | 75 |

Tests run: new isolated SQLite API workflow tests (including rollback and deletion guards); Phase 33 asset regressions; candidate library import and clear regressions; consolidated CRUD and extended CRUD; mocked MySQL structural audit; TypeScript syntax transpilation of three modified files; regenerated source audit. No live MySQL server or Docker available; no complete frontend build or browser verification. Static SQL references are not proof of end-to-end connectivity.

Run `VERIFY_RECRUITMENT_QUALITY.bat` in a clean test copy without server/.env. `TEST_RECRUITMENT_QUALITY_ISOLATED_MYSQL.bat` uses Docker and a fresh disposable MySQL database. Back up existing MySQL and configuration before upgrading; do not reset existing volumes. Deploy to staging first, run the live database checks, and validate functionality under HR and employee accounts.



---


<a id="guide-report-quality-mysql-connectivity-phase35"></a>

## Source: `REPORT_QUALITY_MYSQL_CONNECTIVITY_PHASE35.md`

# Phase 35 — saved reports and data-quality checks

Base: Phase 34. Existing React/FastAPI application, 380-table MySQL schema and earlier workflows remain in place.

## New functionality

- Reports & analytics (HR admins only): private saved definitions for active account counts by department, candidate counts by stage, and leave request counts by status. Create, rename, list, run, view results, download CSV, and delete unused definitions. Report execution reads real aggregate data using fixed queries. Existing unsupported definitions (custom filters or non-CSV formats) cannot be executed through this feature. CSV output is generated in the browser from the current run and text cells are escaped for spreadsheet formula safety.
- Execution history: completed run ID, start and finish times, and number of output rows (not the number of employees). Actual report rows are returned when executed, not persisted as a historical snapshot. No scheduler, background job, automated report delivery, historical snapshot download, PDF or XLSX export is implemented by this feature.
- HR data quality center (HR admins only): run real checks of active, non-deleted employee accounts for missing department/designation/location and missing work email. Store total checked, total failed, rule code and execution timestamps; show paginated execution history. No employee data is changed by checks; counts are not a list of employees.
- Security: report definitions and run history are owner-scoped even between HR admins. Fixed allowlisted SQL, validated request bodies, parameterized mutations, owner/definition locks and transactional audit logging. Delete is blocked when execution history or a delivery schedule exists. Existing delivery schedules are referenced only for delete protection; their workflow remains unimplemented.

| Metric | Phase 34 | Phase 35 |
|---|---:|---:|
| MySQL tables | 380 | 380 |
| Detected static SQL references | 274 | 278 |
| Tables without detected references | 106 | 102 |
| Foundation-only tables | 107 | 104 |
| Implemented extension tables | 114 | 117 |
| API method/path registrations | 780 | 788 |
| Feature contracts | 75 | 75 |

Three implemented tables: `hr_saved_report_definitions`, `hr_report_execution_runs`, `hr_data_quality_rule_executions`. A fourth referenced table, `hr_report_delivery_schedules`, is used only for a referential deletion safeguard and remains foundation-only. Static references are not a measure of end-to-end system readiness.

## Verification

Passed: new isolated SQLite API tests (all report types, both checks, history, two-admin ownership, validation, deletion guards, audit rollback), Phase 34 recruitment tests, extended CRUD tests, mocked MySQL structure/privilege audit, TypeScript syntax transpilation of modified files, and regenerated audit. Updated existing regression assertions to the new expected counts. The expanded new test initially omitted a required fixture timestamp; corrected the fixture and reran successfully. Live MySQL, full frontend build and browser testing were not available. The added disposable MySQL test runner is supplied but has not been run here.

## Deploy safely

Back up existing MySQL data and configuration; use a clean extracted directory and restore the existing config. Never reset MySQL volumes. Run `VERIFY_REPORT_QUALITY.bat` in a clean test copy without server/.env. On a machine with Docker, run `TEST_REPORT_QUALITY_ISOLATED_MYSQL.bat` for fresh disposable MySQL testing. Run existing live schema checks and use staging before production. No SQL migration changes were necessary; existing schema definitions already contain these tables.



---


<a id="guide-report-schedule-remediation-mysql-connectivity-phase36"></a>

## Source: `REPORT_SCHEDULE_REMEDIATION_MYSQL_CONNECTIVITY_PHASE36.md`

# Phase 36 — Personal scheduled reports and database remediation

Based on Phase 35. All existing SQL schema files are retained unchanged. No migration or reset is required for a complete existing 380-table schema.

## Reports & analytics
Select a saved aggregate report. Create a personal daily, weekly or monthly schedule using a future UTC date/time. Pause/resume or remove the configuration; report history is retained. Run if due to execute the existing fixed aggregate report query and download CSV. The next due time is advanced from successful execution (monthly dates clamp to the last day of the next month). The report run and next due time are committed together. A failed audit rolls back both. Only the report owner can create or operate their own schedules. Unsupported legacy time zones are not executed. No mail, external recipients or automatic background execution is enabled. Existing history stores row counts, not historical result payloads.

## Database readiness
Save a verification run using the existing readiness screen. Refresh the remediation panel to select a persisted finding. Assign an action to yourself, set a due date and record a resolution or waiver with a reason (audit trail). Only its assigned HR administrator can finalize it. Finalized actions cannot be rewritten. A remediation decision is not a schema modification or evidence of successful repair; run a fresh verification after any administrator-performed fix.

## Verification
- Phase 36 API regression: passed isolated SQLite tests for authentication, HR/report ownership, due-date checks, pause, recurrence, duplicate prevention, deletion and transactional rollback, finding validation and owner-only decisions.
- Phase 35 API regression: passed.
- Extended CRUD regression and mocked MySQL structural checks: passed after updating inventory expectations from 117/104 to 119/102.
- Modified TypeScript/TSX syntax transpilation: passed; full type checking, production bundle and browser testing not run.
- Live MySQL not available in this environment. Run `TEST_REPORT_SCHEDULE_REMEDIATION_ISOLATED_MYSQL.bat` on a machine with Docker and the required Python dependencies before deployment. It uses a new test database, not existing data.
- Static SQL references: 279/380; 101 without detected references; 119 implemented extension tables; 102 foundation tables; 797 API registrations and 75 feature contracts. The scheduling table already had a Phase 35 deletion-protection reference; the remediation table is newly referenced. These figures are not live connectivity or end-to-end certification.

Back up MySQL, extract separately, restore existing configuration, verify database readiness and run the isolated tests before deployment. Do not reset volumes or apply fresh-install SQL to populated databases.



---


<a id="guide-roster-break-mysql-connectivity-phase31"></a>

## Source: `ROSTER_BREAK_MYSQL_CONNECTIVITY_PHASE31.md`

# Phase 31 — attendance break and roster-change evidence reviews

Base: Phase 30. Seven new API registrations and two HR-only panels, backed by existing MySQL tables through the shared database adapter.

- Attendance: select an existing employee attendance day, enter local start/end time and break category, and review or cancel the record. Start must precede end on the same day; future attendance days are rejected. Pending and approved intervals cannot overlap. The schema stores the original recorder; final reviewer and time are preserved in the transactional audit event. No automatic deductions from working time or salary. Overnight breaks must be recorded separately for each day.
- Shifts & schedules: select the employee's existing roster assignment and proposed shift template from the existing shift list. Review reason, date and proposed shift; approve/reject with an independent HR reviewer, or cancel. Duplicate pending requests, missing shifts, same-shift proposals, wrong employee assignments and changed assignment dates on approval are rejected. The table does not preserve the original shift ID as a separate snapshot; the approval checks the current assignment. This is a review register, not automatic roster reassignment. Use existing schedule controls to make authorized changes.

Both use explicit parameterized SQL, role checks, employee record locks, final-state checks and transactional audit events. HR can cancel pending records. No new MySQL tables or destructive migrations; all existing SQL files preserved.

| Metric | Phase 30 | Phase 31 |
|---|---:|---:|
| MySQL tables | 380 | 380 |
| Tables with detected SQL references | 263 | 265 |
| Tables without detected references | 117 | 115 |
| Foundation tables | 118 | 116 |
| Implemented extension tables | 103 | 105 |
| API registrations | 742 | 749 |
| Feature contracts | 75 | 75 |

Verification: isolated SQLite Phase 31 integration test passed (permissions, linked-record ownership, overlap and duplicate prevention, approval, audit failure rollback, original attendance and shift preserved). Phase 30 regression, extended CRUD regression and mocked MySQL structural audit passed. Modified frontend syntax transpilation passed. No live MySQL server/Docker, full frontend build or browser E2E test available in this environment. The counts are source evidence, not proof that every workflow is production-ready. Historical audit assertions updated; not every legacy test was rerun.

Run VERIFY_ROSTER_BREAK.bat in a clean extracted test copy without server/.env; install server requirements first. TEST_ROSTER_BREAK_ISOLATED_MYSQL.bat runs the same tests on a disposable Docker MySQL instance. Before deployment back up existing database and configuration, restore configuration in a separate extracted folder, run schema/readiness checks and build the frontend in staging. Do not reset MySQL volumes or run fresh-install SQL on populated data.



---


<a id="guide-salary-package-delete-fix"></a>

## Source: `SALARY_PACKAGE_DELETE_FIX.md`

# Salary package deletion fix

The previous API refused to remove salary packages whenever any monthly adjustment existed, even when those adjustments belonged to a locked published run. The updated HR-only delete form explicitly opts into retaining adjustments. Existing employee profiles, monthly adjustments, draft snapshots and published payslips remain unchanged. New runs use the current roster and salary packages; review retained adjustments before recreating the package. Existing version checks and audit recording remain. Legacy callers that do not opt in still receive a conflict when adjustments exist.

Use Configured salary packages > Delete > enter a reason (8 or more characters) > Confirm delete salary package. Rebuild both frontend and backend. Preserve existing environment settings and MySQL volumes.

Verified: payroll_delete_test.py (expanded published and draft snapshot preservation cases), payroll_package_version_test.py, payroll_documents_test.py, payroll_recalculation_safety_test.py (isolated SQLite); modified TSX syntax transpilation. Not verified: live MySQL, full frontend build, deployed browser. No schema changes. No historical verification folders reintroduced.



---


<a id="guide-saritha-105-to-241-database-upgrade-checklist"></a>

## Source: `SARITHA_105_TO_241_DATABASE_UPGRADE_CHECKLIST.md`

# Database upgrade inventory — original Saritha (105 tables) to merged (241 tables)

Static source comparison confirms that **all 105 original MySQL `CREATE TABLE`
definitions are preserved exactly** after normalized whitespace, and **136
additional tables** were added without deleting any original table.
The merged schema contains **241 tables, 1,986 columns, 274 named indexes
and 442 foreign-key relationships**.

Each new table occurs in at least one of these 16 add-only migration scripts:

  1. `03_signup_requests_v46_ADD_ONLY.sql` — 1 new tables
  2. `04_signup_settings_v47_ADD_ONLY.sql` — 1 new tables
  3. `05_candidate_library_v48_ADD_ONLY.sql` — 3 new tables
  4. `07_HIRING_PIPELINE_ADD_ONLY.sql` — 3 new tables
  5. `08_payroll_workbench_controls_ADD_ONLY.sql` — 1 new tables
  6. `09_MISSING_MODULE_TABLES_ADD_ONLY.sql` — 5 new tables
  7. `10_ADVANCED_HR_MODULES_ADD_ONLY.sql` — 15 new tables
  8. `11_HIRING_STAGE_SETTINGS_ADD_ONLY.sql` — 1 new tables
  9. `12_ADDITIONAL_WORKFLOW_TABLES_ADD_ONLY.sql` — 20 new tables
 10. `13_ADDITIONAL_OPERATIONAL_TABLES_ADD_ONLY.sql` — 20 new tables
 11. `14_REVIEW_AND_PLANNING_TABLES_ADD_ONLY.sql` — 20 new tables
 12. `15_ADDITIONAL_CONTROL_TABLES_ADD_ONLY.sql` — 20 new tables
 13. `16_ASSET_MANAGEMENT_PROFILES_INSPECTIONS_ADD_ONLY.sql` — 2 new tables
 14. `17_HR_DATA_QUALITY_IMPORT_ADD_ONLY.sql` — 2 new tables
 15. `18_ADDITIONAL_OPERATIONAL_EVIDENCE_ADD_ONLY.sql` — 20 new tables
 16. `19_EXPENSES_CLAIMS_SETTINGS_ADD_ONLY.sql` — 4 new tables

The full list and script coverage are in `database/SARITHA_136_NEW_TABLE_MIGRATION_COVERAGE.csv`.
The original definition fingerprints are in `database/SARITHA_BASELINE_105_TABLE_HASHES.csv`.

**Important:** These are migration inventory files and proposed dependency-ordered
upgrade steps, **not a tested one-command migration for an existing database**.
The uploaded ZIP is a source snapshot, not a live MySQL schema dump; deployed
databases may differ. Back up and restore-test a clone, inspect live `information_schema`,
and review all ALTER/INDEX statements and any v4.3 account-identity changes before
applying scripts to staging. `05_candidate_library_v48_ADD_ONLY.sql` and
`17_HR_DATA_QUALITY_IMPORT_ADD_ONLY.sql` include standalone indexes that
require existence checks if rerun. `07_candidate_excel_removal_v50_UPGRADE.sql`
and historical v4.3 schema upgrades must be assessed independently.

Do not run `02_FRESH_INSTALL_ALL_IN_ONE.sql` on an occupied database.
Do not reset Docker volumes or add seeded employee/candidate/claim records.



---


<a id="guide-saritha-merge-comparison-report"></a>

## Source: `SARITHA_MERGE_COMPARISON_REPORT.md`

# SASS HRM — uploaded Saritha vs latest project (17 November 2026)

## Compared sources

- **Uploaded:** SASS-HRM-Enterprise-Saritha.zip (v4.5.0; 295 files).
- **Newer:** SASS_HRM_Enterprise_Expenses_Claims_Settings_Features_2026-11-17.zip (v4.8.0 baseline and later modules; 444 files).
- **Common files:** 289; identical: 206; newer changed: 83.
- **Newer-only files added:** 155.
- **Uploaded-only files:** 6; kept: 5 production deployment files; omitted one stale generated `.tsbuildinfo` cache.

## Preservation & merged functionality

1. Kept `Procfile`, `railpack.json`, `railway.toml`, root `requirements.txt`, and
   `web/vercel.json`, preserving Railway API and Vercel frontend deployment entry points.
2. Reinstated Railway `MYSQLHOST` / `MYSQLPORT` / `MYSQLUSER` / `MYSQLPASSWORD`
   / `MYSQLDATABASE` fallback while retaining explicit `MYSQL_*` configuration.
3. Restored `PUBLIC_APP_URL` to FastAPI's CORS allowlist behavior, preserving
   configured Vercel origins. Set Railway's health check to DB-aware `/api/ready`.
4. Retained newer candidate search, hiring pipeline/settings, asset management,
   employee HRIS import, attendance, payroll, tax calculator, and Expenses & Claims.
5. Retained the latest **241-table, 1,986-column** MySQL schema with 274 named
   indexes and 442 foreign-key references; cumulative additive SQL scripts 03–19
   and fresh-install scripts remain packaged.
6. No existing employees, candidates, claim rows, asset rows, credentials or
   database dumps were included or copied. **No live service was modified.**

## Integration warnings

- This is a source merge, **not** a migration of live MySQL records. The uploaded
  project is an older baseline, so do not assume that only the last 4 tables
  must be migrated. Live schema drift must be inspected before staging migration.
- The 241-table schema includes tables without fully wired API/screen workflows.
- A successful static/isolated test run does not establish production/browser
  correctness. Railway, Vercel, MySQL and browser testing remain deployment tasks.

Full per-file comparison: `SARITHA_MERGE_FILE_COMPARISON.csv`.

## Exact source-level database comparison

- Original uploaded MySQL schema: **105 tables**.
- Latest combined MySQL schema: **241 tables** (**136 added**).
- Original `CREATE TABLE` definitions: **105 of 105 preserved**, with no table removed.
- All 136 new tables mapped to additive migration sources (see included CSV).
- The live deployed database may have additional drift: source comparison is not
  confirmation of an applied production migration.

## Local verification summary

62 of 62 available backend regression test scripts passed. Frontend 38-file syntax
parse and 73-route audits passed. The full npm build was blocked by missing
offline packages. See `SARITHA_MERGE_VERIFICATION_REPORT.md`.



---


<a id="guide-saritha-merge-deployment-guide"></a>

## Source: `SARITHA_MERGE_DEPLOYMENT_GUIDE.md`

# Saritha merge — deployment and database upgrade guide

## What this ZIP contains

The latest 241-table HRM source code has been merged into the originally uploaded
`SASS-HRM-Enterprise-Saritha.zip` project structure. The original Railway/Vercel
configuration was kept. This package contains **source code and SQL only**; it does
not contain existing MySQL data, active credentials or deployed services.

## Existing Saritha site: protect and migrate data first

1. **Back up the actual production database** and verify restoration separately.
   Keep its MySQL service/volume and all secret environment variables. Do not
   run `SETUP_SASS_HRM.bat` against a populated database.
2. Determine the existing database's table/column inventory first. The uploaded
   source declares substantially fewer tables than the merged release. This is
   **not** a simple 237 → 241 migration, so *migration 19 alone is insufficient*.
3. In a **staging clone**, assess missing prerequisites and execute the appropriate
   additive scripts in `database/` in dependency order, reviewing each change.
   Scripts 03–19 cover new capabilities, but earlier baseline changes and any
   custom schema drift must be reconciled from a live schema diff. `CREATE TABLE
   IF NOT EXISTS` does not repair the shape of a mismatched existing table.
4. Do not import `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` into an existing
   database. It is only intended for an **empty, new** MySQL database.
5. Deploy the corresponding updated FastAPI backend and Vite frontend together.
   Run `python scripts/verify-saritha-merge.py` and the regression checks.
6. Run `CHECK_ALL_DATABASE_CONNECTIONS.bat` or `server/check_all_mysql_connections.py`
   against staging/live MySQL to check all required tables and permissions.
   Check API `/api/ready`; test login, roles, claims, imports and assets in a browser.

## Railway backend

- Keep `Procfile`, `railpack.json`, `railway.toml` and root `requirements.txt`.
- Start command: `python -m uvicorn main:app --app-dir server --host 0.0.0.0 --port $PORT`.
- Health path: `/api/ready` (requires DB connectivity and core tables).
- Set `DB_ENGINE=mysql`, a unique `JWT_SECRET` with at least 40 characters,
  `APP_ENV=production`, `PUBLIC_APP_URL=https://<your-vercel-domain>`, and
  `CORS_ORIGINS=https://<your-vercel-domain>`. Replace the placeholder with your real URL.
- Provide MySQL credentials via either `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`,
  `MYSQL_PASSWORD`, `MYSQL_DATABASE` **or** Railway's `MYSQLHOST`, `MYSQLPORT`,
  `MYSQLUSER`, `MYSQLPASSWORD`, `MYSQLDATABASE` variables. Explicit MYSQL_* wins.
- Do **not** set `MYSQL_HOST=127.0.0.1` on Railway; that would override `MYSQLHOST`.
- A live database migration is a distinct authorized production operation; this ZIP
  does not connect to Railway or modify its service.

## Vercel frontend

- Deploy the `web/` subdirectory. Build: `npm ci && npm run build`; output: `dist`.
- Set `VITE_API_URL` to the **HTTPS Railway API origin without a trailing `/api`**.
  Rebuild/redeploy the frontend after changing `VITE_API_URL`.
- Keep `web/vercel.json` to support client-side navigation refreshes.

## Local Docker / Windows

- Follow the project setup instructions for an empty installation or use an
  existing database after explicit schema migration. Local Docker MySQL uses port
  3307 by default; Railway's database typically uses the values provided there.
- Preserve credentials outside ZIP and never reset the existing Docker MySQL volume.
- Run `CHECK_EXPENSES_CLAIMS.bat /LIVE` and the module-specific verification scripts
  after configuring the actual MySQL connection.

## Known limits

Offline schema and selected integration tests do not verify a real production
MySQL migration, frontend browser interactions, payroll statutory compliance,
automated payments or any external provider. Several of the 241 tables are
schema-only foundations. HRIS import creates inactive employees; expense receipts
are references rather than uploaded receipt attachments.



---


<a id="guide-saritha-merge-verification-report"></a>

## Source: `SARITHA_MERGE_VERIFICATION_REPORT.md`

# Saritha merge verification — 17 November 2026

**Tested locally:**

- All **62 backend `*_test.py` scripts** ran to completion and passed using isolated
  SQLite/test doubles. This includes the new production MySQL environment fallback tests.
- Verified canonical 241-table schema and fresh installer parity: 1,986 columns,
  274 named indexes, 442 declared foreign-key relationships.
- Uploaded 105 original table definitions compare unchanged to the merged schema;
  all 136 new table names occur in bundled additive SQL migration scripts.
- Frontend source syntax parsed for **38 TypeScript/TSX files** (zero parsing errors).
- Static frontend routing audit: **73 distinct routes**, with protected route and
  refresh-action checks passed.
- Source code compiled using Python `compileall` without errors.
- Host configuration checks: Railway native MySQL variables plus explicit application
  overrides, root/server dependency parity, Vercel SPA navigation fallback.
- No live employee/candidate/payroll database files or credential `.env` files bundled.

**Not verified:**

- The full `npm ci && npm run build` could not run offline because npm cache lacks
  Vite and other packages (`ENOTCACHED`). TypeScript parsing is not a semantic
  typecheck or a Vite production build.
- No live MySQL instance or Docker engine was available for migration or permissions tests.
- No Railway/Vercel deployment, browser test, real SMTP, banking/payment, or statutory
  HR/payroll compliance verification was performed.
- A successful offline test suite does not prove all 241 database tables have operational
  API/UI coverage; the schema coverage audit identifies **115 schema-only foundations**.

**Before deploying:** Backup/restore-test your real database, review the migration
checklist against live schema metadata, deploy to staging, then test auth, company
HRIS imports, candidate search, assets, attendance, Expenses & Claims, and payroll
under real account roles. Keep private production credentials on your hosting platform.



---


<a id="guide-sass-ai-bot-v6-release-guide"></a>

## Source: `SASS_AI_BOT_V6_RELEASE_GUIDE.md`

# SASS HRM Enterprise — Floating AI Bot v6

Date: 25 November 2026
Release type: additive application update (no database schema migration)

## Overview

The existing floating AI assistant has been improved **in place**, without adding a duplicate bot or a left-sidebar entry.

### New functionality

1. **Natural-language guided actions.** The chat recognizes 16 allowlisted actions, such as requesting leave, filing an expense claim, creating a service ticket, checking in/out, editing personal calendar events, submitting attendance corrections, managing own notifications/preferences, and updating HR tasks. Managers/HR Administrators may receive task-assignment suggestions within their existing permissions. Natural-language requests are matched by server-owned rules, not arbitrary model-generated tool calls.
2. **Explicit review and confirmation.** Chat returns an action shortcut only; it does not call a database write. User opens Assisted actions, fills the form, receives a preview from the existing backend, and explicitly confirms. Existing ownership, scope, validation, expiration, audit and stale-record rules remain active. Negated instructions and conceptual queries are excluded from action-intent routing.
3. **RAG result diversity.** Retrieval caps a single policy or knowledge article at two selected excerpts so several relevant sources can appear. Role and audience restrictions still apply before ranking. GenAI provider privacy restrictions remain unchanged.
4. **Export chat transcript.** A local browser text export with a privacy confirmation. No transcript upload, database storage, or telemetry was added. The file may contain sensitive information and should be protected.
5. **Retry failed chat input.** If the request fails, the previously submitted question is restored in the field with a retry control. Existing friendly HTTP 500/503 messages are retained.
6. **Floating window unchanged.** The bottom-right launcher, movable/resizable dialog, minimization, feature navigation and conversation continuity are retained.

## Files changed

- `server/ai_copilot.py` — action-intent recognition, query routing, diverse RAG results and exposed capabilities.
- `web/src/SassAICopilot.tsx` — action result label, local transcript export, retry and safer clear-chat confirmation.
- `web/src/sass-ai-copilot.css` — responsive chat and error controls.
- `server/ai_copilot_v6_test.py` — new isolated regression tests.
- `CHECK_AI_ASSISTANT_V6.bat` — Windows isolated regression launcher.

## Security and production considerations

- The assistant **does not** directly execute every operation across all 73 feature screens. Direct AI change operations remain limited to the existing 16 permission-checked actions.
- Company-specific facts must be sourced from authorized policy/knowledge/data, and general GenAI requests require a configured provider.
- Never paste passwords, payroll secrets or private employee records into the general GenAI chat.
- Data can be personal in a downloaded transcript: the export confirmation warns the user.
- This release does not change or clear production MySQL data, accounts, or the existing 270-table schema.
- Browser behavior, production MySQL and external LLM provider calls still need staging verification.

## Install and validate

1. Back up the deployed project and the production database.
2. Install this project's source in a **staging** environment using the existing README and environment variables; do not copy `.env` secrets from another user.
3. Install frontend dependencies with `cd web && npm ci`, then `npm run build`.
4. Run backend tests with `cd server && python ai_copilot_v6_test.py`. For compatibility, run `ai_copilot_v5_test.py`, `ai_assistant_v4_test.py` and `ai_copilot_test.py`.
5. Start the backend and verify `/api/live`, `/api/health`, `/api/ready` and authenticated `/api/ai/copilot/capabilities`.
6. Sign in as an Employee and separately as HR Administrator. Ask: “submit my leave request”, “create a support ticket”, and “what is check-in?”. Verify a review action is offered only for the first two; no record changes from chat alone.
7. Open the right-side floating bot, inspect mobile/desktop layout, test retry after an intentionally disconnected API, and confirm local transcript export.
8. Confirm in staging that all intended actions still require review and confirmation and that no employee can access admin-only workflows or another employee's records.
9. Only deploy to production after a successful build, staging end-to-end checks and normal change approval.

## Verification completed in the project workspace

- v6 isolated action-intent, role, no-side-effect and RAG diversity tests passed.
- v5 general conversation/provider privacy tests passed.
- v4 scoped knowledge/company-fact privacy tests passed.
- v3 73-feature navigation, owner-scoped actions and confirmation tests passed.
- 45 TypeScript/TSX files passed a parser-only syntax check (this is **not** a full type check or production build).
- Full frontend build and live deployment not performed.



---


<a id="guide-sass-ai-conversation-release-notes"></a>

## Source: `SASS_AI_CONVERSATION_RELEASE_NOTES.md`

# SASS AI: conversational HR assistant

Open the floating **AI** button at the lower right of SASS HRM.

- Ask “What is my leave balance?”, “Show my pending work”, “What is my latest service request status?”, or “Show my timesheets.” These are role- or ownership-checked HRM workflows.
- Follow with **Check again**, **Open the source**, or **What next?** (or equivalent supported wording). The server identifies the last eligible source and checks current access and publication state again. It uses fresh records and published evidence instead of guessing. Links open the relevant HRM module without closing chat.
- HR administrators can ask “Show products” or “Show projects” for live register totals, or “Open product catalog” / “Open project register” to jump to the module.
- Start a new chat to clear the working context. The conversation is not stored in the database. A signed source pointer expires after 30 minutes and is scoped to the signed-in account, role and session version.
- Assisted changes use existing review and explicit confirmation. The assistant cannot perform arbitrary changes, approve payroll or hiring, or browse the internet.

## Enable optional general AI and drafting

Local HR answers and supported follow-ups work without a model key. An administrator can enable the existing optional model integration for general questions and drafting. Only do this after approving the provider and reviewing data-handling requirements. In the backend's existing environment configuration, set `AI_COPILOT_GENERATION=1`, provide `AI_API_KEY` securely, and choose an approved `AI_BASE_URL` and `AI_MODEL`. Restart the backend. Never put the key in frontend/VITE settings, source, or chat. The assistant shows provider configuration state.

Private employee lookups, admin register summaries and these context follow-ups stay in SASS HRM. For allowed general conversations and eligible RAG generation, the configured provider may receive prompts, eligible recent general messages, and approved all-staff excerpts. Automated screening is not a guarantee; do not enter confidential details in general chat. This upgrade does not enable the provider or send data externally.

## Update

If you already installed **Connected Overview, Products and Projects**, back up your project and merge the package into that configured folder. Keep existing root/server .env files and database. Restart frontend and backend; don't rerun setup. No additional schema is needed beyond the two existing catalog tables from that release. If coming from an older release, see PRODUCTS_PROJECTS_RELEASE_NOTES.md for the existing additive migration.

Tests use disposable SQLite data and a mocked model connection where needed. Live MySQL and your provider account were not contacted.



---


<a id="guide-sass-ai-copilot-v3-setup-guide"></a>

## Source: `SASS_AI_COPILOT_V3_SETUP_GUIDE.md`

# SASS HRM Enterprise — SASS AI Control Center v3

Updated: 24 November 2026. Source project: `SASS_HRM_ENTERPRISE_AI_CONTROL_CENTER_GENAI_RAG_2026-11-24.zip`.

## What is implemented

- **Single assistant**, extending the existing SASS AI interface rather than adding another bot.
- **73 role-scoped feature guides** with interactive plans for **View / Create / Edit / Delete / Settings / Help**. These are navigation and instructions; **they do not directly execute CRUD**. After opening a screen, the normal HRM APIs enforce rights and validation.
- **14 explicitly allowlisted write operations** (13 available to eligible employees, plus HR task assignment for managers/HR admins): leave request, service request, attendance check-in/out, personal-calendar create/edit/delete, work-mode request/cancel, expense claim, attendance correction create/cancel, update HR task status, create HR task.
- **Two-stage action workflow**: `POST /api/ai/copilot/actions/prepare` validates and creates an expiring, employee-bound proposal, and a separate authenticated `POST /api/ai/copilot/actions/{id}/confirm` executes the owning module's existing handler. Proposals can be cancelled and are one-time use. Some actions check for stale records.
- **RAG with feature-specific scope and audience**: Published Knowledge Studio articles can be associated with a feature and a visibility tier (All / Manager / Admin), enforced in server retrieval and feature guides; legacy unscoped articles default to All. Approved policy text and the source-owned 73-feature registry are also searched. Evidence appears with source links.
- **Optional GenAI**: the project already uses an OpenAI-compatible chat completions API and returns a retrieved lexical answer when generation is disabled/unavailable. No embeddings, vector database, agentic planner, autonomous job execution, or cross-module arbitrary API access are claimed.
- External provider requests exclude employee-specific record lookups, restricted (Manager/Admin) RAG articles, passwords and common sensitive prompts. Even general published articles and questions can be sent to a provider when enabled: secure a data-processing agreement and train staff not to enter confidential data.

## Action catalog

| Area | Available reviewed actions | Authorization |
|---|---|---|
| Leave | Submit my leave | Authenticated employee, normal HRM validation |
| Request Desk | Submit my service request | Own account, active service category |
| Attendance | Check in / Check out | Own account, ordinary attendance validation |
| Calendar | Create / Edit / Delete personal events | Owner only; stale edited records rejected |
| Work arrangements | Request / Cancel pending work-mode change | Owner only; requests still require HR review |
| Expenses | Submit expense claim | Own account, expense policy/receipt validation |
| Attendance corrections | Submit / Cancel correction | Owner only, time window and status controls |
| HR tasks | Update assigned/created task status | Employee's own or authored task, stale-state guard |
| HR tasks | Create HR task | Manager or HR admin; ordinary reporting-scope validation |

**Not automated:** Payroll posting, payslip modification, candidate hiring/rejection, employee deletion, employee-code changes, department deletions, approval decisions, disciplinary decisions, broad data exports, and unrestricted SQL. These are navigated to the existing HRM feature where permitted.

## Installation and configuration

1. Back up the live MySQL database and take a tested restore point. Do not run release migrations directly against live production first.
2. On an existing v2 MySQL deployment, apply only **`database/24_AI_KNOWLEDGE_SCOPES_ADD_ONLY.sql`**. It creates one new table and does not modify existing employee, payroll, or knowledge rows. On a new install, use `database/02_FRESH_INSTALL_ALL_IN_ONE.sql` (the canonical schema includes the new table). `database/23_AI_COPILOT_ADD_ONLY.sql` also now includes the new table, so applying 23 to a new install is safe/idempotent; do not re-run other migrations without checking history.
3. Deploy the updated backend and frontend together; backend Dockerfile includes `server`, `database` and feature-contract `docs`. Keep MySQL environment configuration and JWT secret in secure deployment secrets, not the ZIP.
4. Optional environment variables in the **backend only**: `AI_COPILOT_GENERATION=1`, `AI_API_KEY=<provider-secret>`, `AI_BASE_URL=https://api.openai.com/v1`, `AI_MODEL=gpt-4.1-mini`. Leave generation off until security and vendor privacy checks are complete. Never put `AI_API_KEY` in `VITE_...` variables.
5. Login as HR admin and open **SASS AI Assistant → Knowledge Studio**. Review existing Published articles: old articles have audience `All`, so assign Admin/Manager scopes if necessary. Publish reviewed, nonconfidential articles per feature; employees will only retrieve authorized content. Admins can see policy/article counts in the health panel.
6. Test in staging with one admin, one manager and two unrelated employee accounts: verify 73 feature plans, scoped knowledge, action prepare/confirm/cancel, record ownership, reports, database table existence, and backups. Verify payroll and recruitment are not mutated through chat. Deploy to production only after a full UI build and real MySQL integration test.

## Relevant APIs

- `GET /api/ai/copilot/features` — role-scoped feature catalog.
- `GET /api/ai/copilot/features/{feature_key}/guide` — grounded per-feature guide and published scoped articles.
- `POST /api/ai/copilot/control/plan` — `{"feature_key":"employees","intent":"edit"}`; returns a navigation plan, **not a saved change**.
- `POST /api/ai/copilot/ask` — lexical RAG, citations, optional grounded GenAI.
- `GET /api/ai/copilot/actions/catalog` — role-scoped executable action types.
- `GET /api/ai/copilot/actions/my-options` — owner-scoped IDs for safe form dropdowns.
- `POST /api/ai/copilot/actions/prepare`; `POST /api/ai/copilot/actions/{proposal_id}/confirm`; `POST /api/ai/copilot/actions/{proposal_id}/cancel`.
- `GET /api/ai/copilot/knowledge`, `POST`, `PUT`, `PATCH` and `DELETE` (unpublish) — HR administrator only.
- `GET /api/ai/copilot/health` — administrator-only configuration/inventory status, **not** live end-to-end MySQL certification.

## Database

- Baseline project had 268 declared tables. New `ai_knowledge_scopes` adds exactly one, giving **269 declared MySQL tables, 2,216 columns, 327 named indexes, and 502 FK relationships**.
- `ai_knowledge_articles` and `ai_action_proposals` are retained; `ai_knowledge_scopes` maps each article to one feature key (or general) and audience. Existing articles without scope rows remain visible as All and must be reviewed by HR.
- The bundled fresh-installer schema, server schema, manual schema, add-only migration and `ALL_MYSQL_TABLES.csv` were synchronized. **These counts describe source definitions, not a successful connection to the live database.**

## Verification boundaries

See the accompanying test report and per-feature CSV. Isolated test environments use SQLite and mocked scenarios, not the deployed MySQL instance. Full `npm run build` was **not** proven because the available npm dependency packages are incomplete. TypeScript TSX syntax parsing passed. An external LLM call was **not** performed, and no production data or hosted website was changed.



---


<a id="guide-sass-ai-copilot-v3-test-report"></a>

## Source: `SASS_AI_COPILOT_V3_TEST_REPORT.md`

# SASS HRM AI Copilot v3 — verification summary

Date: 24 November 2026.

## Passed isolated checks

- `server/ai_copilot_test.py`: all 73 registered features have six nonexecuting intent plans (when authorized); blocked features are hidden; Admin-only published RAG articles cannot be retrieved by employees; HR-admin knowledge create/read/update/publish logic; owner-only data access; expiry, reuse protection, cancellations; all five new action types and existing nine; expense policy routing; stale HR task changes; cross-owner HR task and attendance correction protections; confirmed persistent changes in isolated SQLite tests.
- `server/feature_screen_integrations_test.py`: 73 feature registry entries mapped to representative backend routes and declared table names (source-level only).
- `server/mysql_feature_schema_integrity_test.py`: fresh, manual, server, add-only migrations and inventory agree; no destructive seed SQL; index/FK drift detection (simulated).
- `server/mysql_connection_audit_test.py`: simulated read-only metadata, schema and table access checks; checks the updated 269-table contract.
- `server/data_quality_import_schema_test.py`, `server/mysql_advanced_extension_test.py`, `server/mysql_operations21_extension_test.py`, `server/mysql_control_extension_test.py`, `server/mysql_evidence_extension_test.py`, `server/mysql_workflow_extension_test.py`: selected schema compatibility tests.
- `server/employee_directory_code_edit_test.py`, `server/official_work_details_edit_test.py`, `server/feature_consolidation_crud_test.py`, `server/expense_management_test.py`: selected existing CRUD regression tests.
- Global TypeScript parser: `web/src/SassAICopilot.tsx` has no TSX parsing errors.

## Not verified

- Real MySQL connectivity with customer's credentials, live schema migration, 73 feature CRUD end-to-end workflows, production access policies or browser UI build.
- External GenAI provider responses, availability, cost or vendor compliance.
- Full compile/typechecking of frontend (missing complete local npm dependencies).
- All existing app tests. The selected tests do not imply every module is production-ready.

## Security behavior

- Copilot never accepts arbitrary SQL, arbitrary HTTP endpoint selection or model-generated tool execution.
- Feature guides and RAG filter by account role; manager/admin knowledge is excluded from outbound GenAI prompts.
- Every mutation must originate from authenticated reviewed action form, require a fresh confirmation, and pass owning HRM validation/ownership rules.
- Restricted operations such as payroll posting, employee deletion and hiring decisions remain manual within authorized features.



---


<a id="guide-sass-innovations-enterprise-branding-changelog"></a>

## Source: `SASS_INNOVATIONS_ENTERPRISE_BRANDING_CHANGELOG.md`

# Branding change log — SASS HRM — SASS INNOVATIONS ENTERPRISE

Date: 18 November 2026

## What changed

- Desktop sign-in, mobile sign-in and application sidebar now display `SASS HRM` with `SASS INNOVATIONS ENTERPRISE` below it.
- Browser tabs and page titles use `SASS HRM — SASS INNOVATIONS ENTERPRISE`.
- Login information panel, footer, frontend boot/error labels, public API display title and service-health labels use the new branding.
- Employee activation and password reset email subjects/bodies use the new branding.
- Simulated payroll statement heading shows `SASS INNOVATIONS ENTERPRISE`.
- This package uses a brand-specific project folder and ZIP name, with the README and change log updated.

## What stayed unchanged

- 243-table MySQL schema, including Job Description records and JD import history.
- Candidate Search & Database, Recruitment ATS JD/Excel/CSV matching workflows and all other application APIs and modules.
- MySQL database name, usernames, table names, application environment-variable keys, API paths, JWT issuer and client storage identifiers. Changing those would be a breaking migration and is not required for a visual rebrand.
- User-configured organization identity (an existing customer-defined company name takes precedence).
- Railway and Vercel deployment configuration.
- No existing employee, candidate, JD, payroll or asset records were edited.

## Upgrade

Back up existing deployment and database, then redeploy this release's frontend and backend. The branding itself requires **no SQL migration**. If the installed database is older than the 243-table release, follow the existing staged migration guide before activating newer functional modules. Never run the fresh-install script against a populated database.

## Verification boundary

Brand text, code syntax, unchanged SQL hashes and selected backend regression tests can be checked offline. A live MySQL migration, production Vite build and browser confirmation require a configured environment.



---


<a id="guide-second-pass-audit-2026-11-30"></a>

## Source: `SECOND_PASS_AUDIT_2026-11-30.md`

# SASS HRM Enterprise: second consolidation pass (30 November 2026)

This is the full source bundle, building on the first consolidation audit. It also includes Employee HRIS code ordering and the protected Account provisioning delete action from the earlier releases. No schema migration or database reset is needed for the second-pass changes.

## What changed

- **Notification inbox:** One Inbox settings form saves or resets unread-only, compact display, sort order, page size and the personal reminder view together. Existing choices still load from their original tables. The older API paths are retained for compatibility; the new form writes both preference sets in one transaction. The reset affects preferences only, not notifications or reminders.
- **Top-bar bell:** The preview and inbox now use the same notification listing. The bell uses the total unread count, not the count in the latest 50 preview rows. Archived alerts remain excluded.
- **My settings:** Density, date format and reduced motion now load for the authenticated account without needing to visit My settings first. Signing out clears them, and an old request cannot apply preferences to a different signed-in account. An open editor keeps its unsaved edits when the workspace refreshes.
- **Profile and account security:** The Password and security shortcut goes straight to My Account Security. The settings directory remains the one account-security entry within My workspace.
- **Workflow reminders:** Personal records and Overdue/Upcoming filters are applied before the per-source query limit. Unrelated older records no longer hide personal reminders or the administrator's Upcoming results. Targeted sends check the chosen record directly. Existing manual send authorization, same-day deduplication and the response caps remain in place.
- **Docker sign-in email configuration:** The full stack now honors `PUBLIC_APP_URL` and `CORS_ORIGINS` from `server/.env` instead of overriding them with localhost. Standard local setup already supplies these values. A hosted account email link requires a configured HTTPS URL; this release does not configure SMTP, send mail or change the Compose project, port bindings or data volume names.

Organization settings, guarded HRIS import, Account provisioning and the HR Service Center remain the canonical paths documented in the first audit. Personal reminders and HR workflow reminders are intentionally separate: one is private and user-managed, the other uses real HR assignments and an explicit administrator send. Advisory talent review targets are also distinct from settings that change which upcoming reminders appear.

## Verify before deploying

Run `CHECK_FULL_SYSTEM_AUDIT.bat` or `python scripts/test-consolidation.py`; these run source and isolated tests, not against an existing MySQL deployment. Build from `web` using `npm ci` and `npm run build`. Run `node tests/consolidation_review.mjs` from the project root to verify rendered form structure. Browser smoke scripts are provided for a disposable, synthetic test stack.

Back up your live MySQL database before installing and test on a separate staging project with separate data volumes. Preserve your existing environment files, confirm the correct `PUBLIC_APP_URL` is present in `server/.env`, and never remove the existing MySQL volume. The first-pass report is `CONSOLIDATION_AUDIT_2026-11-30.md`. This build was not installed on a live server.



---


<a id="guide-self-service-controls"></a>

## Source: `SELF_SERVICE_CONTROLS.md`

# SASS HRM Enterprise: My Requests & Shortcuts controls

This cumulative release builds on My Calendar Controls. There is no new migration. Upgrade the frontend and backend together.

- **Export my CSV** still downloads all recent history. **Export filtered CSV** exports the same matches as the applied category, status and submitted search across all pages, up to the existing limit of 250 recent records per category. Both exports include only the signed-in account's submitted records, not draft notes, and retain spreadsheet formula protection.
- Request history does not show results from the previous filter or page while a new query loads. If loading fails, select **Retry request history**. A failed download no longer clears the history list. Changing only rows per page keeps the current category and status filters.
- Shortcut edits remain unsaved until **Save shortcuts**. If the stored list changed after the draft was opened, the save is rejected without replacing the other tab's changes. Choose **Discard draft and load saved shortcuts** before reapplying your edit. Existing clients without a comparison value remain compatible.

## Staging checks

1. In a disposable account, apply a category, status and search with matches across multiple pages. Compare the filtered CSV with the combined result list, then export all recent records separately.
2. Open My Requests in two tabs. Reorder the shortcuts in one and save. Try saving a different order in the other and verify the conflict message, preserved draft and successful reload of the saved list.
3. Change only the history page size while a non-default category and status are selected. The same filters should stay active and results should start at the first page. Test a failed history request; retry should recover without removing saved shortcuts.

Validation: run `python scripts/test-consolidation.py --jobs 8`, `node tests/self_service_controls_review.mjs`, and `npm run build` in `web`. Browser and live MySQL behavior are not verified by these checks. Do not reset existing MySQL volumes.



---


<a id="guide-service-center-plus-release-notes"></a>

## Source: `SERVICE_CENTER_PLUS_RELEASE_NOTES.md`

# SASS HRM Enterprise — Service Center Plus

Built on the Consolidated release. Your original ZIP, production tenant, and database were not touched.

## What's new

- **One case inbox, not two screens with duplicate controls.** From Talent Management → HR Service Center, create either a service request or a support ticket, open an exact record from the list, see its conversation, and reply without leaving the inbox. Old Helpdesk and Request Desk bookmarks open the same workspace.
- **Case search and filters.** Search by subject or category, or by employee name as an HR Administrator. Combine case type and active/completed filters. Results are filtered by the server before pagination, not just within the current page. Long conversations are paged as well.
- **One set of HR controls.** Authorized HR administrators see the allowed case statuses and can change them in the detail panel. Tickets can also be assigned to an active HR owner with a response date. The request catalog remains in the same workspace.
- **Common read layer.** Case details, message history, and (for HR only) assignment data are returned through one role-scoped endpoint. Writes still go through the original ticket and request APIs for validation, workflow rules, notifications and auditing. IDs use both type and number so independent records cannot collide.
- **Recruitment remains consolidated.** The ATS, Candidate Search and interviews remain in one Recruitment Workspace. Candidate, job, interview and ATS history keep their original links. Financial records, identity, documents and approval workflows weren't merged merely because the screens look similar.

## Database safety

Both bundled schema files are unchanged. No new tables, migration or copy of live records is needed. The old tables are still authoritative. Merging those physical tables would require a separate migration of status rules, message foreign keys and histories; this release intentionally avoids that risk.

The former separate service-request and helpdesk tracking panels are no longer mounted, but their legacy routes and APIs remain available for compatibility. Confidential record access is unchanged: employees and managers see only their own cases, and the existing admin role can review all cases. Employee-facing replies are clearly marked.

## Installation and testing

Run the backend and frontend from this same ZIP. See `README.md` for setup and `CONSOLIDATION_RELEASE_NOTES.md` for staging steps. Back up MySQL and uploaded files. Do not run a fresh database setup over an existing deployment.

Run `python service_center_test.py` from `server` with dependencies installed. This uses a disposable SQLite database to check access boundaries, filters, messages, pagination, assignments and status changes. The browser regression is `tests/consolidated_browser_smoke.cjs`; run it only against a disposable test instance.

Production MySQL, volume upgrades, and the external AI provider were not exercised. Test on a staging copy before deploying.

## Verification in this release

The production frontend build, nine backend suites, and the Chromium smoke test against the built frontend and an isolated SQLite API passed. Browser coverage included creating both case types, replying, assigning an HR owner, changing case status, filtering, reloading, cross-account privacy, legacy navigation, and recruitment navigation.



---


<a id="guide-shift-request-operations-mysql-connectivity-phase40"></a>

## Source: `SHIFT_REQUEST_OPERATIONS_MYSQL_CONNECTIVITY_PHASE40.md`

# Phase 40 — Shift change execution and roster publication markers

Baseline: Phase 39. Existing 380-table MySQL schema is unchanged.

- Employees, managers and administrators can request a change to their own future assigned shift. The API derives employee identity from the session, rejects same-shift requests and duplicate pending requests, checks active account and approved leave, and requires a different HR administrator for approval or rejection. Requesters may cancel pending requests. Approval checks the original date and current shift again, then updates the actual assignment and decision in the same transaction with an audit event. Only future dates (server local calendar) are eligible; past/current shifts and payroll are not changed.
- HR can prepare a roster publication marker against a shift/date with existing assignments. An independent administrator can record publication, or the preparer can cancel. Duplicate active markers are blocked. This is a manual decision register, not a frozen roster snapshot, automatic distribution, location filter, or notification service. Existing ordinary scheduling controls remain available; later edits can change the roster. Shift template edits/deletes are blocked when the template is referenced by workflow history.
- The Shifts & schedules UI exposes employee-scoped requests, HR review, pagination and publication markers. Approval refreshes the existing scheduled-work table. No shift-swap workflow is included.

## Verification
- Isolated SQLite API tests passed: permissions, duplicates, same-shift rejection, stale requests, actual assignment updates, approved leave, rollback, publication markers and template history protection.
- Phase 39 device, Phase 31 roster/break, extended CRUD and shift consolidation regressions passed. Mocked MySQL structural audit passed after updating prior inventory assertions (130 implemented extensions, 91 foundations). Source audit regenerated: 290/380 SQL references, 90 without detected references, 829 API registrations, 75 feature contracts. References do not certify live MySQL or end-to-end workflow completeness.
- TSX syntax transpilation passed. Full frontend build, type checking, browser testing and live MySQL execution not performed. MySQL/Docker not available in this environment. Existing direct roster editing can change a roster after approval; the new workflow checks current state at approval, not a versioned assignment history.
- Run VERIFY_SHIFT_REQUEST_OPERATIONS.bat in a clean extracted test copy without server/.env. Run TEST_SHIFT_REQUEST_OPERATIONS_ISOLATED_MYSQL.bat only in a disposable Docker test environment. Back up existing data/configuration and verify in staging before production. Never reset existing MySQL volumes.



---


<a id="guide-signup-install-guide"></a>

## Source: `SIGNUP_INSTALL_GUIDE.md`

# SASS HRM — Employee / HR / Administrator signup + MySQL setup

This is the **existing v4.6 SASS HRM project with an expanded signup-settings patch**, not a new application or a database reset. It keeps existing screens and modules.

## What is included

- `/sign-in` has **Create Employee / HR / Admin account** immediately under Sign In.
- `/sign-up` shows three explicit role choices and a full applicant form (name, sign-in email, work email, role, designation, department, location, work mode, password and confirmation).
- New requests go into the **MySQL** `account_signup_requests` table with status `Pending`, a salted password hash, dates and review fields. They do **not** create a login yet.
- An existing HR Administrator opens **People Management → Account Provisioning** to review an applicant, approve or reject it. Admin approvals require a written note of the independent identity check. Approval inserts an active `employees` record and matching `account_access_tiers` record; the signup request is updated to `Approved` and its duplicate password hash is cleared. Employees receive a generated `SASS-...` staff ID and database-generated numeric ID.
- HR Sub-Admin is stored as the limited `manager` role, not full administrator.
- **Public sign-up settings** are on that same Account Provisioning page: enable/disable public signup, individually allow Employee / HR Sub-Admin / HR Administrator requests, and optionally restrict sign-in and work emails to one company domain. Settings persist in `account_signup_settings` and are checked **server-side**, not just hidden in the browser.
- Expired pending signup requests older than 14 days are redacted and marked `Expired` when the applicant retries, allowing a new application. Administrators can filter their review list by status.

## IMPORTANT: Existing installations — preserve all data

1. Stop editing configuration while the stack is running. Make a **verified backup** of the existing MySQL database with `BACKUP_MYSQL.bat` and retain a copy of your existing project `.env`, `server/.env`, and Docker named MySQL volume. Verify that a backup can be restored separately.
2. Extract this ZIP to **a new folder**. Do not copy the example `.env` values over your existing secrets or reset MySQL. Transfer your **existing** environment configuration according to `docs/V4_4_1_SAFE_SCHEMA_REPAIR.md`. The database name and credentials must match between configuration files; do not blindly overwrite a live MySQL user password.
3. Start Docker Desktop. In VS Code, open the extracted `SASS_HRM_Enterprise` folder and run `CHECK_FULL_MYSQL_SCHEMA.bat` to inspect the current database. If your existing schema is incomplete, follow the guarded additive-repair workflow described in the documentation. **Do not use `02_FRESH_INSTALL_ALL_IN_ONE.sql` on a populated database.**
4. The new policy table's standalone DDL is `database/04_signup_settings_v47_ADD_ONLY.sql`. The existing signup-request table's additive DDL is `database/03_signup_requests_v46_ADD_ONLY.sql`. The full bundled DDL also includes both and is applied at service initialization. Use the guarded installer only after backup and preflight. Do not apply SQL blindly if prerequisite tables or columns are missing.
5. Start or rebuild with `START_DOCKER_FULL.bat`. In a local development deployment, open **http://localhost:5173/sign-in** and click **Create Employee / HR / Admin account**, or open **http://localhost:5173/sign-up** directly.
6. Submit the form for one account type. This displays an acknowledgement but does not yet permit sign-in.
7. Log in with an **existing authorized HR administrator** account. If this is a truly empty installation with no administrator, use `CREATE_ADMIN.bat` to bootstrap one according to the README. On **People Management → Account Provisioning**, review identity, save sign-up settings if desired, and choose **Verify & approve** or **Reject**. Do not approve an unsolicited administrator request.
8. After approval, sign in using the new account's email and selected password. Rejected or pending requests cannot sign in.

## MySQL Workbench verification (read-only queries)

Use your configured local MySQL Workbench connection (Docker example uses host `127.0.0.1`, port `3307`; verify your `.env` for the correct host, port, database and app user). Avoid printing or exporting password hashes.

```sql
USE sass_hrm;
SELECT id, name, email, work_email, requested_role, department, designation,
       location, work_mode, status, created_at, reviewed_at, reviewed_by, employee_id
FROM account_signup_requests ORDER BY id DESC LIMIT 20;

SELECT enabled, allow_employee, allow_hr_subadmin, allow_admin,
       allowed_email_domain, updated_at, updated_by
FROM account_signup_settings WHERE id = 1;

SELECT e.id, e.code, e.name, e.email, e.work_email, e.role, e.account_active,
       t.tier AS requested_access_tier
FROM employees AS e LEFT JOIN account_access_tiers AS t ON t.employee_id=e.id
ORDER BY e.id DESC LIMIT 20;
```

## Run isolated verification

Double-click `CHECK_SIGNUP_V46.bat` to run the expanded signup tests plus schema, page routing, and refresh checks. They use temporary test data and do not touch your live MySQL database. `CHECK_FULL_MYSQL_SCHEMA.bat` and `VERIFY_LIVE_MYSQL.bat` are for the actual installation.

## Safety and limits

- **Admin registration is a request, not an anonymous administrator creation**. Never allow public signup to grant admin access directly.
- Raw passwords are never stored. Both the request and approved employee use PBKDF2 salted hashes; the copy in a reviewed request is redacted.
- Company email domain restrictions are **not email ownership verification**. Verify identity and corporate authorization with independent records before approval.
- Before public Internet exposure, add verified email ownership, application gateway rate limiting and/or CAPTCHA, TLS, secure secrets and deployment security review. This build is **not certified for production Internet exposure**.
- This package was tested with SQLite-isolated FastAPI signup flows and source-level checks. The actual MySQL/Docker browser environment was not available here. Run the live scripts on your computer before using real employee data.



---


<a id="guide-upload-audit-release-notes"></a>

## Source: `UPLOAD_AUDIT_RELEASE_NOTES.md`

# SASS HRM Enterprise: upload audit and fixes

This full source bundle builds on the Leave Management release. It does not install itself, import examples into your database or reset existing settings.

## Where to check uploads

Sign in as an HR administrator. Open **Administration settings → Company setup, HRIS import & upload readiness → Upload settings & readiness**. The panel shows supported file types, application limits and configuration checks with links to each workflow. Its status is not a live test upload, and hosting limits can be lower. Existing role, consent and preview restrictions still apply.

| Workflow | Supported inputs | Application limits and behavior |
| --- | --- | --- |
| Employee HRIS settings and import | CSV, XLSX | 10 MiB; 1–5,000 data rows as configured. Draft worksheet/row limit now apply to column inspection without saving. Confirmed import creates inactive accounts only. |
| Candidate Search & Database | XLSX | 25 MiB and 100,000 data rows. Identical re-upload does not duplicate candidates; originals are archived. |
| JD Library in Candidate Search and Recruitment ATS | CSV, XLSX | 512 MiB and 1,000,000 data rows, subject to host limits. Use the named Job Descriptions sheet or first worksheet. See the [large-import guide](../JD_MILLION_ROW_IMPORT_GUIDE.md) for the CLI alternative. |
| Excel & module data center | CSV, XLSX | 2 MiB and 500 data rows. Create-only for offices, task templates and service categories. |
| AI Knowledge Studio | CSV | 250 KB browser file limit; up to 50 articles. Validated imports are drafts, never automatically published. |
| My Profile | Static JPEG, PNG, WebP | 2 MiB and 8 MP. Server normalizes to JPEG and strips metadata. |
| Attendance evidence | JPEG, PNG, WebP | Live browser camera, explicit consent and encrypted storage; up to 2 MiB and 8 MP. Optional and off by default. |
| Secure Document Vault | PDF, PNG, JPEG, UTF-8 TXT | 2 MiB per file and 30 files per employee. Requires a valid persistent key and working ClamAV scanner. |

The older 250-record employee batch API and the Windows CLI import utilities remain separate. The Employee Documents register, receipt references, and similar fields store metadata or references, not binary attachments. The Employee Documents register now links to the encrypted vault.

## Fixes

- Employee HRIS column inspection uses the worksheet and row limit currently selected in the form. Invalid CSV is rejected, upload/processing errors are clearer, and long preview/commit work no longer runs on the API event loop. If the connection drops on commit, check import history before retrying.
- Employee HRIS and master-record confirmation tokens now bind to the filename as well as file contents. After installing this update, run a fresh preview for any uncommitted upload.
- JD imports return a clear validation error for damaged workbook structure and close parser resources. The row ceiling is unchanged. Candidate, JD and master file pickers prevent selection changes while processing and provide clearer file-limit and retry messages.
- Profile photos can be selected when a browser reports a generic MIME type; the server still validates and re-encodes the actual image. AI Knowledge Studio rejects files that are not non-empty UTF-8 CSV.
- An invalid photo-encryption key, timezone, or device setting no longer breaks the attendance methods screen. Upload stays unavailable until photo settings are valid. Existing encrypted evidence remains protected.
- The vault waits for complete, bounded scanner replies instead of assuming one TCP read returns a full response. Missing keys, unavailable scanners and unconfirmed clean scans remain fail-closed.

## Safe upgrade

Back up the existing project and MySQL database. Preserve the existing `server/.env`, vault and attendance encryption keys, and MySQL volume. Rebuild or redeploy the backend and frontend together from this package using your existing launch/deploy method. Do not rerun first-time setup or reset the database. This update adds no database migration. For optional services, see [vault setup](FILE_UPLOAD_QA_AND_SETUP.md) and the attendance environment examples in `server/.env.example`. Do not send secrets in chat.

## Verification

The regression suite uses synthetic files and SQLite, with a local ClamAV protocol simulator rather than an actual antivirus engine. It covers admin/owner controls, successful uploads, invalid inputs, duplicate handling, preview binding and encrypted storage. Backend regression scripts and the TypeScript/Vite production build passed. No production installation, live MySQL transaction, physical camera, real ClamAV signatures, Railway/Vercel upload, or one-million-row load test was verified. Use the readiness page and try small synthetic files on the installed stack before handling real employee data.

Run `CHECK_FILE_UPLOAD_SETTINGS.bat` for the isolated Windows test suite or run the scripts listed in it from `server`.



---


<a id="guide-workspace-integration-controls"></a>

## Source: `WORKSPACE_INTEGRATION_CONTROLS.md`

# SASS HRM Enterprise: Workspace Integration Controls

This full package includes the latest Team Leave & Coverage, My Requests & Shortcuts, Notification Inbox, My Calendar and My Account Security updates. There is no new database migration.

## What's new

- **My Requests & Shortcuts → Module to pin** now includes **Team leave & coverage** and **My Account Security**. Both open the existing pages. Shortcut ownership, the eight-slot limit, and protection from a stale save are unchanged.
- A new automated employee journey checks these pages together. It simulates the organization crossing into a new year, then submits and approves leave. It checks that the pending request does not count toward coverage, approval appears in Calendar, Coverage and filtered history, and the employee receives an inbox notification. Archiving that notification does not change the approved request. It also checks account isolation and revocation across the affected endpoints.

## Verify before deploying

1. Run `python scripts/test-consolidation.py --jobs 8` to run the new journey and existing API checks with isolated SQLite. Use `npm run build` in `web` for the frontend production build.
2. For browser verification, use a separately seeded staging copy. The individual smoke scripts are under `tests/`. Check the two new shortcuts, the leave approval journey across the five pages, and session revocation from two separate browser contexts. Do not point the browser tests at a live database.
3. For the existing disposable MySQL 8.4 schema test, set `MYSQLD` to that executable and run `python tests/workspace_mysql_schema_smoke.py`. This checks schema installation and preservation, not application API behavior. Validate the application workflows separately on a disposable MySQL-backed instance.
4. Keep existing volumes and back up before deployment. Deploy frontend and backend together.

The release's automated journey uses FastAPI and disposable SQLite fixtures. The browser and MySQL executables were not available for a live staging run. No production environment was changed.



---


<a id="guide-workspace-manual-controls-release-notes"></a>

## Source: `WORKSPACE_MANUAL_CONTROLS_RELEASE_NOTES.md`

# SASS HRM Enterprise: workspace controls upgrade

This is the full White and Blue project, based on the attached AI Assistant release. It keeps the borderless login, Overview, Products, Projects, and floating assistant.

| Page | What you can manage |
| --- | --- |
| Team leave & coverage planner | HR admins and managers can add, edit, and delete advisory backup plans. Managers are limited to themselves and their direct reports. HR admins can set the absence warning threshold and restrict warnings to weekdays. Employees see plans naming them, without internal handover notes. |
| My requests & shortcuts | Add, edit, or delete private drafts; open the relevant module to submit separately. Add, replace, reorder, and remove shortcuts. Save history category, status, and page size defaults. Submitted history and approvals remain unchanged. |
| Notification inbox | Search, sort, mark read or unread, archive, and restore HR notifications. Set unread-only and compact display preferences. Add, edit, complete, reopen, or delete separate private reminders. Their due dates are for prioritization, not scheduled messages. |
| My calendar | Add, edit, duplicate, or delete private events. Jump to a date and filter personal or official events. Save week start, event visibility, and a default time. Calendar exports exclude private events and their notes unless explicitly enabled. Official HR entries are read-only. |
| My Account Security | Change your password, sign out all sessions, select the sign-in history display limit and time zone, and manage your own security checklist. The checklist does not enforce security policy. Official login and audit histories cannot be edited or deleted. |

## Update an existing installation

1. Stop the running frontend and backend. Back up your project folder and the existing MySQL database. Keep Docker/MySQL and its data volume intact.
2. Extract the ZIP to a separate folder. Merge its contents into the existing White and Blue project folder, keeping your existing root, server and frontend `.env` files. Do not rerun `SETUP_SASS_HRM.bat`, reset MySQL volumes, or use the fresh-install SQL on a populated database.
3. The supported backend schema installer adds eight tables and does not remove existing tables or records. If schema changes are managed separately, have your database administrator apply `database/27_WORKSPACE_MANUAL_CONTROLS_ADD_ONLY.sql` to a verified staging copy first. The file has no database-selection statement; select the intended database before running it. If upgrading from a version that did not include Products and Projects, refer to that release's additive migration too.
4. Restart using the usual launcher for that folder. For the split Windows setup, start MySQL and run `START_LOCAL_DEV.bat`. Check `http://localhost:8000/api/ready`, then open `http://localhost:5173` and verify the five pages with an authorized test account.
5. Built-in HR assistant functions still work without a model API key. OpenAI drafting/chat still requires the documented server-side configuration. No API key, production credentials, or live HR records are bundled.

## Checks

Build the frontend with `npm ci` and `npm run build` in `web`. The isolated API suites in `server` are `workforce_planning_v36_test.py`, `self_service_v31_test.py`, `workspace_v30_test.py`, `calendar_v27_test.py`, and `security_center_v45_test.py`. `ai_copilot_test.py` verifies that confirmed calendar actions still work. Use `python schema_audit.py --file-only` for static schema coverage. These tests do not certify a live MySQL or Windows installation.



---


<a id="guide-workspace-persistent-settings-release-notes"></a>

## Source: `WORKSPACE_PERSISTENT_SETTINGS_RELEASE_NOTES.md`

# SASS HRM White and Blue: Persistent Workspace Settings

This is the full release. It includes the existing White and Blue design, Overview, Products and Projects, floating AI assistant, and the manual controls from the previous workspace release.

## New features and database links

| Page | What changed | Database support |
| --- | --- | --- |
| Team leave & coverage planner | Save holiday visibility, plan status, and “my assignments” filters. HR can save a default department. Managers and HR see a warning when backups already have approved leave; reasons and leave types are not disclosed through the warning. | `leave_coverage_personal_preferences`; the warning reads existing approved leave. |
| My requests & shortcuts | Pin private drafts and move them between Drafting and Ready to submit. Search, filter, and sort drafts. Ready does not submit anything. Existing shortcuts/history remain. | `self_service_draft_organization` references the existing private draft. |
| Notification inbox | Set notification order, page size, and default reminder view. See Due and Upcoming reminders and overdue badges. Restore defaults when needed. | `employee_inbox_display_defaults`; existing inbox preferences, notifications, and reminders remain. |
| My calendar | Create, rename, delete, assign, and filter private color-coded categories. Deleting a category keeps its events. Categories are included in exported files only if the account opts into exporting private events. | `employee_calendar_categories` and `personal_calendar_event_categories`; official HR dates remain read-only. |
| My Account Security | Set the checklist's default view, sort, and suggested due date. Search, filter overdue items, and complete or reopen an item directly. These checklist settings are personal, not security enforcement rules. | `employee_security_checklist_settings`; password and session controls remain separate, and users cannot edit the official sign-in history. |

The package defines **286 MySQL tables**, including the six new ones above. The five pages rely on **36 distinct existing and new tables**. Per-user settings and private records are scoped to the signed-in account. No production HR records or credentials are bundled.

## Update an existing installation

1. Stop the HRM frontend/backend and back up your project folder and MySQL. Keep Docker/MySQL and the existing data volume intact.
2. Extract the ZIP to a separate folder. Merge it into your existing installation while keeping its root, server and frontend `.env` files. Do not rerun `SETUP_SASS_HRM.bat`, reset the database volume, or run the fresh installer on an existing database.
3. On restart, the normal backend installer adds missing tables. If your DBA applies migrations separately, use `database/28_WORKSPACE_PERSISTENT_SETTINGS_ADD_ONLY.sql` against the intended existing database. Apply `27_WORKSPACE_MANUAL_CONTROLS_ADD_ONLY.sql` first if the previous workspace release was not installed. For earlier versions that predate Products and Projects, also review `26_PRODUCT_PROJECT_CATALOG_ADD_ONLY.sql`. These files use your selected schema; they do not select it for you.
4. Restart with your normal launcher. For the split Windows installation, start MySQL, then use `START_LOCAL_DEV.bat`. Check `http://localhost:8000/api/ready`. Open `http://localhost:5173` and test with an authorized account.
5. Run **`CHECK_WORKSPACE_MYSQL.bat`** from the project folder for a read-only check of the five pages' table access and required columns. Or run `python workspace_database_readiness.py --live` from the backend Python environment inside `server`. It checks the configured database without applying migrations or reading any HR rows. For a bundled-schema-only check, omit `--live`.

For a **new, empty installation only**, follow the base setup guide or your DBA's fresh-install process. The authoritative DDL in `server/mysql_schema.sql`, the manual application schema and the fresh installer agree.

## Verification

- Chromium with synthetic accounts and an isolated test database exercised all five pages, including reload persistence and permissions.
- MySQL 8.4.13 initialized the full schema on a disposable instance without opening a network connection. A second synthetic schema installed the previous 280-table baseline, then applied the upgrade twice. Tests checked that preexisting records were preserved, new settings could be stored, and deleting a category did not delete its event.
- This did not connect to your MySQL server or verify the application end to end against a running MySQL server. Use the read-only checker on your installation before rolling out broadly.

To reproduce the MySQL engine check, use `tests/workspace_mysql_schema_smoke.py` with a local MySQL 8.4 binary. This test uses a new temporary data directory and does not read your `.env`.



---


<a id="guide-workspace-workflows-release-notes"></a>

## Source: `WORKSPACE_WORKFLOWS_RELEASE_NOTES.md`

# SASS HRM White and Blue: Workspace Workflow Upgrades

Open **Settings → Workspace settings by page** for links to all five modules. Existing role access still applies. These are the module changes:

| Page | New controls |
| --- | --- |
| **Team leave & coverage planner** | Select a calendar day to review approved absences and manual assignments separately. Filter to dates with warnings. Managers and HR can see exact-date warnings for backup leave or double-booking and start a plan for the selected date. Other leave details are not shared. No leave or approval is changed. |
| **My requests & shortcuts** | Duplicate a private draft for reuse. The copy is a separate unpinned draft and is not marked ready or submitted. Save or reset the preferred draft module, view, and sort independently of submitted history. Search terms are not saved. |
| **Notification inbox** | Select notifications on the current page and confirm a batch action: mark read or unread, archive, or restore. The API checks ownership and archive state before applying the action. System notification text is never changed or deleted. |
| **My calendar** | Switch between Month and a date-grouped 7-, 14-, or 30-day Agenda. Save both defaults. Navigate to a date, add or edit private entries, and keep official events read-only. Official date-range results include spanning leave and holidays relevant to the signed-in office. Exports still omit private events without opt-in. |
| **My Account Security** | Download your own retained successful sign-ins as a UTC-only CSV, with optional inclusive dates. The file contains timestamps only, not account identifiers, device information, IP addresses, or credentials. This does not alter sign-in history. |

## Existing installations

1. Stop the running app. Back up the project folder and MySQL database.
2. Extract the new ZIP separately and merge into the configured installation. Keep its `.env` files and existing database volume. **Do not rerun setup** or apply the fresh-install SQL to a populated schema.
3. On restart the normal backend installer creates the missing tables. When a DBA handles schema changes, use `database/29_WORKSPACE_VIEW_DEFAULTS_ADD_ONLY.sql` on the intended schema. It adds only the two view preference tables. If starting from a release older than the previous workspace version, apply any missing earlier additive migrations first (see `WORKSPACE_PERSISTENT_SETTINGS_RELEASE_NOTES.md`).
4. Start the appropriate launcher for the existing installation, then check `http://localhost:8000/api/ready`. Run `CHECK_WORKSPACE_MYSQL.bat` for a read-only check of the 39 distinct MySQL dependencies of the five pages.

For a new empty database, the bundled fresh-install definition contains **288 tables**. No production data, keys, or credentials are included.

## Verification

The frontend production build, browser workflows with synthetic accounts, isolated API tests, and schema checks were exercised. MySQL 8.4 executed the bundled fresh schema, applied the additive changes twice, and verified preservation of test records and persistence of new view defaults on temporary data. No running production MySQL database or Windows installation was used.



---


<a id="guide-world-time-zones-release-notes"></a>

## Source: `WORLD_TIME_ZONES_RELEASE_NOTES.md`

# Worldwide time zones in SASS HRM

The searchable picker includes all 598 identifiers in the bundled [IANA 2026f catalog](https://www.iana.org/time-zones/releases), including UTC, regional identifiers and compatibility aliases. Type a region or city to narrow the dropdown, then select the zone. The list does not require an external service or a modern browser time-zone registry.

Updated screens:
- Organization Settings: company identity and office add/edit.
- Company Setup: organization profile.
- My Profile & Settings: personal profile time zone.
- Excel Data Center: manual office add/edit.
- Floating SASS AI Assistant: office actions.
- My Account Security: sign-in display settings. Browser time zone and UTC are still available. Older browsers that cannot format a selected identifier show explicitly labeled UTC for affected timestamps.

Existing selections stay as saved. Security history export remains in UTC. This update does not change attendance's deployment-level `ATTENDANCE_TIMEZONE`, payroll, calendar event timing, or stored sign-in timestamps.

## Update an existing Docker installation

Back up the project and database. Extract this ZIP separately and merge its files into the existing project, keeping the original `.env` files and MySQL volume. Rebuild the backend and web app with the usual launcher; do **not** rerun setup or reset MySQL. The API's existing schema installer widens the personal display timezone column in place once, without changing saved values. The same database account needs its usual schema-migration permissions. Check `/api/ready` after startup.

## Validation and catalog refresh

Run `python server/world_timezone_catalog_test.py`, `python server/security_center_v45_test.py`, and `npm run build` in `web`. The catalog test checks the MySQL migration guard with a mock connection; it does not run the schema upgrade on a live installation. To refresh the bundled identifiers after upgrading the Python `tzdata` package, run `python scripts/generate-iana-timezones.py` from the project.
The frontend build, rendered selector, and isolated organization, profile and security API tests passed. Full browser click-through and a live MySQL upgrade were not verified for this update.

