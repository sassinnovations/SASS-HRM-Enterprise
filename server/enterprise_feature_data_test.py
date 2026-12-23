"""Offline regression checks for the 40 additive tables."""
import re
import unittest
from pathlib import Path
from enterprise_feature_data import RELEASE_32_DATA as FEATURE_DATA, RELEASE_32_TABLES as FEATURE_DATA_TABLES
from mysql_feature_schema_integrity import sql_objects, check_file_package, SCHEMA
from mysql_backend import split_ddl
from module_mysql_provisioning import plan
from mysql_connection_audit import FOUNDATION_ONLY
from enterprise_feature_data import ACTIVE_EXTENSION_TABLES

class ExpansionTest(unittest.TestCase):
    def test_migration_and_parent_types(self):
        required, _, _ = check_file_package()
        full, _, _, order = sql_objects(SCHEMA.read_text())
        patch = SCHEMA.parent.parent/'database/32_ENTERPRISE_FEATURE_DATA_ADD_ONLY.sql'
        new, _, fks, new_order = sql_objects(patch.read_text())
        self.assertEqual(len(new),len(FEATURE_DATA_TABLES))
        self.assertEqual(len(required),311)
        self.assertEqual([t for t in order if t in new],new_order)
        self.assertEqual(set(new),set(FEATURE_DATA_TABLES))
        self.assertTrue(set(new)<=FOUNDATION_ONLY | ACTIVE_EXTENSION_TABLES)
        self.assertTrue(all(s.startswith('CREATE TABLE IF NOT EXISTS ') for s in split_ddl(patch.read_text())))
        def dtype(table, col):
            return re.search(r'\b'+col+r'\s+(BIGINT(?:\s+UNSIGNED)?|VARCHAR\(\d+\))\s+NOT NULL', full[table], re.I).group(1).upper()
        for table,col,parent,parent_col in fks:
            self.assertEqual(dtype(table,col),dtype(parent,parent_col),(table,col,parent,parent_col))
    def test_mapped(self):
        rows={r['feature']:r for r in plan()['features']}
        for feature,table in FEATURE_DATA:
            self.assertIn(table,rows[feature]['tables'])
            self.assertEqual(table in rows[feature]['foundation_tables'], table not in ACTIVE_EXTENSION_TABLES)

if __name__=='__main__': unittest.main()
