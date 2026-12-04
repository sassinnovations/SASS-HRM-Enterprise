# SASS HRM Enterprise — Phase 7 upgrade

Based on Phase 6. All 40 SQL files are unchanged; no new schema migration or production data change. 380 tables, 75 feature contracts, 76 frontend URLs, 531 API method/path combinations. 197 tables have static SQL references; 183 do not. 184 foundation tables still require workflow implementation or review; 37 extension workflows are implemented.

## Changes
- Assets: HR-admin manual reservation register using asset_reservation_requests. UTC whole-second intervals, active employee checks, approved overlap prevention under parent asset lock, cancellation preserves history. Approval does not assign, transfer, or physically reserve equipment; existing asset lifecycle is separate. Maintenance status blocks approval at approval time only. No automated notifications or resource scheduling.
- Employee Voice: confidential HR-only resolution milestones using employee_voice_resolution_milestones. No self-review, completed records immutable, resolution and closure require all recorded milestones completed. Notes are not published to employees by the new register.
- Development plans: HR-admin evidence reference register using development_milestone_completion_evidence. Manual review, finalized evidence protected, completion requires at least one accepted record and no pending review if any evidence records exist. No attachment upload or external evidence verification; no automatic appraisal rating. Existing no-evidence completion remains allowed.
- Shared feature management: clear previous parent's records immediately on selection changes and disable submit until the selected records load. Other existing settings controls retained; not an atomic multi-user concurrency solution.
- Refreshed all static coverage inventories and added a dedicated isolated MySQL 8.4 launcher. No arbitrary table editor.

## Verification
112/112 backend test scripts passed after rerunning two inventory tests whose expected foundation count needed updating from 187 to 184. Original and rerun logs are included. All 69 frontend non-declaration TS/TSX files passed transpilation (not type checking or a production build). All 40 prior SQL files byte-identical. Static page, feature registry, API and database coverage checks passed. Full frontend build blocked by unavailable offline npm dependencies; live browser test blocked by missing staging/test credentials. Docker/MySQL not installed, so live MySQL test was not executed. Existing historical schema hash mismatches remain unresolved; external SMTP, AI and biometric integrations remain unverified. No live production data accessed.

## Deployment
1. Back up current installation and database; do not delete/reset MySQL volumes. Extract this archive in a separate directory.
2. Restore existing local configuration using RESTORE_EXISTING_CONFIG.bat with the previous project directory. Do not overwrite existing production secrets. New installations use SETUP_SASS_HRM.bat.
3. Run VERIFY_FULL_FEATURE_INTEGRATION.bat and TEST_PHASE7_ISOLATED_MYSQL.bat. The latter uses a separate disposable container, not the existing database.
4. Install schema only if tables are missing. Rebuild and start using START_DOCKER_FULL.bat. Verify CHECK_ALL_DATABASE_CONNECTIONS.bat and VERIFY_BUILD_AND_LIVE_STACK.bat in staging before production deployment.

## Remaining
This is a partial integration upgrade, not a guarantee that all settings, workflows or buttons work. Remaining foundation workflows, MySQL concurrency, full frontend build, live browser interactions and external providers require implementation or verification.
