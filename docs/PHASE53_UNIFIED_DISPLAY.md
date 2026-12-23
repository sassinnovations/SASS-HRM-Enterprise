# Phase 53 — unified UI geometry

Based on Phase 52, this release loads one final geometry-only stylesheet in `web/src/main.tsx`. It uses shared spacing, radii, typography, control heights and table-cell padding across the existing module families. It keeps existing module-specific layouts where needed, including payroll and calendar structures. Settings density remains supported. The original CSS files and botanical artwork are unchanged, and the overlay sets no background, color, border-color or box-shadow properties. No API, schema, or data migration changes. Both removed navigators remain unmounted.

## Verification

- `python scripts/check-feature-pages.py`: 76 registered URLs and mounted screens, static only.
- `python scripts/check-branding.py`: 9 core files.
- `python scripts/check-unified-display-v53.py`: 23 representative component-family fixtures × 5 widths (360, 768, 1024, 1440, 1920), 10 additional login/dialog fixtures, plus density checks. Computed backgrounds and sampled colors compared before and after overlay; wide tables stay locally scrollable. Synthetic DOM fixtures do not mount React or query the backend. The first login fixture incorrectly used text instead of the real icon-only password toggle; the fixture was corrected to match the icon control and passed.
- `npm ci --offline --no-audit --no-fund`: blocked by uncached Vite 5.4.21. No production build or authenticated page-by-page validation performed. Live MySQL not verified in this UI release.

## Run locally

For the synthetic UI check, install Python Playwright and Chromium (`python -m pip install playwright`, then `python -m playwright install chromium`), then run `VERIFY_UI_PHASE53.bat`. For full deployment verification use the retained Phase 52 launcher with `build`, `mysql`, and `browser` separately. Use a staging instance and authorized account. Back up existing MySQL data before any deployment; never reset populated volumes. Restore existing configuration before building the replacement source.
