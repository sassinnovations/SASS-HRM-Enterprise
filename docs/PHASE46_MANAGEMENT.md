# Phase 46 — Management controls

Base: Phase 45. Existing theme, artwork, routes, SQL files and removed navigators preserved.

## Functionality
- Recruitment Workspace: select vacancy, search and list screening templates, add/edit/delete own unused drafts, independent approval, retire approved templates, create a revision. A template is an instruction reference, not a questionnaire engine. No automatic scoring, candidate disposition, or external integration.
- Candidate screening responses: existing table referenced only for linked-history protection; response editing and scoring not implemented. Single, import and clear-all candidate deletion paths reject linked screening responses.
- Time & attendance: searchable paginated device selection, HR-only active employee selection for mapping, confirmed deletion of inactive unused devices. Linked mappings (including revoked), maintenance, observations, checkpoints, external batches and recorded last-seen activity prevent deletion. Existing device edit and revocation preserved.
- New writes use parameterized SQL and shared MySQL adapter, role checks, and transactional audit. Existing SQL files are unchanged. If required tables are missing, use existing read-only audit and reviewed additive migrations.

## Verification
Run `scripts\windows\VERIFY_MANAGEMENT_PHASE46.bat` on a clean test copy for isolated SQLite tests. `scripts\windows\TEST_MANAGEMENT_PHASE46_ISOLATED_MYSQL.bat` launches a fresh disposable MySQL 8.4 database; Docker is unavailable in the build environment so this was not executed against MySQL.

Passed: new management API tests, previous device mapping, attendance, recruitment quality, candidate library, extended CRUD, mocked schema audit, static route audit and branding checks. Six changed/new TypeScript files parsed successfully; this is not a full TypeScript typecheck or production build. Two older inventory assertions updated for the new table counts. Full browser and live MySQL tests remain pending.

Source inventory: 380 tables, 295 with detected SQL references, 85 without; 134 implemented extension tables, 87 foundation tables, 842 API method/path registrations. One newly referenced table is protection-only. These figures are not full end-to-end certification.

Do not reset MySQL volumes. Back up, restore prior configuration in separate extracted directory, run live structural checks and rebuild.
