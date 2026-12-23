# SASS HRM Enterprise – Phase 41 UI structure redesign

Base: SASS_HRM_ENTERPRISE_MYSQL_CONNECTIVITY_PHASE_40.zip. This is a frontend layout upgrade, not a database migration or a new feature-connectivity phase.

## Design requirements
- Preserve every original CSS file, theme colour, semantic status colour, white/blue sign-in presentation and porcelain botanical art asset.
- Preserve existing endpoints, role rules, workflow components, business logic, database adapter, migrations and SQL definitions.
- Use a shared responsive layout layer for all existing signed-in routes, and a separate sign-in layout layer. Do not replace module-specific controls or introduce simulated records.

## Implemented changes
- Redesigned shell, sidebar spacing, toolbar, module groups, breadcrumbs, footer, responsive page canvas, cards and headings.
- Quick module navigator: area and page dropdowns derived from the existing role-filtered registry; original sidebar and URL navigation remain.
- Section navigator: discovers up to 100 rendered, visible H2/H3 headings in the current module, skips dialogs and hidden sections, updates on content changes and jumps to the selected heading. Only appears when at least two sections are available.
- Shared record tables: horizontal keyboard-scroll region, aligned cells, consistent controls and pagination even for a single page of records. Existing sorting, filtering, actions and API calls remain.
- Shared workflow dialogs: larger responsive two-column forms, independent scrolling, visible action footer, single column on small screens and existing validation/submission callbacks.
- Page-family layout refinements for overview, HRIS, recruitment/candidates, payroll and tax, attendance, leave, assets, organization settings, document register, report/data quality, employee services, calendar and settings directories.
- Existing floating AI window receives structural spacing improvements only. Existing AI functionality remains intact.
- Sign-in and signup layout: refined form width, spacing, secondary actions and account selector. Background and brand art are unchanged.

## Verification performed
- TypeScript syntax transpilation: 88 source files, zero syntax diagnostics (not full type checking).
- Chromium synthetic fixture: 360/768/1024/1440/1920 px; no page-level horizontal overflow, horizontal table scrolling and visible dialog actions.
- Payroll synthetic fixture: 360/768/1024/1440 px; seven archive columns and contained scrolling.
- Role-filtered module grouping unit smoke test; 76 URL registry checks; single Refresh data check; branding check; floating AI source check (adjusted the source assertion for the new constant shell class and existing dashboard shortcut location).
- CSS parser inspection found no new explicit colour or background declarations; existing CSS and artwork remain byte-identical.
- Full npm build and authenticated browser integration not run: npm dependencies were not cached in this environment. Live MySQL was not available. No claim of all-module runtime verification.

## Deployment
1. Back up the existing database and configuration. Extract into a separate directory and preserve existing MySQL volumes.
2. Restore existing configuration with RESTORE_EXISTING_CONFIG.bat. Reuse your normal Docker build/start workflow (START_DOCKER_FULL.bat).
3. Alternatively, build frontend locally: `cd web`, `npm ci`, `npm run build`. Deploy using your existing frontend workflow. Keep frontend/backend version 4.8.0 in sync.
4. Sign in to staging using actual employee and administrator accounts. Verify navigation, permissions, dialogs, saves, exports and all module-specific workflows before production rollout. Test on desktop/mobile and check network/API errors.
5. Run `python scripts/check-enterprise-layout-v41.py` and `python scripts/check-payroll-layout.py` with Playwright and Chromium installed for synthetic responsive regression tests.

Database baseline remains Phase 40 (380 table definitions, 290 static references, 829 API registrations; not proof of live connectivity). No SQL files or server code were changed in this upgrade.
