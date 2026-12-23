"""Run Phase 30 regression against a fresh isolated MySQL 8.4 container."""
from pathlib import Path
from runpy import run_path
runner=run_path(str(Path(__file__).with_name('test-phase19-disposable-mysql.py')))
if __name__=='__main__':
    raise SystemExit(runner['run_test']('attendance_evidence_reviews_test.py'))
