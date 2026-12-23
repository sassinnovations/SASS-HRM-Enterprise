# Phase 69 — Calendar reference layout

23 December 2026. Based on the Phase 68 module-audited archive. The month/selected-day view now follows the provided SASS HRM reference: a white rounded month panel, a narrower white selected-day panel, matching fine borders, generous spacing, larger date cells, a highlighted selected date, a readable legend, and a centered empty-state with its existing Add personal event button. The panels stack responsively. Month height follows the number of weeks, and date cells are compact on small screens. The botanical page background, calendar toolbar, category filters, Month/Agenda toggle, navigation, export, existing calendar APIs, permissions, stored data and all other features are unchanged. The separate multi-day Agenda view retains its previous open design.

## Verification
- Existing 13 frontend tests: passed.
- Fresh TypeScript/Vite production build: passed; 1,729 modules transformed. Existing non-blocking JavaScript bundle size warning remains.
- Personal calendar API regression: passed CRUD, date ranges, settings and category CRUD, ownership, persistence, isolation and audit.
- Official calendar API regression: passed date bounds, spanning leave, holidays, owner and office scoping, legacy response.
- CSS syntax parsed with PostCSS and static panel, desktop grid, mobile stacking/density and separate agenda-range rules checked.
- The existing `scripts/check-phase64-calendar.py` browser fixture was updated for the new reference panels (old open-panel assertions replaced only for the month view); its event-operation coverage remains unchanged.
- Live Chromium could not be launched in this environment because `/usr/lib/chromium/chromium` is missing. Exact pixel-level appearance and browser breakpoint behavior still need visual confirmation on the user's installation. After building, run `python scripts/check-phase64-calendar.py` with Chromium available to exercise the responsive layout and calendar operations in an isolated synthetic database.

No production database was contacted or changed. Install by replacing the application source with this updated archive while retaining the existing secure configuration and MySQL volume. No database migration or reset is needed for this visual-only change.
