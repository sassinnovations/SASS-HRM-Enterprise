# Payroll Processing Workbench – reliability release

Baseline: SASS_HRM_ENTERPRISE_PAYSLIP_DOWNLOAD_FIX.zip. All previous application modules and database schema files are retained. No production database was accessed.

## Changes
- Monthly & yearly archive: refresh in place after successful workbench reloads and individual draft corrections, even when the run status is unchanged. Selected archive employee/year/month remain intact. Open payroll run carries the archive employee into the run editor. The seven-column table stays unchanged.
- HR annual preview summary includes the saved draft/reviewed and published months, deduplicated by month and calculated in cents; unverified manual placeholders are identified separately. Official published-only totals and downloads remain separate.
- Individual payslip management: download HR-only draft/reviewed PDF and Word previews directly from the selected run; official documents remain published-only. Preserve selected employee after a correction; prevent a late correction callback from jumping to a different run. Existing logo upload/replace/delete remains; no restore-original button was added.
- Run recalculation, reopen and deletion: updated client supplies the snapshot review token, validated against locked current rows before writes. Legacy API calls without a token remain compatible. Recalculation still intentionally discards manual corrections, after explicit confirmation.
- HR CSV export includes reimbursements, total earnings and total deductions, so net pay reconciles. Personal and HR CSV responses use no-store and nosniff headers. Browser CSV download retains the object URL long enough to initiate the download.
- Reviewed run: show publication blockers for disabled server configuration, independent approval and changed salary inputs. Do not bypass any finance or authorization checks.

## Verify and install
1. Back up existing database (BACKUP_MYSQL.bat); use a separate staging copy and preserve environment configuration.
2. Rebuild frontend/backend using existing deployment procedure (START_DOCKER_FULL.bat for the Docker configuration). If running development servers separately, restart both and hard-refresh the browser.
3. In Payroll workbench select employee/year/month; check the saved salary package and adjustment; open or generate the monthly snapshot. Use HR preview PDF/Word before publishing. If no saved snapshot exists, there is no valid document to download. If pay date is unset, enter the actual date in the individual draft correction editor.
4. Review checklist and publication require qualified finance review, PAYROLL_PUBLICATION_ENABLED=1 after verification, and a second authorized HR administrator when dual approval is enabled. Do not disable controls merely to expose a document; HR previews are available before publication.
5. Run the existing payroll document and backend regression launchers on clean staging test data. Do not reset or delete the existing MySQL volume.

## Limitations
- Targeted tests use isolated SQLite, not real MySQL. No concurrent MySQL, complete browser, or full production frontend build certification. Offline npm install fails because Vite 5.4.21 is not cached. The entire repository regression suite was not run.
- No new post-publication correction workflow, automated attendance deductions, automatic payment or statutory filing. Existing tax rules and salary packages still require qualified finance verification.
- Company-wide ZIP exports remain published-only; employee official documents are published-only. HR previews are explicitly unofficial. Existing 380 table definitions and all 40 SQL files retained.
- See verification_payroll_workbench_fix/ for actual current-run logs; older logs are historical evidence, not current verification.
