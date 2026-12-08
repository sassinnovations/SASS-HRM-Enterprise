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
