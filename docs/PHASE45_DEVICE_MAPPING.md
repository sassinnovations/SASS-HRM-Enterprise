# Phase 45 — attendance device mapping and external batch evidence

Base: Phase 44. No colour/background or SQL schema changes. Both global navigators stay absent.

## Operation
Open Time & attendance as HR. In Device employee links & external batch evidence, select Employee links, External batch history or Latest reported checkpoints. Use the device ID from administrative device inventory and the internal active employee ID from HRIS. Only external pseudonymous UUIDs are accepted; never enter biometric templates, credentials or identifiers such as passport numbers. A link is administrative, and revocation preserves the original reservation (no reassignment/reactivation through this form). Use actual externally reported counts and times; the app does not ingest punches. Reports are immutable, and the latest reported checkpoint updates only when a later external report is recorded. One report per device at the current checkpoint timestamp is enforced. Checkpoints are evidence rather than actual device health. Existing attendance, payroll and shifts are not modified.

## Tables and APIs
- `attendance_device_employee_links`: list, create, revoke.
- `attendance_device_ingestion_batches`: list, record external evidence.
- `attendance_device_sync_checkpoints`: read latest external report, updated transactionally when a batch is saved.
- All six routes are under `/api/device-mapping-evidence` and require HR authorization. SQL is parameterized; MySQL writes use existing adapter and row locks. Audit writes and changes commit or roll back together.

## Verification performed
- Isolated SQLite device mapping/batch tests: passed.
- Existing device operations, shift operations, extended CRUD tests: passed.
- Mocked MySQL read-only schema audit: passed (inventory assertions adjusted to 88 foundations / 133 active extensions).
- Source navigation regression updated for Phase 44: passed; 76 route checks and branding passed.
- TypeScript syntax transpile of App and new component: passed. Not a complete production build.
- 380 schema definitions, 293 detected SQL references, 87 without references, 835 registered API methods/paths, 133 implemented extensions.
- Live MySQL, real hardware, frontend production build and authenticated browser flows are not verified here.

## Test in disposable environment
`python server/device_mapping_evidence_test.py` in a clean test source copy (no production config). Windows: `scripts/windows/VERIFY_DEVICE_MAPPING_EVIDENCE.bat`. For a disposable MySQL container use `scripts/windows/TEST_DEVICE_MAPPING_EVIDENCE_ISOLATED_MYSQL.bat` (requires Docker). Run read-only live schema probes against a backed-up staging deployment using existing root launchers. Do not reset production MySQL volumes.
