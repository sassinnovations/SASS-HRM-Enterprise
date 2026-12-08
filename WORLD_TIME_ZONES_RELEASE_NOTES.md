# Worldwide time zones in SASS HRM

The searchable picker includes all 598 identifiers in the bundled [IANA 2026f catalog](https://www.iana.org/time-zones/releases), including UTC, regional identifiers and compatibility aliases. Type a region or city to narrow the dropdown, then select the zone. The list does not require an external service or a modern browser time-zone registry.

Updated screens:
- Organization Settings: company identity and office add/edit.
- Company Setup: organization profile.
- My Profile & Settings: personal profile time zone.
- Excel Data Center: manual office add/edit.
- Floating SASS AI Assistant: office actions.
- My Account Security: sign-in display settings. Browser time zone and UTC are still available. Older browsers that cannot format a selected identifier show explicitly labeled UTC for affected timestamps.

Existing selections stay as saved. Security history export remains in UTC. This update does not change attendance's deployment-level `ATTENDANCE_TIMEZONE`, payroll, calendar event timing, or stored sign-in timestamps.

## Update an existing Docker installation

Back up the project and database. Extract this ZIP separately and merge its files into the existing project, keeping the original `.env` files and MySQL volume. Rebuild the backend and web app with the usual launcher; do **not** rerun setup or reset MySQL. The API's existing schema installer widens the personal display timezone column in place once, without changing saved values. The same database account needs its usual schema-migration permissions. Check `/api/ready` after startup.

## Validation and catalog refresh

Run `python server/world_timezone_catalog_test.py`, `python server/security_center_v45_test.py`, and `npm run build` in `web`. The catalog test checks the MySQL migration guard with a mock connection; it does not run the schema upgrade on a live installation. To refresh the bundled identifiers after upgrading the Python `tzdata` package, run `python scripts/generate-iana-timezones.py` from the project.
The frontend build, rendered selector, and isolated organization, profile and security API tests passed. Full browser click-through and a live MySQL upgrade were not verified for this update.
