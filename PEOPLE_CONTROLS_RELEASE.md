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
