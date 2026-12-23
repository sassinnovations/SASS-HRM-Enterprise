# Phase 59: data quality, consent evidence and correction reviews

Open **People Management → HR data quality center** as an HR administrator.

- **Run database data-quality checks.** Run an individual check or run all checks together. The fixed rule catalog checks work details, work email and joining date. It counts active, non-deleted accounts only. The batch uses one read snapshot so each rule uses the same denominator. No profile is updated, and no employee-level results or file downloads are produced. Filter check history and save the default check and display settings for your own account.
- **HR case consent evidence register.** Select the employee, confirm you are recording an actual decision supported by separately held evidence, and append the event. Filter the history by case category, recorded decision or exact policy version. Save display preferences for your own account. Use a short, opaque evidence code such as HR-EVID-123, not a link, credential, document content or personal identifier. Existing entries remain unchanged and cannot be edited or deleted. This register does not obtain consent, grant access, determine legal basis, or authorize processing.
- **Employee data correction requests.** Select an employee and record a non-sensitive summary. The recording administrator can edit a submitted summary or cancel their request. An independent HR reviewer, who is neither the subject nor the recorder, can resolve or reject it. Resolution requires confirming that the source was corrected separately and providing an opaque evidence reference. If the request changed during review, the reviewer must reload before deciding. Use the personal filters and review queue to find cases; history keeps the decisions. This register does not edit profiles or source records.

## Upgrade and staging

Phase 59 reuses the Phase 58 execution, evidence, review, settings and audit tables. No migration is required when upgrading from Phase 58. Upgrade frontend and backend together because correction decisions now require a current snapshot and explicit attestation to record resolution. For existing consent events, stricter opaque-reference rules apply only to new records.

Build in a separate staging folder. Preserve the existing configuration, backups and data volumes. Do not run fresh-install/reset commands against populated data. Nothing was deployed. Use two HR test accounts, a non-HR account and synthetic employee records to verify counts, append-only evidence, independent corrections and saved-view isolation. Live MySQL and signed-in browser workflows still need staging verification.

## Verification

The production frontend build, 11 frontend checks, the isolated Phase 59 workflows and three prior backend regressions passed. The role smoke test exercised 225 representative requests across 75 features. Synthetic tests confirmed that the employee rows stayed unchanged, consent evidence could not be updated or deleted, and approvals could not bypass source correction confirmation. Live MySQL and authenticated browser workflows were not verified.

## Reproduce isolated checks

In a clean project copy without server/.env: run python server/data_quality_consent_corrections_phase59_test.py, node --test web/tests/*.test.cjs (after installing web dependencies) and npm run build from web. The existing report, personnel and consent workflow tests remain part of the regression suite.
