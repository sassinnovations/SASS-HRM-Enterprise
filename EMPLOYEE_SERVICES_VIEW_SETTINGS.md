# Employee Services settings

Open a module and expand its **view settings** panel. Save your defaults, discard unsaved changes, or restore the original behavior. Regular list filters are temporary and do not overwrite your saved defaults. Settings belong to the signed-in account; they do not change anyone's permissions, HR records, review decisions, or company policy.

| Module | What you can save |
| --- | --- |
| Asset management | Starting custody status filter and list order (original, asset name, or warranty ending first). The existing 30-day warranty count uses the organization's configured calendar day. |
| Products | Starting status filter and list order by recency, name, or product code. **Product settings** remains the HR-only place to manage organization-wide categories and initial status for new products. |
| Projects | Starting status filter and list order by recency, name, or project code. **Project settings** remains the HR-only place to manage organization-wide categories and initial status for new projects. |
| Employee documents | Starting review status, document type, and list order. These settings are for the metadata register; they do not affect vault files. |
| Secure document vault | Starting stored-file category, file list order, and category for new uploads. **Recheck vault security** verifies the existing encryption and scanner configuration. Display settings cannot turn off either safeguard. |
| Approval inbox | Starting request type and date order for the existing pending queue (up to 40 records per request type). Available types follow your approval role. |

**Database:** This release adds one private settings table, `employee_service_view_settings`, to the existing MySQL database. The full schema now declares 289 tables and 2,327 columns. Existing organization-wide Product and Project settings remain where they were. Updating them through the new frontend checks for changes made after you opened the editor; it does not rewrite existing catalog entries.

**Existing installation:** Verify a backup and test the upgrade on a separate copy first. The add-only migration is `database/30_SERVICE_VIEW_SETTINGS_ADD_ONLY.sql`; see [Database provisioning controls](DATABASE_PROVISIONING_CONTROLS.md) for the guarded installer and readiness checks. Do not apply fresh-install SQL to the current database or reset a Docker volume. Deploy the updated frontend and backend together.

**Verification scope:** The TypeScript/Vite build, frontend source/render checks, isolated API tests, and offline MySQL schema checks are included. They do not verify the public site, a running MySQL deployment, scanner availability, or actual employee records.
