"""Offline checks for migration 33; no live workflow certification."""
import re, unittest
from pathlib import Path
from enterprise_feature_data import RELEASE_33_DATA, RELEASE_33_TABLES, ACTIVE_EXTENSION_TABLES
from mysql_feature_schema_integrity import check_file_package, sql_objects, SCHEMA
from mysql_backend import split_ddl
from module_mysql_provisioning import plan
from mysql_connection_audit import FOUNDATION_ONLY
class WorkflowDataTest(unittest.TestCase):
    def test_additive(self):
        required, _, _ = check_file_package()
        full, _, _, order = sql_objects(SCHEMA.read_text())
        patch = (SCHEMA.parent.parent/'database/33_ENTERPRISE_WORKFLOW_DATA_ADD_ONLY.sql').read_text()
        tables, indexes, fks, new_order = sql_objects(patch)
        self.assertEqual(len(required),311)
        self.assertEqual(tuple([t for t in order if t in tables]), RELEASE_33_TABLES)
        self.assertEqual(tuple(new_order), RELEASE_33_TABLES)
        self.assertTrue(set(tables) <= FOUNDATION_ONLY | ACTIVE_EXTENSION_TABLES)
        self.assertTrue(all(s.startswith('CREATE TABLE IF NOT EXISTS ') for s in split_ddl(patch)))
        for table, col, parent, ref in fks:
            def dtype(t,c):
                return re.search(r'\b'+c+r'\s+(BIGINT(?:\s+UNSIGNED)?|VARCHAR\(\d+\))\s+(?:NOT NULL|NULL|PRIMARY KEY)',full[t],re.I).group(1).upper()
            self.assertEqual(dtype(table,col),dtype(parent,ref))
            self.assertRegex(full[table],r'FOREIGN KEY \('+col+r'\) REFERENCES '+parent+r'\('+ref+r'\) ON DELETE SET NULL')
            self.assertLess(order.index(parent),order.index(table))
    def test_feature_mapping(self):
        mapped={row['feature']:row for row in plan()['features']}
        for feature, table in RELEASE_33_DATA:
            self.assertEqual(table in mapped[feature]['foundation_tables'],table not in ACTIVE_EXTENSION_TABLES)
if __name__=='__main__': unittest.main()
