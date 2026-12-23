# Phase 56: Independent data-access reviews

Open **People Management → HR data quality center → Independent data-access reviews** as an HR administrator.

- Record a request with its resource type and business purpose. The requester can edit or cancel it while pending. An independent HR administrator can approve or reject it with a reason. You cannot approve your own request, change another requester’s entry, or edit a finalized decision.
- The decision form shows the exact resource and purpose being reviewed. If the requester changes either one while a reviewer has it open, the API rejects the decision and asks the reviewer to reload. The newest case details and audit history are available next to each request.
- Search by request ID, purpose, requester or reviewer; filter by resource, status or queue; sort and page through results. The **Awaiting my review** queue excludes your own requests. The summary separates pending, approved, rejected and cancelled cases.
- Save, load, or reset your preferred queue, status, resource, sort, and page size under **Personal review settings**. These settings belong to your HR account and do not store search text. Pending and finalized cases remain in the register.

## Safety boundary and database

An approval is a governance record, not a permission change, account role change, download or export. Do not enter credentials or personal document contents into the request or decision fields. There is no hard delete or grant/export action in this feature.

Phase 56 reuses the existing Phase 55 schema. The review table stores the request and decision, the audit table stores the event history, and the existing per-account settings table stores saved views. There is no new migration. Upgrade both frontend and backend together: the access-decision API now requires the resource-and-purpose snapshot from the current frontend, so an older frontend cannot make a blind decision. The evidence register and advisory retention controls remain separate.

## Verified in this release

The production frontend build and eight frontend checks passed. The isolated SQLite access review test covered role separation, stale decisions, saved settings, audit rollback and unchanged permissions/export records. The existing governance regression and 225 representative API checks across 75 distinct features also passed. Live MySQL and authenticated browser interactions remain unverified.

## Staging

Use a clean staging folder. Preserve existing configurations, data and backups. Do not run fresh-install SQL or reset a populated database. No live system was changed for this release.

- Build the frontend with npm ci and npm run build in web.
- From the project root, use an isolated test copy to run python server/independent_access_phase56_test.py, python server/governance_controls_test.py, and node --test web/tests/independent-access.test.cjs after installing dependencies.
- On staging, use two HR test accounts plus a non-HR test account. Rehearse creating/editing, requester-only cancellation, rejected self-approval, changed-purpose rejection, independent approval/rejection, and loading/resetting the personal view. Confirm that account roles, data grants and exports remain unchanged. Verify the existing tables with the read-only MySQL readiness check before deploying.
