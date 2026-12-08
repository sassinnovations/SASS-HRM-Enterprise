# SASS HRM Enterprise: modules and settings update

Open **People Management → Administration settings center → Modules & settings directory**. Search by feature, setting, or task and open the original module. For example, search for “document”, “payroll”, or “time zone”. The directory labels controls that live inside their modules, such as pipeline-stage settings and expense policy settings. Related-settings shortcuts in relevant modules show only pages the signed-in user can open. They do not add another copy of a setting.

## Settings editor fixes

The following existing administration forms now share the same load, refresh, validate, discard, and save behavior:

- **Workflow settings:** action-center notice and HR reminder windows.
- **Talent & employee services settings:** hiring, service cases, people development, learning, and other review guidance.
- **Compensation settings:** attendance, shifts, leave, timesheets, expense review, benefits, and payroll guidance.

The forms require a successful settings load before saving. An empty number isn’t converted to zero. Refresh keeps your unsaved edits. Before saving, the form reads the current stored settings, merges edits to different fields, and blocks changes that conflict on the same field. Discard loads the latest known values. This pre-save check does not add a server-side lock across different administrators. The backend still checks permissions, validates inputs, and retains its audit behavior.

These changes do not alter payroll calculations or permissions, and they do not add blanket edit or delete actions to unrelated modules. The earlier Employee Documents edit/delete, employee code ordering, inbox consolidation, upload and leave changes are included. The module settings update itself adds no API route or database migration.

## Verification

Run the source and isolated backend tests with `CHECK_FULL_SYSTEM_AUDIT.bat`. In `web`, install locked dependencies with `npm ci` and build with `npm run build`. With web dependencies installed, run `node tests/module_settings_review.mjs` from the project root. It checks directory search results, permission-gated links, draft merge and conflict logic, blank number handling, and initial save guards.

Nothing was deployed to the live system. Before replacing an existing instance, back up MySQL, stage the new build against a separate database, and keep the existing volume. Do not point an older build at a database where you have used Employee Documents Delete, as older builds may show those removed register entries.
