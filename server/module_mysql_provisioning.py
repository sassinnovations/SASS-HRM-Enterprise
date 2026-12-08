"""Module-level MySQL provisioning plan and read-only verification.
Full installation uses the canonical schema, never partial per-module DDL.
"""
import argparse
import csv
import json
import os
from pathlib import Path
from feature_registry import canonical_feature_contracts
from schema_audit import get_required_schema
from mysql_connection_audit import inspect_mysql_connection, FOUNDATION_ONLY
from database_feature_coverage import detect_references

ROOT = Path(__file__).resolve().parent
# Additional dependencies reviewed against existing source SQL; not exhaustive.
EXTRA = {
    'assistant': ('ai_knowledge_articles','ai_knowledge_scopes','ai_action_proposals','policies','employees'),
    'developer': ('developer_grants','organization_profile','organization_offices','personal_calendar_events'),
    'recruitment': ('candidates','candidate_activity','hiring_stage_settings','jd_import_batches','recruitment_match_runs','recruitment_match_results','recruitment_match_review_notes','candidate_shortlist_decisions'),
    'candidatesearch': ('candidate_import_batches','candidate_import_chunks','recruitment_job_descriptions','recruitment_match_runs','recruitment_match_results','recruitment_match_score_components','recruitment_job_skill_requirements'),
    'expenses': ('expense_policy_settings','expense_claim_details','expense_claim_events','expense_reimbursement_records','expense_review_events'),
    'reminders': ('workflow_reminder_dispatches','notification_delivery_attempts','workspace_workflow_settings'),
    'attendance': ('attendance_capture_events','attendance_photo_evidence','attendance_device_nonces'),
    'payrollengine': ('salary_packages','compensation_workflow_settings'),
}

from enterprise_feature_data import FEATURE_DATA

def plan(status=None):
    required = get_required_schema()
    refs = detect_references()
    issues = set()
    if status is not None:
        issues.update(status['missing_tables'])
        issues.update(status['table_access_failures'])
        for key in ('missing_columns','missing_indexes','missing_foreign_keys'):
            issues.update(x.split('.',1)[0] for x in status[key])
    rows = []
    for contract in canonical_feature_contracts():
        key = contract['feature_key']
        tables = sorted(set(filter(None,contract['key_tables'].split(';'))) | set(EXTRA.get(key,())) | {t for f,t in FEATURE_DATA if f == key})
        unknown = set(tables)-required.keys()
        if unknown:
            raise ValueError(f'{key}: unknown tables {sorted(unknown)}')
        failed = sorted(set(tables)&issues)
        rows.append(dict(feature=key, name=contract['feature_name'], domain=contract['domain'], tables=tables,
                         columns=sum(len(required[t]) for t in tables), foundation_tables=sorted(set(tables)&FOUNDATION_ONLY),
                         problems=failed, state=('no_persistent_table_mapped' if not tables else 'declared_offline' if status is None else 'schema_gap' if failed else 'structural_match')))
    return dict(table_count=len(required), column_count=sum(map(len,required.values())), feature_count=len(rows),
                direct_sql_reference_count=sum(bool(v) for v in refs.values()), foundation_count=len(FOUNDATION_ONLY),
                mapped_table_count=len({t for r in rows for t in r['tables']}), live_verified=status is not None,
                schema_complete=status['schema_complete'] if status is not None else None,
                features=rows, note='Representative dependencies only. No CRUD, authorization or browser certification.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true')
    parser.add_argument('--expected-database',default=None)
    parser.add_argument('--json',type=Path)
    parser.add_argument('--csv',type=Path)
    args=parser.parse_args()
    status=None
    if args.live:
        from dotenv import load_dotenv
        from mysql_backend import raw_mysql_connection
        load_dotenv(ROOT/'.env')
        expected=args.expected_database or os.getenv('MYSQL_DATABASE') or os.getenv('MYSQLDATABASE') or 'sass_hrm'
        try:
            conn=raw_mysql_connection()
            try: status=inspect_mysql_connection(conn,expected,probe_tables=True)
            finally: conn.close()
        except Exception:
            print('FAIL: cannot inspect expected MySQL database; verify configuration and permissions.')
            return 2
    result=plan(status)
    if args.json:
        with args.json.open('x',encoding='utf-8') as f: json.dump(result,f,indent=2)
    if args.csv:
        with args.csv.open('x',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(result['features'][0])); w.writeheader()
            for row in result['features']: w.writerow({k:'; '.join(v) if isinstance(v,list) else v for k,v in row.items()})
    for row in result['features']: print(f"{row['state']:28} {row['name']}: {len(row['tables'])} tables" + (f"; gaps: {', '.join(row['problems'])}" if row['problems'] else ''))
    print({k:v for k,v in result.items() if k!='features'})
    return 2 if status is not None and not status['schema_complete'] else 0

if __name__=='__main__': raise SystemExit(main())
