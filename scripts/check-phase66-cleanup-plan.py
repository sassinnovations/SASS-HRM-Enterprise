"""Exercise the migration allowlist with real Phase 65 schema metadata and simulated rows.

This is a migration-plan safety test, not an actual MySQL execution.
Run with --old-schema pointing to Phase 65 server/mysql_schema.sql.
"""
import argparse, json, re, sys
from pathlib import Path
from runpy import run_path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'server'))
from mysql_feature_schema_integrity import sql_objects
from mysql_backend import split_ddl
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--old-schema',required=True,type=Path)
a=p.parse_args()
old=a.old_schema.read_text()
new=(ROOT/'server/mysql_schema.sql').read_text()
tables,_,relations,_=sql_objects(old)
new_tables,_,new_relations,_=sql_objects(new)
ret=set(json.loads((ROOT/'database/PHASE66_RETIRED_TABLES.json').read_text()))
assert set(tables)-set(new_tables)==ret
assert len(new_tables)==311 and not set(new_tables)-set(tables)
def ddl(s):
    return {m[1]:q for q in split_ddl(s) if (m:=re.match(r'CREATE TABLE IF NOT EXISTS\s+[`"]?(\w+)',q,re.I))}
assert all(ddl(old)[t]==q for t,q in ddl(new).items())
migration=run_path(str(ROOT/'scripts/cleanup-retired-features.py'))
class MemoryDB:
    def __init__(self):
        self.name='qa_phase66'
        self.rows={t:1+(i%5) for i,t in enumerate(sorted(tables))}
        self.edges=[dict(child_schema=self.name,child=c,parent=parent) for c,_,parent,_ in relations]
        self.actions=[]
        self.result=[]
    def cursor(self):return self
    def __enter__(self):return self
    def __exit__(self,*exc):pass
    def rollback(self):pass
    def commit(self):pass
    def fetchall(self):return self.result[:]
    def fetchone(self):return self.result[0] if self.result else None
    def execute(self,sql,params=None):
        if sql.startswith('SELECT DATABASE'):self.result=[{'db':self.name}]
        elif 'information_schema.TABLES' in sql:self.result=[{'name':t} for t in self.rows]
        elif 'information_schema.KEY_COLUMN_USAGE' in sql:self.result=[e for e in self.edges if e['parent'] in self.rows and e['child'] in self.rows]
        elif 'information_schema.COLUMNS' in sql:self.result=[]
        elif sql.startswith('SELECT COUNT(*)'):
            t=re.search(r'`([^\x60]+)`',sql)[1]
            self.result=[{'n':0 if 'WHERE module=' in sql else self.rows[t]}]
        elif sql.startswith('DROP TABLE'):
            t=re.search(r'`([^\x60]+)`',sql)[1];assert t in ret;self.actions.append(t);del self.rows[t];self.result=[]
        elif sql.startswith('DELETE FROM `employee_service_view_settings`'):
            assert params==('page_display',);self.result=[]
        else:raise AssertionError(sql)
db=MemoryDB();before=db.rows.copy()
migration['run'](db,db.name,False)
assert db.rows==before and not db.actions
try:migration['run'](db,'wrong_database',True)
except ValueError:pass
else:raise AssertionError('Wrong database was not refused')
db.edges.append(dict(child_schema=db.name,child='employees',parent=next(iter(ret))))
try:migration['run'](db,db.name,True)
except ValueError:pass
else:raise AssertionError('Unexpected retained FK was not refused')
assert db.rows==before and not db.actions
db.edges.pop();migration['run'](db,db.name,True)
assert set(db.actions)==ret and db.rows=={t:n for t,n in before.items() if t not in ret}
migration['run'](db,db.name,True)
assert len(db.actions)==len(ret)
print('PASS: exact allowlist, all retained DDL byte-identical, dry-run without writes, wrong DB and unexpected FK refused, all retained synthetic counts preserved, idempotence')
