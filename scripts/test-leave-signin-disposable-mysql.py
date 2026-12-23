#!/usr/bin/env python3
"""Launch an isolated MySQL 8.4 test using the existing disposable container runner."""
from pathlib import Path
from runpy import run_path
runner = run_path(str(Path(__file__).with_name('test-phase19-disposable-mysql.py')))
if __name__ == '__main__':
    raise SystemExit(runner['run_test']('leave_signin_insights_test.py'))
