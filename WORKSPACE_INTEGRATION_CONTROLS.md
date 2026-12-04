# SASS HRM Enterprise: Workspace Integration Controls

This full package includes the latest Team Leave & Coverage, My Requests & Shortcuts, Notification Inbox, My Calendar and My Account Security updates. There is no new database migration.

## What's new

- **My Requests & Shortcuts → Module to pin** now includes **Team leave & coverage** and **My Account Security**. Both open the existing pages. Shortcut ownership, the eight-slot limit, and protection from a stale save are unchanged.
- A new automated employee journey checks these pages together. It simulates the organization crossing into a new year, then submits and approves leave. It checks that the pending request does not count toward coverage, approval appears in Calendar, Coverage and filtered history, and the employee receives an inbox notification. Archiving that notification does not change the approved request. It also checks account isolation and revocation across the affected endpoints.

## Verify before deploying

1. Run `python scripts/test-consolidation.py --jobs 8` to run the new journey and existing API checks with isolated SQLite. Use `npm run build` in `web` for the frontend production build.
2. For browser verification, use a separately seeded staging copy. The individual smoke scripts are under `tests/`. Check the two new shortcuts, the leave approval journey across the five pages, and session revocation from two separate browser contexts. Do not point the browser tests at a live database.
3. For the existing disposable MySQL 8.4 schema test, set `MYSQLD` to that executable and run `python tests/workspace_mysql_schema_smoke.py`. This checks schema installation and preservation, not application API behavior. Validate the application workflows separately on a disposable MySQL-backed instance.
4. Keep existing volumes and back up before deployment. Deploy frontend and backend together.

The release's automated journey uses FastAPI and disposable SQLite fixtures. The browser and MySQL executables were not available for a live staging run. No production environment was changed.
