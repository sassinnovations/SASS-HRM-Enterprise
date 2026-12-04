# SASS HRM Enterprise: company identity and office settings

Open **People Management → Organization settings**.

- **Company identity:** Refresh data keeps unsaved company details and time-zone edits. Discard restores the latest loaded values. Save validates the fields, checks whether another administrator edited the same field, and rechecks that the matching MySQL backend is active before writing. The overview shows the saved display name, not the draft. The existing HR administrator access and audit trail are unchanged.
- **Office locations:** Search by code, name, city, country, address or time zone. Filter active and inactive offices without changing records. A new office starts with the saved company country and time zone. On an existing office, **Use company time zone** copies the saved company time zone into that office's draft, without affecting any other location. The time-zone picker still supports the full bundled IANA list.
- **Loading and updates:** Company identity, office list, readiness, and preferences load separately. A failed office load disables office actions until a refresh succeeds. Existing linked-record checks still protect office renames, deactivation and deletion.

This source release continues from the Module Controls ZIP; no new database migration or API route is required. Nothing was installed on the running HRM instance. Back up MySQL and test against a separate staging database before installing. Do not delete existing volumes, and do not downgrade a database where Employee Documents Delete was used against that same data.

For source and isolated tests run `CHECK_FULL_SYSTEM_AUDIT.bat`. For frontend checks run `npm run build` from `web` after installing the locked dependencies, and `node tests/module_settings_review.mjs` from the project root.
