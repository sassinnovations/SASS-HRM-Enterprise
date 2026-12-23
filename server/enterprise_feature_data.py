"""Additional schema foundations, not active workflows."""
FEATURE_DATA = (('dashboard', 'employee_dashboard_widgets'), ('workcenter', 'employee_action_snoozes'), ('inbox', 'notification_delivery_attempts'), ('calendar', 'calendar_event_recurrence_rules'), ('orgchart', 'organization_reporting_lines'), ('accounts', 'employee_mfa_enrollments'), ('candidatesearch', 'candidate_resume_file_metadata'), ('recruitment', 'recruitment_jd_match_weight_profiles'), ('interviews', 'interview_availability_slots'), ('leave', 'leave_entitlement_adjustment_requests'), ('attendance', 'attendance_device_sync_checkpoints'), ('shifts', 'shift_coverage_requirements'), ('payrollengine', 'payroll_run_exchange_rate_snapshots'), ('taxcalculator', 'tax_rule_set_revisions'), ('expenses', 'expense_claim_line_items'), ('surveys', 'employee_pulse_question_bank'), ('assets', 'asset_warranty_contracts'), ('documents', 'employee_document_version_metadata'), ('vault', 'secure_document_access_grants'), ('assistant', 'ai_knowledge_article_revisions'), ('assistant', 'ai_action_execution_receipts'))
RELEASE_32_DATA = FEATURE_DATA
RELEASE_33_DATA = (('globalsearch', 'employee_search_alert_subscriptions'), ('reminders', 'workflow_reminder_retry_jobs'), ('coverage', 'leave_coverage_handover_tasks'), ('selfservice', 'self_service_draft_attachments'), ('calendar', 'calendar_event_participants'), ('mysecurity', 'employee_security_session_revocations'), ('securityaudit', 'account_login_investigation_notes'), ('dataquality', 'hr_data_quality_rule_executions'), ('excelcenter', 'module_data_export_jobs'), ('workflowsettings', 'hr_approval_route_definitions'), ('workflowsettings', 'hr_approval_route_steps'), ('approvals', 'hr_approval_delegation_windows'), ('compliance', 'policy_acknowledgement_campaigns'), ('readiness', 'database_finding_remediation_actions'), ('candidatesearch', 'candidate_import_field_mappings'), ('recruitment', 'recruitment_match_score_components'), ('recruitment', 'recruitment_job_publication_channels'), ('interviews', 'interview_reschedule_proposals'), ('tasktemplates', 'hr_task_template_revisions'), ('attendance', 'attendance_device_ingestion_batches'), ('corrections', 'attendance_correction_supporting_files'), ('leave', 'leave_request_handover_items'), ('timesheets', 'timesheet_entry_revision_history'), ('payrollengine', 'payroll_run_component_totals'), ('payrollengine', 'payroll_bank_reconciliation_entries'), ('expenses', 'expense_line_receipt_links'), ('growthplans', 'development_milestone_completion_evidence'), ('surveys', 'employee_pulse_question_options'), ('assets', 'asset_reservation_requests'), ('documents', 'employee_document_retention_schedules'), ('vault', 'secure_document_access_audit_events'), ('assistant', 'ai_knowledge_ingestion_jobs'), ('assistant', 'ai_answer_evaluation_runs'), ('assistant', 'ai_action_confirmation_events'))
FEATURE_DATA = RELEASE_32_DATA + RELEASE_33_DATA
RELEASE_32_TABLES = tuple(table for feature, table in RELEASE_32_DATA)
RELEASE_33_TABLES = tuple(table for feature, table in RELEASE_33_DATA)
FEATURE_DATA_TABLES = tuple(table for feature, table in FEATURE_DATA)

# Explicit HR administrator workflows (records, not full downstream automation).
ACTIVE_EXTENSION_TABLES = frozenset(('asset_warranty_contracts', 'shift_coverage_requirements', 'recruitment_job_publication_channels'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('leave_request_handover_items',))

PHASE5_FEATURE_DATA = (('recruitment', 'recruitment_job_skill_requirements'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE5_FEATURE_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(table for _,table in PHASE5_FEATURE_DATA)

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(())

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('development_milestone_completion_evidence','asset_reservation_requests'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('interview_reschedule_proposals', 'expense_claim_line_items'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('hr_task_template_revisions','employee_pulse_question_bank','employee_pulse_question_options'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('recruitment_match_score_components',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('timesheet_entry_revision_history',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(())

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('policy_acknowledgement_campaigns',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('employee_action_snoozes',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('employee_search_alert_subscriptions','employee_dashboard_widgets'))

# Phase 17: signed-session revocation is enforced by authenticated requests.
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('employee_security_session_revocations',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('account_login_investigation_notes',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('notification_delivery_attempts',))

# Fixed-year tax reference snapshots, not statutory payroll rules.
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('tax_rule_set_revisions',))

# HR-only manual record workflows with explicit validation and persisted decisions.
PERSONNEL_REVIEW_DATA = (('interviews', 'candidate_interview_feedback'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PERSONNEL_REVIEW_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PERSONNEL_REVIEW_DATA)

FOLLOWUP_REVIEW_DATA = (('recruitment', 'candidate_assessment_results'), ('recruitment', 'candidate_reference_check_reviews'), ('leave', 'leave_return_to_work_confirmations'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + FOLLOWUP_REVIEW_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in FOLLOWUP_REVIEW_DATA)

PAYROLL_ATTENDANCE_REVIEW_DATA = (('attendance', 'attendance_overtime_requests'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PAYROLL_ATTENDANCE_REVIEW_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PAYROLL_ATTENDANCE_REVIEW_DATA)

LIFECYCLE_COMPLIANCE_DATA = (('leave', 'leave_encashment_requests'), ('leave', 'leave_entitlement_adjustment_requests'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + LIFECYCLE_COMPLIANCE_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in LIFECYCLE_COMPLIANCE_DATA)

OPERATIONAL_LIFECYCLE_DATA = (('attendance', 'attendance_remote_work_reviews'), ('leave', 'leave_supporting_document_reviews'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + OPERATIONAL_LIFECYCLE_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in OPERATIONAL_LIFECYCLE_DATA)

PHASE25_REVIEW_DATA = (('leave', 'leave_balance_reconciliations'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE25_REVIEW_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE25_REVIEW_DATA)

PHASE26_DATA = (('assets', 'asset_custody_acknowledgements'), ('assets', 'asset_return_confirmations'), ('expenses', 'expense_receipt_verification_cases'), ('offboarding', 'employee_exit_clearance_signoffs'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE26_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE26_DATA)

PHASE27_DATA = ()
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE27_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE27_DATA)

PHASE28_DATA = (('dataquality', 'privacy_data_correction_requests'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE28_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE28_DATA)

PHASE29_DATA = (('dataquality', 'employee_hr_case_consents'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE29_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE29_DATA)

PHASE30_DATA = (('attendance', 'attendance_exception_reviews'), ('attendance', 'attendance_location_exception_reviews'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE30_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE30_DATA)

PHASE31_DATA = (('attendance', 'attendance_break_logs'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE31_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE31_DATA)

PHASE32_DATA = (('coverage','leave_coverage_handover_tasks'),('requestdesk','hr_ticket_escalation_records'),('leave','leave_blackout_periods'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE32_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE32_DATA)

PHASE33_DATA = tuple(('assets',t) for t in ('asset_stocktake_sessions','asset_stocktake_items','asset_disposal_approvals'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE33_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE33_DATA)

PHASE34_DATA = tuple(('recruitment',t) for t in ('recruitment_candidate_talent_tags','candidate_duplicate_review_cases','candidate_stage_sla_cases'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE34_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE34_DATA)

PHASE35_DATA = (('dataquality', 'hr_data_quality_rule_executions'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE35_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE35_DATA)

PHASE36_DATA = (('readiness', 'database_finding_remediation_actions'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE36_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE36_DATA)

PHASE37_DATA = (('compliance','compliance_evidence_register'),('dataquality','data_access_review_cases'),('dataquality','data_retention_rules'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE37_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE37_DATA)

PHASE38_DATA = (('dataquality', 'retention_hold_requests'), ('dataquality', 'employee_data_export_requests'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE38_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE38_DATA)

PHASE39_DATA = tuple(('attendance',t) for t in ('attendance_device_registry','attendance_device_maintenance_cases','attendance_device_clock_drift_logs'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE39_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE39_DATA)

PHASE40_DATA = tuple(('shifts',t) for t in ('attendance_shift_change_requests','attendance_roster_publications'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE40_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE40_DATA)

PHASE45_DATA = tuple(('attendance',t) for t in ('attendance_device_employee_links','attendance_device_ingestion_batches','attendance_device_sync_checkpoints'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE45_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE45_DATA)

PHASE46_DATA = (('recruitment','recruitment_screening_templates'),)
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE46_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE46_DATA)

PHASE48_DATA = tuple(('interviews',t) for t in ('recruitment_interview_panel_members','recruitment_interview_scorecards'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE48_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE48_DATA)

PHASE49_DATA = tuple(('compensationsettings',t) for t in ('payroll_component_catalog','payroll_employee_components'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE49_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE49_DATA)

PHASE50_DATA = (('organization','workforce_headcount_plans'),('recruitment','recruitment_requisition_requests'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE50_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE50_DATA)

PHASE51_DATA = tuple(('recruitment',t) for t in ('candidate_offer_approvals','recruitment_offer_acceptance_events'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE51_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE51_DATA)

PHASE52_DATA = tuple(('readiness',t) for t in ('integration_connector_health_results','integration_sync_runs','integration_sync_errors'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE52_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(t for _,t in PHASE52_DATA)
