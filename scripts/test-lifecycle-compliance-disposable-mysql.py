"""Run lifecycle/compliance review regression using a fresh isolated MySQL 8.4 container."""
from pathlib import Path
from runpy import run_path
runner=run_path(str(Path(__file__).with_name('test-phase19-disposable-mysql.py')))
if __name__=='__main__':
    raise SystemExit(runner['run_test']('lifecycle_compliance_reviews_test.py'))
