# SASS HRM MAIN — complete Phase 69 upgrade

**23 December 2026.** This is a new combined release, not a replacement of either original archive. Application version remains 4.8.0. The project root remains `SASS-HRM-Enterprise-main`.

**Verified maintenance update:** The full 156-test backend suite and a real Uvicorn startup/feature check passed. Four Windows setup/launcher files were corrected; the original source merge counts below remain historical. All application runtime code and schemas are unchanged. For a fresh Docker install, start Docker Desktop before setup; an existing volume requires restoration of the original configuration, not new passwords. See `docs/MAIN_RECHECK_REPORT.md`.

## Compared source packages
- Original uploaded Main (`SASS-HRM-Enterprise-main(2).zip`): 1,328 files; SHA-256 `f693ae00a5b8988c18daf58e847d18a692762af7df9f928225249134a6559569`.
- Phase 69 (`SASS_HRM_MAIN_PHASE69_CALENDAR_LAYOUT.zip`): 1,680 files; SHA-256 `d654b769f0c9c49715db7c2de6418b96d64bbd68fe3bcde026e941620c24c1cb`.

## Merge result
- 1,141 identical original files retained byte-for-byte.
- 169 shared files updated to their Phase 69 versions.
- 370 new Phase 69 files added.
- 18 original-only files deliberately excluded. They are retired feature modules, superseded pre-cleanup tests, a retired role suggestion catalog and a generated TypeScript cache. The previously requested feature removals take priority; reintroducing those files would undermine the cleaned release. The exact list and reasons appear in `docs/MAIN_PHASE69_MERGE_MANIFEST.csv`.
- All 1,680 Phase 69 files preserved exactly; only this upgrade guide, the manifest, API matrix, audit report and independent direct-upgrade verification script are added. No Phase 69 feature implementation was modified. The original Main archive remains intact.

The uploaded Main and Phase 69 share the same active product branding and root layout. The full-stack Docker compose/configuration templates and core assets are unchanged. The new package includes all 74 feature contracts, Phase 69 calendar panels, profile layout, notifications repair, custom SMTP helper, the current database/retirement allowlists, regression checks and previous upgrades. No live data or real secrets are bundled.

## Important: upgrade the existing installation, not its database volume
The old Main schema contains 380 tables; the Phase 69 schema contains 311. A direct upgrade simulation using the original Main schema found exactly the 69 previously approved retired tables and one retired planner preference column. All 310 other retained table declarations are byte-identical; no retained tables reference the retired tables. Core synthetic record IDs and retained settings were preserved. Only old supplemental feature tables and specifically retired page-display settings are cleanup candidates. This is not a live MySQL certification.

1. Stop application writers, keep the existing MySQL volume, and make a full, verified, restorable database backup and a protected copy of your existing `server/.env` and other configuration. Do not run a reset, delete Docker volumes, or replace the production database with a fresh installer.
2. Extract this ZIP in a new project directory. Restore your existing secure configuration, review the setup requirements, and test in a staging copy first. A fresh installation needs no retirements; an existing pre-cleanup installation may need the cumulative migration.
3. Review `docs/PHASE62_CLEANUP.md`, `docs/PHASE65_CLEANUP.md`, and `docs/PHASE66_CLEANUP.md`. Run the read-only plan with the actual database name: `python scripts/cleanup-retired-features.py --expected-database sass_hrm`. Do not apply until the backup has been restored/verified and the exact plan is reviewed. Follow the documented `--apply --backup-file` procedure only for the approved retired feature data. Do not delete core employee, attendance, payroll, or recruitment records.
4. Restart the application with the same MySQL database and secure environment. Run the read-only database verification in staging and verify real employee, attendance, payroll, recruitment, leave and payroll records. Configure SMTP locally using `CONFIGURE_SASS_HRM_SMTP.py` if needed; test delivery to the signed-in admin. Deploy after staging checks succeed.

See `docs/MAIN_PHASE69_UPGRADE_AUDIT.md` for the fresh test results and verification limitations. The user-entered SMTP secrets, live MySQL service, external AI provider, physical biometric hardware and browser display remain installation-specific. Existing code has not reset or contacted any production database.
