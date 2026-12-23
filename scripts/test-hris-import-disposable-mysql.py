#!/usr/bin/env python3
"""Run HRIS safety tests on a fresh disposable MySQL 8.4 container."""
from pathlib import Path
from runpy import run_path
runner=run_path(str(Path(__file__).with_name('test-phase19-disposable-mysql.py')))
if __name__=='__main__':
    for name in ('hris_import_safety_upgrade_test.py','hris_import_management_test.py'):
        result=runner['run_test'](name)
        if result: raise SystemExit(result)
    raise SystemExit(0)
