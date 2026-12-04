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
