# Phase 52 — integration operations management

Continues Phase 51. The existing Database readiness page now includes HR-only manual connector health observations, synchronization batch records, and batch-specific error details. No new sidebar or section navigator is introduced. Existing schema and theme assets are preserved.

## Operations

- Health: search by connector code, add observations, select/edit/delete own open records, independent review. Reviewed observations are immutable.
- Batch: search by integration code, add/edit/delete own draft batches, select batch errors, finalize as Completed, Failed or Cancelled. A draft with error details cannot be deleted until its details are removed explicitly.
- Error details: add/select/edit/delete details within an owned draft, record category and retryable flag; require a unique opaque SHA-256 source hash per batch. Count is derived from saved error details and cannot exceed the reported processed count. Changes and count updates are transactional. Finalized batches are protected. After changes, reselect a batch to refresh its error details.
- These are manually entered external evidence records; timestamps are recorded by HRM when evidence is entered or finalized, not verified external runtime measurements. No connector configuration secrets, network requests, retries, automatic data transfer, or actual sync engine are implemented. Do not enter personal data or credentials in codes or hashes.
- Only HR administrators can use the APIs. Existing non-draft synchronization runs are read-only. Status and ownership checks and optimistic revision tokens apply to edits, reviews and deletes.

## Verification

- Isolated SQLite integration: `server/management_phase52_test.py` passed, including access, CRUD, duplicate source hashes, counter integrity, independent health review, finalization and simulated audit failure rollback.
- Five focused regressions passed: Phase 51 offer, Phase 50 workforce, Phase 49 compensation, extended feature CRUD and mocked MySQL audit. Two inventory test expectations were adjusted for the new implemented table counts.
- Static 76-route check passed. Modified TypeScript/TSX syntax transpilation passed (not full type checking). Runtime route inventory: 900 method/path registrations; the separate literal-route source scanner detects 620 unique endpoints. These count different scopes.
- `npm ci --offline` failed because Vite 5.4.21 was not cached. Production build and authenticated UI remain unverified. Docker and MySQL server binaries unavailable here; isolated MySQL launcher provided but not run.
- 307/380 tables have detected SQL references (80.79%); 73 do not. 145 extension tables are marked implemented in the inventory. This is static coverage, not end-to-end certification. Full CRUD for every module is not certified.

## Deployment

Back up existing MySQL and preserve data volumes, restore configuration into a separate extracted copy, start the stack and run `VERIFY_PHASE52.bat mysql` and `VERIFY_PHASE52.bat browser` on staging. Run `VERIFY_PHASE52.bat offline`, `VERIFY_PHASE52.bat disposable-mysql`, and `VERIFY_PHASE52.bat build` on a clean test copy with required dependencies. Do not reset or reseed production data. See `PHASE52_CRUD_GAPS.csv` for page-level outstanding acceptance criteria.
