#!/usr/bin/env python3
"""Create a NEW SASS HRM database, including all canonical module tables."""
import argparse
import getpass
import os
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'server'))
sys.path.insert(0,str(ROOT/'scripts'))
from mysql_backend import split_ddl
from mysql_connection_audit import inspect_mysql_connection
from importlib import import_module
create_statement=import_module('prepare-mysql-install').create_statement
verify_bundle=import_module('prepare-mysql-install').verify_bundle

def provision(conn,name,statements):
    # CREATE without IF NOT EXISTS deliberately refuses an occupied name.
    with conn.cursor() as cursor:
        cursor.execute(create_statement(name))
        cursor.execute(f'USE `{name}`')
        for stmt in statements:
            cursor.execute(stmt)
    conn.commit()
    return inspect_mysql_connection(conn,name,probe_tables=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--database',required=True)
    p.add_argument('--host',default='127.0.0.1')
    p.add_argument('--port',type=int,default=3307)
    p.add_argument('--user',required=True)
    p.add_argument('--confirm',default='')
    a=p.parse_args()
    try:
        create_statement(a.database)
        schema, required=verify_bundle()
    except ValueError as e: p.error(str(e))
    print(f'Plan: create NEW database {a.database}, {len(required)} tables. Existing databases are not altered.')
    if a.confirm!='CREATE':
        print('Dry run only. Add --confirm CREATE to execute.'); return 0
    import pymysql
    password=os.getenv('SASS_MYSQL_PROVISION_PASSWORD')
    if password is None: password=getpass.getpass('MySQL provisioning account password: ')
    try:
        conn=pymysql.connect(host=a.host,port=a.port,user=a.user,password=password,charset='utf8mb4',cursorclass=pymysql.cursors.DictCursor,connect_timeout=10)
        try: result=provision(conn,a.database,split_ddl(schema))
        finally: conn.close()
    except Exception as e:
        print(f'FAIL ({type(e).__name__}): database creation or verification did not finish. MySQL DDL is nontransactional; inspect the target before retrying. No automatic cleanup was attempted.',file=sys.stderr)
        return 2
    print('Schema verification:', 'PASS' if result['schema_complete'] else 'FAIL')
    for key in ('missing_tables','missing_columns','missing_indexes','missing_foreign_keys','table_access_failures'):
        if result[key]: print(key, result[key])
    return 0 if result['schema_complete'] else 2
if __name__=='__main__': raise SystemExit(main())
