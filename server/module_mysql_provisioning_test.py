import unittest
from module_mysql_provisioning import plan
class ModuleProvisioningTests(unittest.TestCase):
    def test_offline(self):
        result=plan()
        self.assertEqual(result['table_count'],380)
        self.assertEqual(result['feature_count'],75)
        self.assertFalse(result['live_verified'])
        self.assertEqual(len({r['feature'] for r in result['features']}),75)
        self.assertTrue(next(r for r in result['features'] if r['feature']=='assistant')['tables'])
    def test_live_gaps(self):
        status=dict(missing_tables=['document_attachments'],missing_columns=['employees.id'],missing_indexes=[],missing_foreign_keys=[],table_access_failures=[],schema_complete=False)
        result=plan(status)
        self.assertEqual(next(r for r in result['features'] if r['feature']=='documents')['state'],'schema_gap')
        self.assertEqual(next(r for r in result['features'] if r['feature']=='dashboard')['state'],'schema_gap')
        self.assertFalse(result['schema_complete'])
if __name__=='__main__': unittest.main()
