"""Compare an original SASS HRM Main schema to Phase 69 and simulate safe cleanup.

This verification does not connect to a MySQL server. Use --old-schema pointing
at server/mysql_schema.sql from the original Main ZIP extracted separately.
The simulated row counts and foreign keys come from synthetic rows and the
actual original schema definitions. Run before considering any live migration.
"""
from pathlib import Path
import argparse, json, re, sys
from runpy import run_path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'server'))
from mysql_feature_schema_integrity import sql_objects

def read_schema(path):
    return sql_objects(path.read_text(encoding='utf-8-sig'))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--old-schema',type=Path,required=True)
    args=p.parse_args()
    old,old_indexes,old_fks,_=read_schema(args.old_schema)
    new,new_indexes,new_fks,_=read_schema(ROOT/'server/mysql_schema.sql')
    migration=run_path(str(ROOT/'scripts/cleanup-retired-features.py'))
    retired=migration['TABLES']; prefs=migration['PREFS']; views=migration['VIEW']
    assert set(old)-set(new)==retired and not set(new)-set(old)
    assert len(old)==380 and len(new)==311 and len(retired)==69
    assert not new_indexes-old_indexes and not new_fks-old_fks
    assert not any(c in new and parent in retired for c,_,parent,_ in old_fks)
    changes={t for t in new if old[t]!=new[t]}
    assert changes=={prefs},changes
    strip_line=lambda ddl:'\n'.join(s.strip() for s in ddl.splitlines() if s.strip() and not s.strip().startswith('default_department '))
    assert strip_line(old[prefs])==strip_line(new[prefs])
    assert 'default_department' in old[prefs] and 'default_department' not in new[prefs]

    class MemoryDB:
        def __init__(self):
            self.name='qa_main_upgrade'
            self.rows={t:tuple(range(1,1+i%5+1)) for i,t in enumerate(sorted(old))}
            self.rows[views]=tuple(range(1,6)); self.page_display=(1,2)
            self.department=True
            self.edges=[dict(child_schema=self.name,child=c,parent=parent) for c,_,parent,_ in old_fks]
            self.actions=[];self.result=[]
        def cursor(self): return self
        def __enter__(self): return self
        def __exit__(self,*exc): pass
        def rollback(self): pass
        def commit(self): pass
        def fetchall(self): return self.result[:]
        def fetchone(self): return self.result[0] if self.result else None
        def execute(self,sql,params=None):
            if sql.startswith('SELECT DATABASE'):self.result=[{'db':self.name}]
            elif 'information_schema.TABLES' in sql:self.result=[{'name':t} for t in self.rows]
            elif 'information_schema.KEY_COLUMN_USAGE' in sql:
                self.result=[e for e in self.edges if e['parent'] in self.rows and e['child'] in self.rows]
            elif 'information_schema.COLUMNS' in sql:
                self.result=[{'present':1}] if self.department else []
            elif sql.startswith('SELECT COUNT(*)'):
                t=re.search(r'`([^`]+)`',sql)[1]
                self.result=[{'n':len(self.page_display) if 'WHERE module=' in sql else len(self.rows[t])}]
            elif sql.startswith('DROP TABLE'):
                t=re.search(r'`([^`]+)`',sql)[1];assert t in retired
                assert not any(e['parent']==t and e['child']!=t and e['child'] in self.rows for e in self.edges)
                self.actions.append(('drop',t));del self.rows[t];self.result=[]
            elif sql.startswith('ALTER TABLE'):
                assert sql==f'ALTER TABLE `{prefs}` DROP COLUMN default_department' and self.department
                self.actions.append(('drop_column',prefs));self.department=False;self.result=[]
            elif sql.startswith('DELETE FROM'):
                assert sql==f'DELETE FROM `{views}` WHERE module=%s' and params==('page_display',)
                self.actions.append(('delete_page_display',views))
                self.rows[views]=tuple(i for i in self.rows[views] if i not in self.page_display);self.page_display=();self.result=[]
            else:raise AssertionError(sql)
    db=MemoryDB(); before=db.rows.copy()
    migration['run'](db,db.name,False)
    assert db.rows==before and db.department and not db.actions
    for expected in ('wrong_database',):
        try:migration['run'](db,expected,True)
        except ValueError:pass
        else:raise AssertionError('Wrong database was not refused')
    db.edges.append(dict(child_schema=db.name,child='employees',parent=next(iter(retired))))
    try:migration['run'](db,db.name,True)
    except ValueError:pass
    else:raise AssertionError('Unexpected retained FK was not refused')
    assert db.rows==before and not db.actions
    db.edges.pop();migration['run'](db,db.name,True)
    expected={t:ids for t,ids in before.items() if t not in retired}
    expected[views]=tuple(i for i in before[views] if i not in (1,2))
    assert db.rows==expected and not db.department and not db.page_display
    assert {t for action,t in db.actions if action=='drop'}==retired
    migration['run'](db,db.name,False)
    assert db.rows==expected
    print('PASS: original Main schema 380 -> 311, exact 69 retirement allowlist; 310 retained DDL identical, only retired planner preference removed; no new FKs/indexes; dry-run and wrong DB/retained FK safety; all synthetic core row IDs preserved')

if __name__=='__main__':main()
