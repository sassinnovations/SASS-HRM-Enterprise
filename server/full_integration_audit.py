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
SPECIAL = {'tax_rule_set_revisions': 'tax_reference_history_implemented', 'notification_delivery_attempts': 'in_app_reminder_delivery_history_implemented', 'account_login_investigation_notes': 'manual_sign_in_review_implemented', 'employee_security_session_revocations': 'individual_session_revocation_implemented', 'employee_search_alert_subscriptions': 'manual_saved_search_reviews_implemented', 'employee_dashboard_widgets': 'personal_dashboard_layout_implemented', 'employee_action_snoozes': 'personal_action_shortcut_snoozing_implemented', 'policy_acknowledgement_campaigns': 'manual_policy_campaign_tracking_implemented', 'timesheet_entry_revision_history': 'timesheet_revision_history_implemented', 'recruitment_match_score_components': 'saved_match_component_history_implemented', 'hr_task_template_revisions': 'template_revision_history_implemented', 'employee_pulse_question_bank': 'pulse_question_storage_implemented', 'employee_pulse_question_options': 'pulse_option_storage_implemented'}

SPECIAL.update({'candidate_interview_feedback': 'hr_interview_feedback_implemented'})

SPECIAL.update({'candidate_assessment_results': 'manual_candidate_assessment_implemented', 'candidate_reference_check_reviews': 'manual_candidate_reference_review_implemented', 'leave_return_to_work_confirmations': 'manual_return_to_work_confirmation_implemented'})

SPECIAL.update({'attendance_overtime_requests': 'manual_overtime_review_implemented'})

SPECIAL.update({'leave_encashment_requests': 'manual_leave_encashment_review_implemented', 'leave_entitlement_adjustment_requests': 'manual_leave_adjustments_review_implemented'})

SPECIAL.update({'attendance_remote_work_reviews': 'manual_remote_work_review_implemented', 'leave_supporting_document_reviews': 'manual_leave_document_review_implemented'})

SPECIAL.update({'leave_balance_reconciliations': 'manual_leave_reconciliations_implemented'})
SPECIAL.update({'asset_custody_acknowledgements': 'asset_custody_implemented', 'asset_return_confirmations': 'asset_return_confirmations_implemented', 'expense_receipt_verification_cases': 'expense_receipts_implemented', 'employee_exit_clearance_signoffs': 'exit_clearance_implemented'})

SPECIAL.update({})

SPECIAL.update({'privacy_data_correction_requests': 'manual_privacy_correction_review_implemented'})

SPECIAL.update({'employee_hr_case_consents': 'manual_consent_event_register_implemented'})
SPECIAL.update({'attendance_exception_reviews': 'manual_attendance_exception_review_implemented', 'attendance_location_exception_reviews': 'manual_location_exception_review_implemented'})

SPECIAL.update({'attendance_break_logs': 'manual_break_evidence_implemented'})

SPECIAL.update({"leave_coverage_handover_tasks":"coverage_handover_tasks_implemented","hr_ticket_escalation_records":"hr_ticket_escalations_implemented","leave_blackout_periods":"advisory_leave_blackout_planning_implemented"})

SPECIAL.update({"asset_stocktake_sessions":"physical_inventory_session_implemented","asset_stocktake_items":"physical_inventory_observations_implemented","asset_disposal_approvals":"manual_disposal_decision_implemented"})

SPECIAL.update({"recruitment_candidate_talent_tags":"manual_candidate_tags_implemented","candidate_duplicate_review_cases":"manual_duplicate_review_implemented","candidate_stage_sla_cases":"manual_stage_deadline_implemented"})

SPECIAL.update({'hr_data_quality_rule_executions': 'actual_data_quality_checks_implemented'})

SPECIAL.update({'database_finding_remediation_actions': 'manual_schema_finding_remediation_implemented'})

SPECIAL.update({"compliance_evidence_register":"manual_compliance_evidence_implemented","data_access_review_cases":"manual_access_review_implemented","data_retention_rules":"advisory_retention_configuration_implemented"})

SPECIAL.update({'retention_hold_requests': 'advisory_hold_review_implemented', 'employee_data_export_requests': 'manual_data_export_review_implemented'})

SPECIAL.update({"attendance_device_registry":"administrative_device_inventory_implemented","attendance_device_maintenance_cases":"manual_device_maintenance_implemented","attendance_device_clock_drift_logs":"manual_clock_observation_implemented"})

SPECIAL.update({"attendance_shift_change_requests":"employee_requested_shift_execution_implemented","attendance_roster_publications":"manual_roster_publication_marker_implemented"})

SPECIAL.update({"attendance_device_employee_links":"administrative_opaque_device_mapping_implemented","attendance_device_ingestion_batches":"external_batch_evidence_implemented","attendance_device_sync_checkpoints":"manual_external_report_checkpoint_implemented"})

SPECIAL.update({"recruitment_screening_templates":"versioned_screening_settings_implemented","recruitment_screening_responses":"template_deletion_protection_only"})
SPECIAL.update({"payroll_component_catalog":"planning_component_catalog_implemented","payroll_employee_components":"future_component_planning_implemented","payroll_run_component_totals":"component_deletion_protection_only"})

SPECIAL.update({"recruitment_interview_panel_members":"manual_panel_assignment_crud_implemented","recruitment_interview_scorecards":"candidate_competency_scorecard_crud_implemented"})

SPECIAL.update({"workforce_headcount_plans":"manual_headcount_plan_crud_implemented","recruitment_requisition_requests":"manual_requisition_crud_implemented"})

SPECIAL.update({"candidate_offer_approvals":"manual_offer_approval_draft_crud_implemented","recruitment_offer_acceptance_events":"manual_offer_response_evidence_implemented"})
SPECIAL.update({"integration_connector_health_results":"manual_connector_health_review_crud_implemented","integration_sync_runs":"manual_sync_batch_crud_implemented","integration_sync_errors":"manual_sync_error_crud_implemented"})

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
                     state=SPECIAL[t] if t in SPECIAL else 'extension_crud_implemented' if t in IMPLEMENTED else 'foundation_needs_workflow_review' if t in FOUNDATION_ONLY else 'existing_schema_needs_workflow_review',
                     source_reference_detected=bool(refs[t]), live_state=('not_live_verified' if status is None else 'schema_or_access_gap' if t in issues else 'structural_match'), live_problems=issues.get(t,[])) for t in sorted(refs)]
    p['api_routes']=[dict(method=m,path=r.path,handler=getattr(r.endpoint,'__name__',''),source_module=getattr(r.endpoint,'__module__','')) for r in app.routes if r.path.startswith('/api/') for m in sorted(getattr(r,'methods',()))]
    p['api_routes'].sort(key=lambda x:(x['path'],x['method']))
    p['implemented_extension_count']=len(IMPLEMENTED)
    p['representative_routes_registered']=sum(r['api_registered'] for r in p['features'])
    p['tables_without_detected_reference']=sum(not v for v in refs.values())
    p['full_workflow_verified_count']=0
    p['note']='Source references and schema access are not full CRUD, permissions, business rules or browser certification. Retained extension records, enrollment progress, template revision history and pulse question/option storage have isolated SQLite coverage; live MySQL remains unverified.'
    return p

@app.get('/api/admin/database/full-integration-audit')
def full_audit(live:bool=False,user=Depends(require_hr)):
    from mysql_schema_status import database_status
    status=database_status(probe_tables=True,user=user) if live else None
    if status and status.get('engine')!='mysql': status=None
    return inventory(status)

if __name__=='__main__':
    print(json.dumps(inventory(),indent=2))
