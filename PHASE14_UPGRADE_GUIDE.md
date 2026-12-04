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
