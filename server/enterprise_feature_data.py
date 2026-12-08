"""Additional schema foundations, not active workflows."""
FEATURE_DATA = (('dashboard', 'employee_dashboard_widgets'), ('workcenter', 'employee_action_snoozes'), ('inbox', 'notification_delivery_attempts'), ('calendar', 'calendar_event_recurrence_rules'), ('employees', 'employee_position_history'), ('orgchart', 'organization_reporting_lines'), ('skills', 'skill_assessment_sessions'), ('accounts', 'employee_mfa_enrollments'), ('companysetup', 'organization_cost_centers'), ('policies', 'policy_revision_versions'), ('reports', 'hr_saved_report_definitions'), ('reports', 'hr_report_execution_runs'), ('candidatesearch', 'candidate_resume_file_metadata'), ('recruitment', 'recruitment_jd_match_weight_profiles'), ('interviews', 'interview_availability_slots'), ('onboarding', 'onboarding_orientation_sessions'), ('offboarding', 'offboarding_knowledge_transfer_items'), ('requestdesk', 'service_request_sla_pauses'), ('tasks', 'hr_task_dependency_links'), ('leave', 'leave_entitlement_adjustment_requests'), ('attendance', 'attendance_device_sync_checkpoints'), ('shifts', 'shift_coverage_requirements'), ('timesheets', 'project_timesheet_billing_codes'), ('payrollengine', 'payroll_run_exchange_rate_snapshots'), ('taxcalculator', 'tax_rule_set_revisions'), ('benefits', 'benefit_plan_eligibility_rules'), ('expenses', 'expense_claim_line_items'), ('performancecycles', 'performance_cycle_rating_scales'), ('performance', 'goal_dependency_links'), ('training', 'training_course_prerequisites'), ('surveys', 'employee_pulse_question_bank'), ('voice', 'employee_voice_resolution_milestones'), ('assets', 'asset_warranty_contracts'), ('products', 'product_catalog_versions'), ('projects', 'project_catalog_milestones'), ('projects', 'project_catalog_team_allocations'), ('documents', 'employee_document_version_metadata'), ('vault', 'secure_document_access_grants'), ('assistant', 'ai_knowledge_article_revisions'), ('assistant', 'ai_action_execution_receipts'))
RELEASE_32_DATA = FEATURE_DATA
RELEASE_33_DATA = (('globalsearch', 'employee_search_alert_subscriptions'), ('reminders', 'workflow_reminder_retry_jobs'), ('coverage', 'leave_coverage_handover_tasks'), ('selfservice', 'self_service_draft_attachments'), ('calendar', 'calendar_event_participants'), ('mysecurity', 'employee_security_session_revocations'), ('securityaudit', 'account_login_investigation_notes'), ('dataquality', 'hr_data_quality_rule_executions'), ('excelcenter', 'module_data_export_jobs'), ('excelcenter', 'module_import_column_mappings'), ('companysetup', 'organization_work_locations'), ('orgsettings', 'organization_business_calendar_rules'), ('workflowsettings', 'hr_approval_route_definitions'), ('workflowsettings', 'hr_approval_route_steps'), ('approvals', 'hr_approval_delegation_windows'), ('compliance', 'policy_acknowledgement_campaigns'), ('reports', 'hr_report_delivery_schedules'), ('readiness', 'database_finding_remediation_actions'), ('candidatesearch', 'candidate_import_field_mappings'), ('recruitment', 'recruitment_match_score_components'), ('recruitment', 'recruitment_job_publication_channels'), ('interviews', 'interview_reschedule_proposals'), ('onboarding', 'onboarding_equipment_requests'), ('offboarding', 'offboarding_access_revocation_tasks'), ('requestdesk', 'service_request_satisfaction_ratings'), ('tasktemplates', 'hr_task_template_revisions'), ('attendance', 'attendance_device_ingestion_batches'), ('corrections', 'attendance_correction_supporting_files'), ('shifts', 'shift_employee_availability_windows'), ('leave', 'leave_request_handover_items'), ('timesheets', 'timesheet_entry_revision_history'), ('payrollengine', 'payroll_run_component_totals'), ('payrollengine', 'payroll_bank_reconciliation_entries'), ('payroll', 'payslip_employee_dispute_requests'), ('benefits', 'benefit_enrollment_change_events'), ('expenses', 'expense_line_receipt_links'), ('appraisals', 'performance_appraisal_rating_breakdown'), ('checkins', 'performance_checkin_agenda_items'), ('growthplans', 'development_milestone_completion_evidence'), ('training', 'training_course_learning_units'), ('training', 'training_enrollment_unit_progress'), ('surveys', 'employee_pulse_question_options'), ('assets', 'asset_reservation_requests'), ('products', 'product_version_release_checklists'), ('projects', 'project_milestone_dependency_links'), ('documents', 'employee_document_retention_schedules'), ('vault', 'secure_document_access_audit_events'), ('assistant', 'ai_knowledge_ingestion_jobs'), ('assistant', 'ai_answer_evaluation_runs'), ('assistant', 'ai_action_confirmation_events'))
FEATURE_DATA = RELEASE_32_DATA + RELEASE_33_DATA
RELEASE_32_TABLES = tuple(table for feature, table in RELEASE_32_DATA)
RELEASE_33_TABLES = tuple(table for feature, table in RELEASE_33_DATA)
FEATURE_DATA_TABLES = tuple(table for feature, table in FEATURE_DATA)

# Explicit HR administrator workflows (records, not full downstream automation).
ACTIVE_EXTENSION_TABLES = frozenset(("product_catalog_versions","project_catalog_milestones","project_catalog_team_allocations","asset_warranty_contracts","organization_cost_centers","organization_work_locations","organization_business_calendar_rules","project_timesheet_billing_codes","training_course_learning_units","product_version_release_checklists","project_milestone_dependency_links","training_enrollment_unit_progress",'training_course_prerequisites','shift_coverage_requirements','onboarding_orientation_sessions','recruitment_job_publication_channels','offboarding_knowledge_transfer_items','offboarding_access_revocation_tasks'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('employee_position_history', 'skill_assessment_sessions', 'shift_employee_availability_windows', 'onboarding_equipment_requests', 'leave_request_handover_items', 'performance_checkin_agenda_items'))

PHASE5_FEATURE_DATA = (('employees', 'employee_certifications'), ('employees', 'employee_education_records'), ('employees', 'employee_license_renewals'), ('recruitment', 'recruitment_job_skill_requirements'), ('performancecycles', 'performance_cycle_rating_scales'), ('appraisals', 'performance_appraisal_rating_breakdown'), ('requestdesk', 'service_request_satisfaction_ratings'))
FEATURE_DATA = tuple(dict.fromkeys(FEATURE_DATA + PHASE5_FEATURE_DATA))
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(table for _,table in PHASE5_FEATURE_DATA)

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('hr_task_dependency_links','goal_dependency_links','service_request_sla_pauses'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('employee_voice_resolution_milestones','development_milestone_completion_evidence','asset_reservation_requests'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('interview_reschedule_proposals','expense_claim_line_items','benefit_plan_eligibility_rules'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('hr_task_template_revisions','employee_pulse_question_bank','employee_pulse_question_options'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('recruitment_match_score_components',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('timesheet_entry_revision_history','benefit_enrollment_change_events'))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('policy_revision_versions',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('policy_acknowledgement_campaigns',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('employee_action_snoozes',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('employee_search_alert_subscriptions','employee_dashboard_widgets'))

# Phase 17: signed-session revocation is enforced by authenticated requests.
ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('employee_security_session_revocations',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('account_login_investigation_notes',))

ACTIVE_EXTENSION_TABLES = ACTIVE_EXTENSION_TABLES | frozenset(('notification_delivery_attempts',))
