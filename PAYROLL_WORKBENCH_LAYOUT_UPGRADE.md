# Payroll Processing Workbench — layout and usability upgrade

Baseline: SASS_HRM_ENTERPRISE_PAYROLL_WORKBENCH_ROSTER_ROUNDING_FIX.zip.

## Changes
- Scoped white/blue payroll styling; responsive cards, metrics, form controls, wrapping action rows, checkbox alignment, logo preview and file-picker containment.
- Quick links to all eight sections: preparation, salary structures, configured packages, monthly adjustments, monthly snapshots, review/publish, archive and logo settings. Payroll processing precedes archive/branding. Clicking a salary or adjustment edit scrolls to its form. Opening a run (including archive links) scrolls to a dedicated review area with a loading/empty state.
- Preserve exactly seven archive columns. Right-align financial amounts; compact status and download controls; contain horizontal scrolling inside tables, with keyboard-accessible scroll areas. Retain existing draft/reviewed HR preview downloads, published employee downloads and annual/bulk published exports.
- Independent payroll list requests: a failed salary package, employee, run or adjustment read no longer discards successful responses from other endpoints; error reports name failed reads. Previous data is retained if its refresh fails. Server authorization, existing snapshot version guards and payroll policies are unchanged.
- No restore-original-logo button added. No changes to document generators or salary amounts. No schema changes. No production database access.

## Verification on this release
- Eight targeted backend scripts (SQLite synthetic fixtures): all passed; logs in verification_payroll_layout/. Backend code unchanged from baseline. No full repository suite run.
- Two frontend logic scripts: passed. 76 TS/TSX source files transpiled with no syntax diagnostics (not full typecheck).
- Chromium CSS regression at 360, 768, 1024 and 1440 px: passed using a synthetic structural HTML fixture and project CSS, not the live React application. Checks cover exact headers, no outer horizontal overflow, table scrolling and section anchors. See scripts/check-payroll-layout.py. Requires Python Playwright and Chromium.
- Full frontend build blocked: npm ci --offline failed ENOTCACHED for Vite 5.4.21. Live React/browser interactions and actual MySQL transactions not verified. All 40 SQL files byte-identical to baseline.

## Deployment
Back up the existing MySQL database first. Extract separately; preserve deployment configuration and MySQL volume. Install dependencies/build using the normal deployment workflow, restart backend/frontend, then hard-refresh. Check salary edits, draft generation, review, official PDF/DOCX and HR previews in staging. Use the quick links or table actions to navigate. No migration needed.
