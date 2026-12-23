# Phase 57: Advisory retention rules and retention-hold requests

Open **People Management → HR data quality center** with an HR administrator account.

## Advisory retention rules

- Add a reviewed rule for a resource category or edit its retention period, description and advisory status. A saved rule’s category is fixed.
- Find rules by resource, description or reviewer; filter by advisory status or recorded hold flag; sort and save a personal view.
- See who reviewed a rule and which fields changed. The editor rejects stale updates and cannot remove a recorded hold flag. Disabling the advisory rule does not clear that flag. Rules are not hard-deleted through this editor.

## Advisory retention-hold requests

- Submit a request for an existing employee or candidate record ID. The requester can edit the reason or cancel a pending request. The target is fixed; cancel and submit a new request if the wrong record was selected.
- A different HR administrator can approve or reject a pending request with a reason. The reviewer must reload if the reason or target changes after opening the form. The decision, actor and reason remain visible in the audit history.
- Search by #request ID, record ID, reason or HR requester/reviewer. Filter by status and resource, use the **Awaiting my review** queue, or save/reset the personal view.
- Do not enter credentials, personal record contents or confidential source documents into free-text fields.

## Safety and database

**Neither section deletes records, schedules deletion, enforces deletion holds, clears existing hold flags, or changes access permissions.** Approving an advisory request does not update the separate retention-rule hold flag. Phase 57 reuses the Phase 56 review, rule, settings and audit tables, so it needs no schema migration. Update both the frontend and backend together: a hold decision now requires the resource, record ID and reason that the reviewer saw.

No changes were deployed. Build in a separate staging folder, preserve existing configuration and data backups, and use the read-only MySQL readiness check. Do not reset database volumes or run fresh-install SQL against existing data.

## Verification

The production frontend build, nine frontend checks, both legacy governance/privacy regressions, and the isolated advisory workflow checks passed. Approval left the synthetic employee, candidate, retention-rule and export rows unchanged. A separate role smoke run passed 225 representative requests across 75 features. Live MySQL and authenticated browser workflows were not verified.

## Reproduce the checks

Use synthetic data and a clean test copy without server/.env. From the project root:
- python server/advisory_retention_phase57_test.py
- python server/governance_controls_test.py
- python server/import_privacy_controls_test.py
- node --test web/tests/advisory-retention.test.cjs (install web dependencies first)

On staging, use two HR accounts and a non-HR account. Check protected flags, independent review, reason changes while a review is open, cancel/history, and personal view isolation. Validating SQLite and the bundled schema is not a substitute for testing live MySQL and authenticated browser workflows.
