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
