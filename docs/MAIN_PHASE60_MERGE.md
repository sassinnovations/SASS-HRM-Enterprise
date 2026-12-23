# SASS HRM Main + Phase 60

This is a separate source release based on the supplied **SASS HRM Main**. The
uploaded Main ZIP and the standalone Phase 60 ZIP are not changed. The source
folder name, existing dependency versions, company branding assets, and all
existing SQL files are retained. There is no new database migration.

## What was combined

- **Phase 60 notification inbox:** the bell now refreshes when opened and while
  the tab is visible. The inbox also has a manual refresh. HR can explicitly
  opt in to in-app delivery when publishing an announcement. It defaults off,
  excludes inactive/deleted accounts, does not backfill older announcements,
  and sends no email. See [Phase 60 notification notes](PHASE60_NOTIFICATION_REPAIR.md).
- **Main SMTP setup:** Company setup & HRIS import retains the server status
  panel and **Send test email to my account**. Only an HR admin may use it, and
  the destination is the signed-in account, not an address entered in the
  form. STARTTLS and implicit TLS are supported. Configuration validity does
  not establish email delivery. See [SMTP configuration](EMAIL_SERVER_SETUP.md).
- **Earlier Phase 60 baseline improvements:** retained the coverage handover
  changes, independent access and export reviews, advisory retention rules,
  and aggregate-only quality checks, consent evidence, and correction reviews.
  The separate HRIS workbook import uses the Phase 60 branch's stronger
  mapping, preview, validation, and history controls. Phase 60's account
  visibility, export safeguards, and payroll fixes are retained where
  shared code differs. Historical Main documentation, Windows helpers, and
  the candidate-role catalog remain in the package.

## Safe staging

1. Extract to a **different folder**. Keep the original ZIP and existing
   deployment. Back up your existing database, storage and configuration before
   any later rollout; preserve your application secrets and MySQL volume.
2. Deploy frontend and backend from the **same** new ZIP to an isolated staging
   environment. The package version remains 4.8.0, so identify the deployment by
   this archive name, not the version alone. Do not run fresh-install SQL or
   reinitialize an existing database.
3. With disposable staging accounts, publish a test announcement once without
   opting in and once with the checkbox selected. Verify the latter reaches
   active test accounts only and refreshes in the bell/inbox. Verify editing it
   does not resend it.
4. Configure SMTP on the staging backend, then send the synthetic probe to
   the signed-in test admin. Check their actual inbox; SMTP acceptance is not
   proof of receipt. Use test addresses only and keep real SMTP credentials
   out of source ZIPs and browser settings.

The completed checks for this exact package are recorded in
[merge verification](MAIN_PHASE60_VERIFICATION.md). No live deployment,
production MySQL connection, or real email was attempted.
