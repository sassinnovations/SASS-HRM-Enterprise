# Phase 63 — Professional profile arrangement

This update is based on SASS HRM Main Phase 62 and addresses the professional profile form shown in the reported screenshot.

- Preferred display name and professional headline occupy the first row.
- Work contact number and preferred language occupy the second row.
- The searchable timezone picker occupies a complete row: the search and selected timezone have equal widths on larger cards. Its results count sits in the same heading row. When the card is narrow, the fields and picker controls stack in reading order.
- The complete About me editor follows the main fields. Action buttons and photo actions wrap cleanly; the profile card uses its own available width.
- The office-details card no longer stretches to the height of the adjacent profile form.

The existing edit, save, discard, photo upload/removal, timezone catalog, validation, directory visibility and official HR record mechanisms remain. The original colours, backgrounds, API and schema are unchanged. No records are reset or migrated by this change.

Build the frontend normally with `npm ci` and `npm run build` inside `web`. Run `python scripts/check-phase63-profile.py` after the build with Playwright Chromium and the project's backend dependencies installed. The test only uses a synthetic local SQLite database.

When upgrading from Phase 62, use the existing database and configuration. If upgrading directly from a release before Phase 62, review the [Phase 62 cleanup guide](PHASE62_CLEANUP.md) for the earlier, separately authorized migration.

## Verification completed

- TypeScript and Vite production build: passed (existing bundle-size warning).
- Authenticated browser layout: passed at 1920, 1440, 1100, 1024, 768, 390 and 320 px. All form controls have the same height at each tested screen size (40 px desktop, 44 px compact/mobile). The two-column rows and timezone controls align when space permits, and the form stacks without horizontal overflow on narrow cards.
- Browser functional check: passed timezone search and selection, edits, saving, reloading, discarding unsaved edits, photo upload and removal.
- Existing professional profile API and photo-management regression tests: passed (synthetic isolated data).
- Source comparison: only profile UI component and scoped stylesheet changed, plus this release guide, README and new verification script. Every other Phase 62 file, including database files and backgrounds, is byte-for-byte unchanged.

No production database was connected or modified.
