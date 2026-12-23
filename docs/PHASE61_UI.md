# SASS HRM Main · Consistent text and controls

This source release updates the Phase 60 Main application. Rebuild and serve the frontend using your existing setup. The server, MySQL schema, credentials, background art, themes, navigation structure and print styles are unchanged. No database migration or volume reset is needed.

## Display rules

The final screen stylesheet, `web/src/interface-scale.css`, defines the shared sizes. Change its variables first when adjusting the design. The sizes below assume the default 16 px browser setting. Text scales with browser preferences.

| Element | Above 820 px | At or below 820 px |
| --- | --- | --- |
| Page title | 28 px | 24 px |
| Section heading | 18 px | 18 px |
| Subheading | 16 px | 16 px |
| Body, field label and button text | 14 px | 14 px |
| Table header and supporting text | 12 px | 12 px |
| Text field and select text | 14 px | 14 px, increasing to 16 px at 560 px and below |
| Standard button and single-line field height | 40 px | 44 px |
| Button corner radius and space between actions | 8 px | 8 px |

Standard actions use a 600 font weight. A long action can wrap and gain height to keep its full label visible. Icon buttons use square hit areas. Calendar days, cards, links, color choices and table sort controls retain layouts suited to their purpose. Wide tables can scroll within their own container.

The changes include search and filter wrapping in recruitment, the notification inbox, security, expenses and assets. Calendar tools, table actions, settings fields and mobile header controls also adjust to the available width. The existing grouped sidebar remains in place without an additional module navigator.

## Verification

The [layout measurements](PHASE61_LAYOUT_RESULTS.json) record four viewport widths for each of 76 routes, two sign-in states and two dialogs. The route registry includes the help desk alias and the assistant shortcut. The tests sign in through the real form with a synthetic administrator, exercise the production React bundle and route API requests to FastAPI using a temporary SQLite database. They check visible headings, labels, standard actions, fields, overflow and the header. Button and field totals count observations across widths. The actions column counts buttons using the standard action style.

A separate set of 115 layout cases checks 23 component groups at 360, 768, 1024, 1440 and 1920 px, including background comparisons. Ten further cases cover sign-in and dialog layouts. Compact and comfortable row spacing remain distinct.

The frontend build and all 13 Node tests passed. A separate authenticated check passed 21 page visits across employee, manager and administrator roles. It covered personal display setting creation, editing and deletion, reconnecting after a simulated outage, a restricted page and sign-out after session expiry.

These tests cover the initial state of each route and selected dialogs in Chromium. They do not exercise every workflow, role, record state, external service or production MySQL server. The production build emits a size advisory for the main JavaScript bundle.

## Repeat the checks

Use a fresh test extraction without a root or server `.env`. Use a Python virtual environment and the project's Node.js environment. Run the following from the project root.

```sh
python -m pip install -r server/requirements.txt playwright
python -m playwright install chromium
cd web
npm ci
npm run build
node --test tests/*.cjs
cd ..
python scripts/check-feature-pages.py
python scripts/check-clean-workspace-v43.py
python scripts/check-unified-display-v53.py
python scripts/check-interface-scale.py
python scripts/check-phase54-browser.py
```

On Windows, run `VERIFY_UI_PHASE61.bat` after installing the dependencies. Set `CHROMIUM_PATH` to use an existing Chromium executable. To save your own per-screen results, set `HRM_UI_REPORT` to a writable JSON path before running `scripts/check-interface-scale.py`.
