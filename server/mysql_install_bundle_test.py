"""Offline installer parity and named-database safeguards."""
import contextlib
import io
import runpy
import tempfile
from pathlib import Path
from mysql_backend import split_ddl

root=Path(__file__).resolve().parents[1]
mod=runpy.run_path(str(root/'scripts/prepare-mysql-install.py'))
schema, tables=mod['verify_bundle']()
assert len(tables)==380 and sum(map(len,tables.values()))==2968
with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    path=Path(d)/'fresh.sql'
    for invalid in ('mysql','INFORMATION_SCHEMA','9bad','a`b','has space'):
        assert mod['main'](['--database',invalid,'--output',str(path)])==1
        assert not path.exists()
    args=['--database','sass_hrm_stage_01','--output',str(path)]
    assert mod['main'](args)==0
    initial=path.read_bytes()
    statements=split_ddl(initial.decode())
    assert statements[:2]==[
        'CREATE DATABASE `sass_hrm_stage_01` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci',
        'USE `sass_hrm_stage_01`']
    assert statements[2:]==split_ddl(schema)
    assert mod['main'](args)==1 and path.read_bytes()==initial
print('PASS named fresh-install SQL parity, explicit new database and no overwrite')
