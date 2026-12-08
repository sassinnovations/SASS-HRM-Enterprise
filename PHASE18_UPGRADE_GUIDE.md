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
