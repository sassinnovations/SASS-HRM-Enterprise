# SASS HRM Main — complete verification and startup repairs

23 December 2026. Input: `SASS_HRM_MAIN.zip` (the verified Phase 69 source merge, SHA-256 `35a3a0c95d8a6357e69bd188c2830c3e53be4ba88c41cf5153e5fc874a181259`). New revision retains application version 4.8.0 and all 74 feature contracts, all existing pages, calendar design, branding, approved retirements and database schemas.

## Confirmed issues rectified
1. `scripts/setup-real.ps1` formerly advised running `START_MYSQL.bat`, then `CREATE_ADMIN.bat`, then `START_HERE.bat`. However, creating the first administrator requires a healthy running API container; starting only MySQL/ClamAV cannot satisfy that requirement. Corrected the sequence to start the full Docker stack and wait for readiness before creating the first administrator on an empty database.
2. An extracted upgrade folder can lack `.env` yet still target an existing named Docker MySQL volume. Fresh setup now checks Docker's actual volume-name list before generating credentials; it refuses known default/current Compose project volumes and refuses if Docker cannot be checked. It instructs users to restore the existing configuration. This guard does not modify or delete any MySQL volume. The setup launcher now propagates the PowerShell exit code across its pause, instead of obscuring any failure.
3. Removed stale v4.6 and v2.2 display labels from two Windows startup launchers. API, frontend and diagnostics remain correctly aligned at 4.8.0; no app version change.

Only launch/setup scripts and verification/documentation were edited; no production server modules, frontend UI, SQL schemas, saved data, previous feature removals, or original environment templates were changed. No live HR records were accessed or modified. The old Main package remains available in version history.

## Fresh checks
| Check | Result |
| --- | --- |
| Complete backend regression (`scripts/run-release-regression.py --workers 6`) | **156/156 passed**, all current backend scripts executed in separate temporary SQLite environments. Full results in `MAIN_RECHECK_BACKEND_RESULTS.json`. |
| Real Uvicorn loopback startup | PASS: process liveness, readiness, version, OpenAPI, empty first-install database, synthetic first-admin bootstrap and sign-in, manager/employee sign-in, 74 representative feature contracts across all three roles (222 requests: 186 expected 200, 36 expected 403). `scripts/check-main-http-startup.py` can repeat this isolated check. |
| Frontend Node suite | PASS, 13/13. |
| TypeScript/Vite production build | PASS, 1,729 modules transformed. All three build artifacts exactly match the previous Phase 69 merge; existing non-blocking JS bundle size warning remains. |
| Original Main → Phase 69 schema upgrade simulation | PASS, 380 → 311 tables, exact 69 previously approved retired tables; 310 retained DDL declarations identical, only retired planner preference removed from the other; wrong database/retained FK refused, synthetic retained record IDs preserved. |
| Offline MySQL schema | PASS, 311 tables, 2,394 columns, 500 foreign keys, 30 additive migrations. |
| Existing configuration preservation | PASS, synthetic credential consistency, configuration restore preserves bytes, refuses overwrite and mismatched credentials. |
| Docker stability static checks | PASS, compose services, isolation, healthchecks, nginx routing, build exclusions, credential mismatch rejection. |
| Startup contract static regression | PASS, correct first-admin sequence, launcher display labels, volume safety guard before generating credentials, failure exit-code contract. |
| API/version alignment | PASS, 4.8.0. |
| Python syntax | PASS, no parse errors. |

## Limits and safe deployment
Docker, a live MySQL server/driver and Windows PowerShell are not available in the QA environment. The new PowerShell guard and batch exit behavior were source-checked, not run against Docker or Windows. A safe mocked Windows regression, `scripts/test-main-fresh-setup.ps1`, is included for use on a Windows machine (it creates and deletes only its private temporary test directory). The environment also lacks a usable Chromium executable, so exact authenticated browser visual checks are still pending; the prior Phase 67 browser evidence and Phase 69 build remain available. Actual email delivery, real external AI, physical biometric devices and real production data are not certified by isolated tests. No database reset, schema deployment or real email send occurred.

For a fresh **empty** installation: start Docker Desktop, run `SETUP_SASS_HRM.bat`, run `START_HERE.bat` (or `START_DOCKER_FULL.bat`), wait for health/readiness, then run `CREATE_ADMIN.bat`. For an **existing** installation: back up and keep the existing MySQL volume and secure `.env` files, use `RESTORE_EXISTING_CONFIG.bat` as appropriate, and do not generate new credentials against that volume. Follow `MAIN_UPGRADE_README.md` for the earlier approved allowlisted cleanup, after a verified backup and review. Restart the stack without resetting volumes and confirm real service connectivity in staging before deployment.
