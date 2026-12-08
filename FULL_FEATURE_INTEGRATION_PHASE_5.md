# SASS HRM Enterprise — feature/MySQL integration phase 5

This release extends phase 4 without changing the existing 380-table MySQL schema or production data. It implements six explicit HR-admin registers and one employee-owned feedback workflow. These are real API and UI integrations, not automatic downstream integrations or production certification.

| Page | Table | Behavior |
| --- | --- | --- |
| Employee directory | `employee_certifications` | Manual credential register, issuer and credential reference, issue/expiry validation, created/updated metadata, revoked records retained. No external verification or auto-expiry. |
| Employee directory | `employee_education_records` | Qualification, institution, completion year and manual HR review; reviewer/time derived server-side; reviewed records immutable. |
| Employee directory | `employee_license_renewals` | Renewal dates and evidence references, manual HR review, verified status requires evidence reference; reviewed records immutable. No external validation or reminders. |
| Recruitment ATS | `recruitment_job_skill_requirements` | Structured vacancy skill requirements, required flag, experience validation, unique skills, server-side updater, closed vacancy read-only. No change to ATS matching. |
| Performance review cycles | `performance_cycle_rating_scales` | Manual labels for existing 1–5 values, duplicate prevention, editable only in draft cycles. No change to rating calculations. |
| Employee appraisals | `performance_appraisal_rating_breakdown` | Manual supplementary HR scores; score cannot exceed maximum; combined weights cannot exceed 1; immutable after manager submission or cycle closure. Not an automatic employment score or decision. |
| HR Service Center | `service_request_satisfaction_ratings` | Only the original requester can submit one rating after Fulfilled/Declined. HR may read but not submit on behalf of other employees. Non-anonymous, immutable feedback; no cross-employee access. |

All six HR registers have scoped add/read/edit/confirmed eligible-delete operations, parameter binding, parent record checks, role checks, validation and audit events. No generic table editor is added. All seven workflows have separate-transaction SQLite API tests. UI forms are mounted on the corresponding existing pages; the service feedback form is outside the toolbar.

## Audit and tests
- 380 tables, 2,968 columns, 492 indexes, 650 foreign keys. All 40 SQL files retained unchanged.
- 75 representative feature GET contracts, 76 frontend URL registrations (including alias), 531 method/path registrations, 209 mapped tables, 191 tables with detectable backend SQL references; 189 without. 31 implemented extensions (29 record registers plus learning progress and owner satisfaction). 190 tables remain classified as foundations. These metrics do not certify any entire module end-to-end.
- Selected regression checks passed: Phase 1–5 record APIs, training unit progress, leave management, employee services v20, consolidated catalog CRUD, feature-screen integrations, read-only simulated MySQL connection/schema audits, full MySQL schema parity, SQL compatibility, module provisioning/expansion tests, feature coverage, route/page checks and TSX transpilation for changed frontend files. Expected inventory-count assertions in prior tests were updated for the new workflows.
- Full MySQL transaction/concurrency testing, full production frontend build/typechecking, end-to-end browser testing, and remaining workflows are unverified. `npm ci --offline` failed because Vite 5.4.21 is not cached. Docker and MySQL are unavailable here; disposable MySQL launcher exits 2. Historical Saritha merge audit remains an inherited hash mismatch. No live production data was read or written.

## Deployment (Windows)
Extract to a separate folder. Preserve current .env configuration and database volume. Back up with `BACKUP_MYSQL.bat`. Run `VERIFY_FULL_FEATURE_INTEGRATION.bat` (offline SQLite tests), and optionally `TEST_PHASE5_ISOLATED_MYSQL.bat` (new disposable MySQL 8.4 container; requires Docker Desktop and installed server requirements). The isolated runner refuses nonlocal/non-test/nonempty schemas. It has not been run successfully against MySQL here. If schema tables are missing, run `INSTALL_FULL_MYSQL_SCHEMA.bat` only after backup. No new schema migration is required. Rebuild/start `START_DOCKER_FULL.bat`, then `CHECK_ALL_DATABASE_CONNECTIONS.bat` for read-only structural checks. Test actual workflows using staging accounts and records. Do not reset the MySQL data volume.

See `docs/FULL_INTEGRATION_AUDIT.json` and associated CSVs for table-by-table and screen/route details. Foundations not integrated in this release are still explicitly classified as requiring workflow review; they must not be treated as fully operational.
