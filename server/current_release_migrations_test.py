"""Verify all retained migrations and foreign keys, not historical table counts."""
import json,re
from pathlib import Path
from mysql_feature_schema_integrity import check_file_package,sql_objects,SCHEMA
from mysql_backend import split_ddl
from schema_audit import split_top_level
ROOT=Path(__file__).resolve().parents[1]
required,indexes,fks=check_file_package()
assert 'leave_request_id' in required['notifications']
assert (len(required),sum(map(len,required.values())),len(indexes),len(fks))==(311,2395,377,500)
retired=set().union(*(json.loads(p.read_text()) for p in (ROOT/'database').glob('PHASE*_RETIRED_TABLES.json')))
assert len(retired)==69 and not retired & set(required)
tables,_,_,order=sql_objects(SCHEMA.read_text())
types={}
for table,ddl in tables.items():
    body=ddl[ddl.index('(')+1:ddl.rfind(') ENGINE=')]
    types[table]={}
    for declaration in split_top_level(body):
        match=re.match(r'^\s*`?(\w+)`?\s+(BIGINT|INT|SMALLINT|VARCHAR|CHAR|DATE|DATETIME|DECIMAL|TEXT|LONGTEXT|TINYINT|DOUBLE)\b(\s*\([^)]*\))?(\s+UNSIGNED)?',declaration,re.I)
        if match:
            name,typ,size,unsigned=match.groups()
            types[table][name.lower()]=(typ.upper(),re.sub(r'\s','',size or ''),bool(unsigned))
for child,col,parent,ref in fks:
    assert types[child][col]==types[parent][ref],(child,col,parent,ref,types[child][col],types[parent][ref])
    assert parent==child or order.index(parent)<order.index(child)
for path in sorted((ROOT/'database').glob('*ADD_ONLY.sql')):
    sql=path.read_text()
    defs,idx,refs,_=sql_objects(sql)
    assert set(defs)<=set(required) and idx<=indexes and refs<=fks,path.name
    assert all(not re.match(r'^\s*(DROP|TRUNCATE|DELETE|INSERT|UPDATE|REPLACE)\b',stmt,re.I) for stmt in split_ddl(sql)),path.name
    for name in defs:
        assert 'ENGINE=InnoDB' in defs[name],(path.name,name)
print(f'PASS: all {len(fks)} FK column types, 69 retired tables absent, {len(list((ROOT/"database").glob("*ADD_ONLY.sql")))} additive migrations checked')
