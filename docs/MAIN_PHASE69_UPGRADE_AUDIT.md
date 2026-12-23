# Main → Phase 69 upgrade audit

23 December 2026. This audit compares the uploaded original Main archive with the separately saved Phase 69 release. All Phase 69 runtime files are included byte-for-byte. The two original archives are unmodified; the merge is a new ZIP. The original Main has no unique active modules to preserve beyond the identical shared files: all 18 Main-only files have explicitly documented retirement or generated-cache reasons (see the companion manifest).

## Fresh verification against the upgraded source
| Check | Result |
| --- | --- |
| Archive integrity and file-by-file comparison | PASS, 1,141 original content files retained, 169 updated, 370 added, 18 retired/generated files excluded. All 1,680 Phase 69 files byte-identical. |
| Python source parsing | PASS, 384 server/script/helper files, no syntax errors. |
| All registered feature contracts, role-scoped representative GET | PASS, 74/74 feature contracts, 222/222 expected status codes: 186 HTTP 200, 36 HTTP 403. Actual per-feature result matrix: `MAIN_PHASE69_FEATURE_API.csv`. |
| Frontend automated tests | PASS, 13/13. |
| TypeScript/Vite production build | PASS, 1,729 modules transformed; all three generated frontend files identical to earlier Phase 69 build. Existing >500 kB JS bundle warning is non-blocking. |
| Ten focused backend tests | PASS, 10/10: calendar_v27, calendar_official_range, identity_mail, notification_delivery_phase60, payroll_workbench_controls, recruitment_quality_controls, leave_management, compensation_ops, ai_copilot, employee_directory_code_edit. |
| Cumulative retired-feature API regression | PASS: retired route/schema/kind checks, plus retained attendance correction, overtime, shifts, historical payroll, benefit enrollment and verification, recruitment, career, timesheets, tasks, onboarding, assets, exit clearance, policies, Excel workbook, HRIS, data quality, planner, training, goals, products and projects. |
| Database structure | PASS: 311 tables, 2,394 columns, 500 foreign keys, 30 additive migrations; no retired tables, foreign-key types agree. |
| Original Main → Phase 69 upgrade simulation | PASS: 380 original tables → 311 retained; exactly 69 prior retirement allowlist items, 310 retained table DDL byte-identical, only retired `default_department` preference column removed from the other. No new FK/index, no retained FK to retired table. Read-only dry-run leaves all simulated data intact; wrong database and unexpected retained FK are refused. All simulated retained record IDs and other view settings preserved; only `page_display` rows excluded. |
| Candidate preloads | PASS: zero bundled candidate records and zero old role suggestions. Does not delete live recruitment records. |
| API/browser app version alignment | PASS: v4.8.0 consistent. |
| SMTP helper | PASS: synthetic .env updates for ports 465/587, parsed values correct, original MySQL settings identical, duplicate SMTP_HOST removed. Actual SMTP delivery not tested. |

## Prior evidence and limitations
The archive retains the earlier Phase 67 complete 156/156 backend regression report, Phase 68 recheck with 53 freshly passing backend scripts, and the Phase 69 calendar UI update and previous fresh build and tests. The entire 156-script suite was **not** rerun for this merge because all Phase 69 runtime files were verified byte-identical; fresh checks above were performed on the merged source. The prior Phase 67 browser run covered 150 route mounts; the current environment has no functioning Chromium executable and the Phase 69 visual layout is not freshly browser-verified. Actual live MySQL upgrade, SMTP delivery, external AI, physical biometric hardware and Windows/Docker deployment are not verified here. Production readiness requires staging checks. All fresh tests use isolated synthetic data, no production environment file, and never contact or destroy the user's live HR database. The SQL migration safety check simulates the actual original schema's metadata, but is not itself a live MySQL migration.

To re-run the direct upgrade simulation, extract the old Main ZIP separately, then run: `python scripts/check-main-phase69-upgrade.py --old-schema /path/to/original/server/mysql_schema.sql`. Follow `MAIN_UPGRADE_README.md` for safe upgrade instructions.
