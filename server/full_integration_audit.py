"""Full schema/source inventory; distinguishes evidence from end-to-end certification."""
import json
from fastapi import Depends
from main import app, require_hr
from module_mysql_provisioning import plan
from database_feature_coverage import detect_references
from mysql_connection_audit import FOUNDATION_ONLY
from feature_registry import canonical_feature_contracts
from feature_records import SPECS
from enterprise_feature_data import ACTIVE_EXTENSION_TABLES

IMPLEMENTED = ACTIVE_EXTENSION_TABLES
SPECIAL = {"notification_delivery_attempts":"in_app_reminder_delivery_history_implemented","account_login_investigation_notes":"manual_sign_in_review_implemented","employee_security_session_revocations":"individual_session_revocation_implemented","employee_search_alert_subscriptions":"manual_saved_search_reviews_implemented","employee_dashboard_widgets":"personal_dashboard_layout_implemented","employee_action_snoozes":"personal_action_shortcut_snoozing_implemented","policy_acknowledgement_campaigns":"manual_policy_campaign_tracking_implemented","policy_revision_versions":"policy_revision_fingerprints_implemented", "timesheet_entry_revision_history":"timesheet_revision_history_implemented", "benefit_enrollment_change_events":"benefit_enrollment_history_implemented", "recruitment_match_score_components":"saved_match_component_history_implemented", "hr_task_template_revisions":"template_revision_history_implemented", "employee_pulse_question_bank":"pulse_question_storage_implemented", "employee_pulse_question_options":"pulse_option_storage_implemented"}

def inventory(status=None):
    p=plan(status); refs=detect_references()
    routes={(m,r.path) for r in app.routes for m in getattr(r,'methods',()) if r.path.startswith('/api/')}
    contracts={r['feature_key']:r for r in canonical_feature_contracts()}
    for row in p['features']:
        route=contracts[row['feature']]['representative_get_route']
        row['representative_route']=route; row['api_registered']=('GET',route) in routes
        row['implemented_extensions']=sorted(set(row['tables']) & IMPLEMENTED)
    table_features={t:[] for t in refs}
    for row in p['features']:
        for t in row['tables']: table_features[t].append(row['feature'])
    issues={}
    if status is not None:
        for field in ('missing_tables','missing_columns','missing_indexes','missing_foreign_keys','table_access_failures'):
            for item in status.get(field,[]):
                issues.setdefault(item.split('.',1)[0],[]).append(field+': '+item)
    p['tables']=[dict(table=t, source_modules=sorted(refs[t]), mapped_features=table_features[t],
                     state=SPECIAL[t] if t in SPECIAL else 'enrollment_progress_implemented' if t=='training_enrollment_unit_progress' else 'owner_feedback_implemented' if t=='service_request_satisfaction_ratings' else 'extension_crud_implemented' if t in IMPLEMENTED else 'foundation_needs_workflow_review' if t in FOUNDATION_ONLY else 'existing_schema_needs_workflow_review',
                     source_reference_detected=bool(refs[t]), live_state=('not_live_verified' if status is None else 'schema_or_access_gap' if t in issues else 'structural_match'), live_problems=issues.get(t,[])) for t in sorted(refs)]
    p['api_routes']=[dict(method=m,path=r.path,handler=getattr(r.endpoint,'__name__',''),source_module=getattr(r.endpoint,'__module__','')) for r in app.routes if r.path.startswith('/api/') for m in sorted(getattr(r,'methods',()))]
    p['api_routes'].sort(key=lambda x:(x['path'],x['method']))
    p['implemented_extension_count']=len(IMPLEMENTED)
    p['representative_routes_registered']=sum(r['api_registered'] for r in p['features'])
    p['tables_without_detected_reference']=sum(not v for v in refs.values())
    p['full_workflow_verified_count']=0
    p['note']='Source references and schema access are not full CRUD, permissions, business rules or browser certification. Extension records, enrollment progress, owner-scoped satisfaction, template revision history and pulse question/option storage have isolated SQLite coverage; live MySQL remains unverified.'
    return p

@app.get('/api/admin/database/full-integration-audit')
def full_audit(live:bool=False,user=Depends(require_hr)):
    from mysql_schema_status import database_status
    status=database_status(probe_tables=True,user=user) if live else None
    if status and status.get('engine')!='mysql': status=None
    return inventory(status)

if __name__=='__main__':
    print(json.dumps(inventory(),indent=2))
