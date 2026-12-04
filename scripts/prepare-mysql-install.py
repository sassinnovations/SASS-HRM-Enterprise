#!/usr/bin/env python3
"""Verify bundled MySQL DDL and optionally write a named fresh-install SQL file.

Works entirely offline. It does not read configuration files or connect to MySQL.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'server'))
from mysql_backend import split_ddl
from schema_audit import get_required_schema

NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_]{0,63}', re.ASCII)
BLOCKED = {'mysql', 'information_schema', 'performance_schema', 'sys'}


def create_statement(name):
    if not NAME.fullmatch(name) or name.lower() in BLOCKED:
        raise ValueError('Use a non-system database name: 1–64 ASCII letters, digits or underscores; first character is not a digit.')
    return f'CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci'


def verify_bundle():
    schema = (ROOT/'server/mysql_schema.sql').read_text(encoding='utf-8')
    app = (ROOT/'database/01_application_schema.sql').read_text(encoding='utf-8')
    if schema != app:
        raise ValueError('Application DDL does not match the server schema.')
    statements = split_ddl(schema)
    if any(not re.match(r'^CREATE (?:TABLE IF NOT EXISTS|(?:UNIQUE )?INDEX)\s', stmt) for stmt in statements):
        raise ValueError('Unexpected statement in application DDL; only table and index creates are allowed.')
    fresh = split_ddl((ROOT/'database/02_FRESH_INSTALL_ALL_IN_ONE.sql').read_text(encoding='utf-8'))
    if fresh != [create_statement('sass_hrm'), 'USE `sass_hrm`', *statements]:
        raise ValueError('Default fresh-install SQL is out of sync or does not require a new database.')
    return schema, get_required_schema()


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', help='Explicit name for a brand-new database')
    parser.add_argument('--output', type=Path, help='New .sql file; never overwritten')
    args=parser.parse_args(argv)
    if (args.database is None)!=(args.output is None):
        parser.error('Supply both --database and --output, or neither to verify only')
    try:
        schema, required=verify_bundle()
        if args.output is not None:
            create=create_statement(args.database)
            if args.output.suffix.lower()!='.sql':
                raise ValueError('Output filename must end in .sql.')
            with args.output.open('x',encoding='utf-8',newline='\n') as fd:
                fd.write('-- NEW DATABASE ONLY. Stop on error; never use mysql --force.\n'
                         f'{create};\nUSE `{args.database}`;\n\n{schema}')
            print(f'Wrote {args.output} for new database {args.database}. No database connection was made.')
        print(f'PASS: offline DDL parity for {len(required)} tables and {sum(map(len, required.values()))} columns.')
    except (OSError, ValueError) as e:
        print(f'ERROR: {e}',file=sys.stderr)
        return 1
    return 0


if __name__=='__main__':
    raise SystemExit(main())
