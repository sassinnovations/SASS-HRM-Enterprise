#!/usr/bin/env python3
"""Run tax reference history API tests in a fresh disposable MySQL container."""
from pathlib import Path
from runpy import run_path
runner=run_path(str(Path(__file__).with_name('test-phase19-disposable-mysql.py')))
if __name__=='__main__':
    raise SystemExit(runner['run_test']('tax_reference_history_test.py'))
