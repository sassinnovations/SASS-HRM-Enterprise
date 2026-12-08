#!/usr/bin/env python3
"""Run source and isolated Python checks without connecting to a deployment."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE_CHECKS = [
    ('server/schema_audit.py', '--file-only'),
    ('scripts/prepare-mysql-install.py',),
    ('scripts/check-page-routing.py',),
    ('scripts/check-feature-pages.py',),
    ('scripts/check-single-refresh.py',),
    ('scripts/check-cross-module-reliability.py',),
    ('scripts/audit_feature_links.py', '--check'),
    ('scripts/verify-login-design.py',),
    ('scripts/verify-design-parity.py',),
    ('scripts/verify-v24-package.py', '--workspace'),
    ('scripts/check-empty-candidate-bundle.py',),
    ('scripts/test-docker-stability.py',),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=4)
    args = parser.parse_args()
    if not 1 <= args.jobs <= 8:
        parser.error('--jobs must be between 1 and 8')
    env = dict(os.environ, DB_ENGINE='sqlite', SASS_HRM_TESTING='1',
               JWT_SECRET='test-only-consolidation-audit-secret-never-use-in-production',
               PYTHONWARNINGS='ignore', SMTP_HOST='', SMTP_PORT='', SMTP_USER='',
               SMTP_PASSWORD='', SMTP_FROM='', PUBLIC_APP_URL='')
    for command in SOURCE_CHECKS:
        print('Check:', *command, flush=True)
        subprocess.run([sys.executable, *command], cwd=ROOT, env=env, check=True)
    with tempfile.TemporaryDirectory(prefix='sass-hrm-audit-') as tmp:
        def run(path):
            case_env = dict(env, DATABASE_PATH=str(Path(tmp) / (path.stem + '.sqlite3')))
            try:
                p = subprocess.run([sys.executable, str(path)], cwd=ROOT, env=case_env, capture_output=True,
                                   encoding='utf-8', errors='replace', timeout=240)
                return path.name, p.returncode, p.stdout + p.stderr
            except subprocess.TimeoutExpired:
                return path.name, 1, 'Exceeded the isolated test timeout.'
        tests = sorted((ROOT / 'server').glob('*test.py'))
        with ThreadPoolExecutor(max_workers=args.jobs) as executor:
            results = list(executor.map(run, tests))
    failures = [(name, log) for name, code, log in results if code]
    for name, log in failures:
        print(f'FAIL {name}:\n{log}')
    print(f'{len(results)-len(failures)}/{len(results)} isolated backend test scripts passed.')
    return int(bool(failures))


if __name__ == '__main__':
    raise SystemExit(main())
