# Phase 64 — Borderless personal calendar

The calendar styling has been updated in response to the reported screen, starting from Phase 63.

- The month calendar and selected-date details are now open, borderless sections. Their wrapping card borders, backgrounds, corner outlines and shadows are removed. The existing page background remains visible.
- The month grid still has seven equal weekday columns. Ordinary dates have transparent backgrounds, while the active date, today, hover/focus and HR/personal event markers remain visible.
- The views sit side by side on wide screens and stack on compact screens. The Agenda view also uses an open outer section.
- Individual event records and interactive controls retain their styling and functionality. Editing dialogs remain accessible and functional.

There are no backend, schema, connection, authorization or stored-data changes. Keep the existing MySQL configuration and volume. No Phase 64 migration is necessary when upgrading from Phase 63.

## Verification

The frontend can be built with `npm ci` and `npm run build` inside `web`. With the backend dependencies and Playwright Chromium installed, run `python scripts/check-phase64-calendar.py` after building. It uses a separate synthetic SQLite database and checks responsive layout and personal-event operations. The existing calendar API regressions are `python server/calendar_v27_test.py` and `python server/calendar_official_range_test.py`.

### Completed checks

- TypeScript and Vite production build: passed (existing bundle-size warning remains).
- Authenticated browser: passed at 1920, 1440, 1100, 1024, 768, 390 and 320 px. Both sections are transparent with zero border, corner outline and shadow. Calendar columns are aligned and the layout has no horizontal overflow.
- Browser functions: passed previous/next month, date selection, creation, editing, agenda display, duplication and deletion of personal events.
- Personal calendar API tests: passed CRUD, settings, categories, owner isolation and audit checks.
- Official calendar API tests: passed date ranges, HR event access and office scoping.
- Package comparison: only calendar component/styles and release documentation/verification script changed. The Phase 63 profile changes and all database files and background assets are preserved.

All tests were run with synthetic records. No live database was modified.
