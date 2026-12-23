# Phase 51 — Offer management and settings

Base: Phase 50. New controls inside the existing Recruitment Workspace. No new navigation bars, changes to theme or background, SQL migrations, or changes to live employee data.

- Search and select a candidate and matching vacancy; create, select, edit or delete owned offer approval drafts. Approval level (HR, Finance or Management) and justification are configurable. Candidate and job links on saved drafts are immutable; create another draft if necessary.
- Another authorized HR administrator can approve or reject a draft; the owner can cancel it. Finalized records and pre-existing non-draft records cannot be edited/deleted in these controls. Approval levels are record categories, not a multi-step authorization engine; all decisions require HR permission.
- HR can record an externally reported Accepted or Declined response with an opaque evidence reference after an approved HR review. One response per candidate/vacancy; append-only. No offer generation, delivery, document verification, automatic hiring stage changes, or employee provisioning. References are metadata, not access links. No secrets or sensitive offer contents should be entered.
- Candidate single, bulk and imported-record deletion controls now protect linked offer approval and response history.

## Verification

Focused isolated SQLite test passed (draft CRUD, selection, validation, duplicate prevention, independent approval, stale-edit protection, protected candidate deletion, response history, role authorization, audit rollback and unchanged candidate stages and vacancy openings). Five earlier suites passed: Phase 50 workforce, Phase 49 payroll planning, candidate library, extended feature CRUD, mocked MySQL structural audit. Updated two previous inventory assertions for new extension/foundation counts. Source route check (76 URLs) and TypeScript transpile syntax checks of two modified TSX files passed. Full type check and production build not run; dependencies are not installed. No Docker/MySQL executable available, no live MySQL or authenticated browser verification performed. Full business CRUD across every module remains incomplete.

Static inventory: 380 declared tables, 304 with detected references, 76 without detected references, 142 implemented extension tables, 79 foundation-only tables, 886 API method/path registrations, 75 feature contracts and 76 registered URLs. Static references are not live integration certification.

## Deployment

Back up the existing database, extract to a separate folder, restore the existing config and rebuild. Never reset populated volumes. Run `VERIFY_PHASE51.bat offline` in a clean test copy without production server/.env; run `VERIFY_PHASE51.bat disposable-mysql` with Docker to test writes on an isolated MySQL 8.4 container. On staging run `VERIFY_PHASE51.bat build`, `VERIFY_PHASE51.bat mysql`, and `VERIFY_PHASE51.bat browser` using an authorized account. See `PHASE51_CRUD_GAPS.csv` for the route-prefix review register, which is not a full runtime acceptance matrix.
