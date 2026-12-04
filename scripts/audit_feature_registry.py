"""Offline feature and API registry audit; no DB reads and no writes to HR data.

Run: python scripts/audit_feature_registry.py
Refreshes the feature pages, API routes and related source contract CSVs.
"""
from __future__ import annotations

import csv
import re
from collections import Counter
from audit_feature_links import api_routes
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs'
OUT.mkdir(parents=True, exist_ok=True)


def page_inventory():
    routes = re.findall(r"^\s*(\w+):\s*['\"](/[^'\"]+)",
                        (ROOT / 'web/src/pageRoutes.ts').read_text(encoding='utf-8'), re.M)
    app = (ROOT / 'web/src/App.tsx').read_text(encoding='utf-8')
    menu_data = {key: {'label': label, 'permission': role or 'authenticated'}
                 for key, label, role in re.findall(
                     r"\{key:'(\w+)',label:'([^']+)',icon:[^},]+(?:,only:'([^']+)')?\}", app)}
    # Covers single-line key/label/icon entries in the existing menu registry.
    module = (ROOT / 'web/src/featureCatalog.ts').read_text(encoding='utf-8')
    sections = re.findall(r"\{title:'([^']+)',description:'[^']+'(?:,settingsKey:'([^']+)',settingsLabel:'[^']+')?,pages:\[(.*?)\]\}",
                          module, re.S)
    groups = {}
    for title, settings, entries in sections:
        for key in re.findall(r"\{key:'(\w+)',label:", entries):
            if key in groups:
                raise RuntimeError(f'Duplicate page in group: {key}')
            groups[key] = (title, settings)
    if set(groups) != {x[0] for x in routes}:
        raise RuntimeError('Catalog and page routes differ: ' + str(set(groups) ^ {x[0] for x in routes}))
    return [dict(feature_key=key, url=url, title=menu_data.get(key, {}).get('label', key),
                 domain=groups[key][0], settings_page=groups[key][1],
                 menu_permission=menu_data.get(key, {}).get('permission', 'review'))
            for key, url in routes]


def write_csv(dest, rows):
    if not rows:
        return
    with dest.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    apis, pages = api_routes(), page_inventory()
    duplicates = [key for key, count in Counter((a['method'], a['route']) for a in apis).items() if count > 1]
    if duplicates:
        raise SystemExit('Duplicate method/path definitions: ' + repr(duplicates))
    write_csv(OUT / 'FEATURE_PAGES_INVENTORY.csv', pages)
    from audit_feature_links import main as write_route_contracts
    write_route_contracts()
    print(f'PASS: {len(pages)} known URLs, {len(apis)} API entries, no duplicate method/path definitions')


if __name__ == '__main__':
    main()
