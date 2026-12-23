"""Rebuild source-only audit artifacts without accessing or writing a live DB."""
import csv,json,os,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'server'))
with tempfile.TemporaryDirectory() as tmp:
    os.environ.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',DATABASE_PATH=str(Path(tmp)/'audit.sqlite'),JWT_SECRET='offline-audit-only-test-key-0123456789abcdef0123456789')
    import main  # register routes, no application startup
    from full_integration_audit import inventory, SPECIAL
    from module_mysql_provisioning import plan
    from enterprise_feature_data import ACTIVE_EXTENSION_TABLES
    report=inventory(); module_plan=plan()
    def save_json(path,content): path.write_text(json.dumps(content,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    def save_csv(path,items):
        with path.open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(items[0]));writer.writeheader()
            writer.writerows({k:'; '.join(map(str,v)) if isinstance(v,list) else v for k,v in r.items()} for r in items)
    save_json(ROOT/'docs/FULL_INTEGRATION_AUDIT.json',report)
    for filename,key in [('FULL_FEATURE_INTEGRATION_AUDIT.csv','features'),('FULL_TABLE_INTEGRATION_AUDIT.csv','tables'),('FULL_API_HANDLER_AUDIT.csv','api_routes')]:
        save_csv(ROOT/'docs'/filename,report[key])
    remaining=[row for row in report['tables'] if not row['source_reference_detected']]
    if remaining: save_csv(ROOT/'docs/REMAINING_CONNECTIVITY_TABLES.csv',remaining)
    save_json(ROOT/'database/MODULE_MYSQL_PLAN.json',module_plan)
    save_csv(ROOT/'database/MODULE_MYSQL_PLAN.csv',module_plan['features'])
    for name in ['ENTERPRISE_FEATURE_DATA_MAP.json','ENTERPRISE_WORKFLOW_DATA_MAP.json']:
        p=ROOT/'database'/name; data=json.loads(p.read_text(encoding='utf-8'))
        for record in data:
            if record['table'] in ACTIVE_EXTENSION_TABLES: record['status']=SPECIAL[record['table']] if record['table'] in SPECIAL else 'enrollment_progress_implemented' if record['table']=='training_enrollment_unit_progress' else 'owner_feedback_implemented' if record['table']=='service_request_satisfaction_ratings' else 'extension_crud_implemented'
        save_json(p,data)
    print('PASS: regenerated audit and dependency maps:', {k:report[k] for k in ('table_count','feature_count','direct_sql_reference_count','foundation_count','implemented_extension_count','representative_routes_registered','tables_without_detected_reference','live_verified')},'API routes:',len(report['api_routes']))
