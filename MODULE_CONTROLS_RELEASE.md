# SASS HRM Enterprise: module controls update

This full source ZIP continues from the Modules & Settings release. It keeps existing modules, role restrictions, database tables and audited API endpoints.

- **Employee Services → Employee documents → Document register:** Search by title or employee, and combine search with document type and review status. Reset the filters without leaving the register. Controls only filter rows already returned for that account. HR edit/delete actions and review history are unchanged; the Secure Document Vault is separate.
- **People Management → Organization settings → Workspace preferences:** Unsaved preferences survive the page's Refresh data action. Save is unavailable until the current settings load; invalid numeric values are blocked. Discard returns to the latest loaded values.
- **Expenses & claims → Expense policy settings:** The policy form also preserves unsaved changes on refresh. Claim forms still use the last saved policy, not the administrator's draft. Save validates amounts, the submission window and allowed categories. If the active policy could not load, refresh before submitting or editing a claim.
- **Saving:** Organization preferences and Expense policy recheck current settings before writing. They merge edits to different fields and warn when the same field changed elsewhere. This check is not a server lock; role checks and audits remain on the original endpoints.

## Verify before installing

Run `CHECK_FULL_SYSTEM_AUDIT.bat` from the extracted full bundle. In `web`, run `npm ci` then `npm run build`. With web dependencies available, run `node tests/module_settings_review.mjs` from the project directory for frontend coverage of filtering, permission-aware links, and draft/merge behavior.

This update adds no new migration. Back up your current MySQL database and verify the new build on a separate staging database. Keep your existing volumes. As documented in the previous releases, older backends may show entries you removed with Employee Documents Delete. Do not point those builds at live data after using that feature.
