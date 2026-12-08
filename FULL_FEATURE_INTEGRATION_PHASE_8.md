# SASS HRM Enterprise — Phase 8

Baseline: Phase 7. Existing SQL definitions preserved byte-for-byte (40 SQL files). No deployment data, credentials or local test DB included.

## Changes
- Recruitment / Interviews: HR-only proposed reschedule times; UTC input and reference IANA timezone, pending/declined/expired lifecycle, immutable finalized proposals. Manual register only; does not modify appointments or send invitations.
- Expenses & Claims: HR-only itemization for another employee’s pending claim, exact decimal totals, claim currency inherited from parent, future-date rejection, approval requires sum of line items to equal claim amount if items exist. Claim amount edits cannot go below itemized sum. Existing non-itemized claims remain supported. Parent rows locked during expense changes and review. Reviewed items retained. No reimbursement is initiated.
- Benefits: HR manual eligibility criteria with effective-date range and overlapping-name interval protection; inactive-plan rules and previously structured criteria are read-only. No automatic enrollment or eligibility decisions.
- Shared FeatureRecords UI: in-flight mutation guard; refresh clears stale loaded status; buttons and form submission gated by loaded record data. Existing settings and other modules retained.
- Updated integration inventories; 380 tables, 75 representative feature API registrations, 76 registered frontend URLs, 531 API method/path registrations, 40 extension workflows, 200 tables with detected SQL references, 181 foundation tables; static references are not runtime certification.

## Verification
113/113 backend test scripts passed (one outdated record-count assertion corrected and rerun). 69/69 frontend TS/TSX syntax checks passed. All 40 previous SQL files byte-identical. Static checks and inventories refreshed. See docs/PHASE8_VERIFICATION_RESULTS.json and PHASE8_TEST_LOGS for individual results. Actual MySQL test not run (Docker unavailable); frontend dependencies cannot be restored offline; no production browser stack or test credentials. Historical schema hash mismatch inherited and not repaired. 181 foundations still require workflow review. No production database was accessed.

## Installation
Back up existing database with BACKUP_MYSQL.bat. Restore previous configuration using RESTORE_EXISTING_CONFIG.bat with the previous project directory. Run VERIFY_FULL_FEATURE_INTEGRATION.bat; TEST_PHASE8_ISOLATED_MYSQL.bat when Docker and Python requirements are installed. Install missing schema only if required, then START_DOCKER_FULL.bat, CHECK_ALL_DATABASE_CONNECTIONS.bat and VERIFY_BUILD_AND_LIVE_STACK.bat. Preserve the existing MySQL volume. Do not reset it.
