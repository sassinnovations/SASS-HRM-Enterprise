-- Add-only enterprise workflow storage foundations. Existing rows are not modified.
-- Nullable parent links preserve parent deletion; retention and access policies require application implementation.
CREATE TABLE IF NOT EXISTS employee_search_alert_subscriptions (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NULL,
  saved_search_id BIGINT NULL,
  frequency ENUM('daily','weekly') NOT NULL,
  enabled BOOLEAN NOT NULL DEFAULT TRUE,
  last_checked_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_employee_search_alert_subscriptions_1 (saved_search_id),
  UNIQUE KEY ux_employee_search_alert_subscriptions (employee_id,saved_search_id),
  FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL,
  FOREIGN KEY (saved_search_id) REFERENCES employee_saved_searches(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS workflow_reminder_retry_jobs (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  dispatch_id BIGINT NULL,
  attempt_no SMALLINT UNSIGNED NOT NULL,
  next_attempt_at DATETIME NOT NULL,
  job_status ENUM('queued','running','done','failed') NOT NULL DEFAULT 'queued',
  error_code VARCHAR(80) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_workflow_reminder_retry_jobs (dispatch_id,attempt_no),
  FOREIGN KEY (dispatch_id) REFERENCES workflow_reminder_dispatches(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS leave_coverage_handover_tasks (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  plan_id BIGINT NULL,
  assignee_id BIGINT NULL,
  task_title VARCHAR(191) NOT NULL,
  due_date DATE NULL,
  task_status ENUM('open','done','cancelled') NOT NULL DEFAULT 'open',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_leave_coverage_handover_tasks_1 (plan_id),
  INDEX ix_leave_coverage_handover_tasks_2 (assignee_id),
  FOREIGN KEY (plan_id) REFERENCES leave_coverage_manual_plans(id) ON DELETE SET NULL,
  FOREIGN KEY (assignee_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS self_service_draft_attachments (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  draft_id BIGINT NULL,
  storage_key VARCHAR(191) NOT NULL,
  original_name VARCHAR(255) NOT NULL,
  mime_type VARCHAR(127) NOT NULL,
  size_bytes BIGINT UNSIGNED NOT NULL,
  scan_status ENUM('pending','clean','blocked') NOT NULL DEFAULT 'pending',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_self_service_draft_attachments_1 (draft_id),
  UNIQUE KEY ux_self_service_draft_attachments (storage_key),
  FOREIGN KEY (draft_id) REFERENCES self_service_drafts(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS calendar_event_participants (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  event_id BIGINT NULL,
  employee_id BIGINT NULL,
  response_status ENUM('pending','accepted','declined','tentative') NOT NULL DEFAULT 'pending',
  responded_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_calendar_event_participants_1 (employee_id),
  UNIQUE KEY ux_calendar_event_participants (event_id,employee_id),
  FOREIGN KEY (event_id) REFERENCES personal_calendar_events(id) ON DELETE SET NULL,
  FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS employee_security_session_revocations (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NULL,
  session_digest CHAR(64) NOT NULL,
  revoked_at DATETIME NOT NULL,
  reason_code VARCHAR(80) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_employee_security_session_revocations_1 (employee_id),
  UNIQUE KEY ux_employee_security_session_revocations (session_digest),
  FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS account_login_investigation_notes (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  login_event_id BIGINT NULL,
  reviewer_id BIGINT NULL,
  finding_code VARCHAR(80) NOT NULL,
  review_status ENUM('open','resolved','dismissed') NOT NULL DEFAULT 'open',
  reviewed_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_account_login_investigation_notes_1 (login_event_id),
  INDEX ix_account_login_investigation_notes_2 (reviewer_id),
  FOREIGN KEY (login_event_id) REFERENCES account_login_events(id) ON DELETE SET NULL,
  FOREIGN KEY (reviewer_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hr_data_quality_rule_executions (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  policy_id BIGINT NULL,
  rule_code VARCHAR(80) NOT NULL,
  checked_count BIGINT UNSIGNED NOT NULL,
  failed_count BIGINT UNSIGNED NOT NULL,
  started_at DATETIME NOT NULL,
  finished_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_hr_data_quality_rule_executions_1 (policy_id),
  FOREIGN KEY (policy_id) REFERENCES hr_data_quality_policies(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS module_data_export_jobs (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  requested_by BIGINT NULL,
  module_key VARCHAR(80) NOT NULL,
  file_format ENUM('csv','xlsx') NOT NULL,
  job_status ENUM('queued','running','ready','failed','expired') NOT NULL DEFAULT 'queued',
  storage_key VARCHAR(191) NULL,
  expires_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_module_data_export_jobs_1 (requested_by),
  FOREIGN KEY (requested_by) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS module_import_column_mappings (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NULL,
  module_key VARCHAR(80) NOT NULL,
  mapping_name VARCHAR(120) NOT NULL,
  column_mapping JSON NOT NULL,
  revision_no INT UNSIGNED NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_module_import_column_mappings (employee_id,module_key,mapping_name,revision_no),
  FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS organization_work_locations (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  office_id BIGINT NULL,
  location_code VARCHAR(80) NOT NULL,
  location_name VARCHAR(191) NOT NULL,
  timezone_name VARCHAR(80) NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_organization_work_locations (office_id,location_code),
  FOREIGN KEY (office_id) REFERENCES organization_offices(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS organization_business_calendar_rules (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  office_id BIGINT NULL,
  weekday_no TINYINT UNSIGNED NOT NULL CHECK (weekday_no BETWEEN 1 AND 7),
  is_working_day BOOLEAN NOT NULL,
  effective_from DATE NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_organization_business_calendar_rules (office_id,weekday_no,effective_from),
  FOREIGN KEY (office_id) REFERENCES organization_offices(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hr_approval_route_definitions (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  department_id BIGINT NULL,
  workflow_key VARCHAR(80) NOT NULL,
  revision_no INT UNSIGNED NOT NULL,
  active_flag BOOLEAN NOT NULL DEFAULT FALSE,
  route_name VARCHAR(191) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_hr_approval_route_definitions (department_id,workflow_key,revision_no),
  FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hr_approval_route_steps (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  route_id BIGINT NULL,
  approver_id BIGINT NULL,
  step_no SMALLINT UNSIGNED NOT NULL,
  approver_role VARCHAR(80) NULL,
  due_hours INT UNSIGNED NULL,
  required_flag BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_hr_approval_route_steps_1 (approver_id),
  UNIQUE KEY ux_hr_approval_route_steps (route_id,step_no),
  FOREIGN KEY (route_id) REFERENCES hr_approval_route_definitions(id) ON DELETE SET NULL,
  FOREIGN KEY (approver_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hr_approval_delegation_windows (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  delegator_id BIGINT NULL,
  delegate_id BIGINT NULL,
  workflow_key VARCHAR(80) NOT NULL,
  starts_at DATETIME NOT NULL,
  ends_at DATETIME NOT NULL,
  revoked_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_hr_approval_delegation_windows_1 (delegate_id),
  UNIQUE KEY ux_hr_approval_delegation_windows (delegator_id,workflow_key,starts_at),
  FOREIGN KEY (delegator_id) REFERENCES employees(id) ON DELETE SET NULL,
  FOREIGN KEY (delegate_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS policy_acknowledgement_campaigns (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  policy_id BIGINT NULL,
  owner_id BIGINT NULL,
  campaign_name VARCHAR(191) NOT NULL,
  opens_at DATETIME NOT NULL,
  due_at DATETIME NOT NULL,
  campaign_status ENUM('draft','open','closed') NOT NULL DEFAULT 'draft',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_policy_acknowledgement_campaigns_1 (policy_id),
  INDEX ix_policy_acknowledgement_campaigns_2 (owner_id),
  FOREIGN KEY (policy_id) REFERENCES policies(id) ON DELETE SET NULL,
  FOREIGN KEY (owner_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hr_report_delivery_schedules (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  report_id BIGINT NULL,
  recipient_id BIGINT NULL,
  frequency ENUM('daily','weekly','monthly') NOT NULL,
  timezone_name VARCHAR(80) NOT NULL,
  next_run_at DATETIME NOT NULL,
  enabled BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_hr_report_delivery_schedules_1 (recipient_id),
  UNIQUE KEY ux_hr_report_delivery_schedules (report_id,recipient_id,frequency),
  FOREIGN KEY (report_id) REFERENCES hr_saved_report_definitions(id) ON DELETE SET NULL,
  FOREIGN KEY (recipient_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS database_finding_remediation_actions (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  finding_id BIGINT NULL,
  owner_id BIGINT NULL,
  action_title VARCHAR(191) NOT NULL,
  due_date DATE NULL,
  resolution_status ENUM('open','resolved','waived') NOT NULL DEFAULT 'open',
  resolved_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_database_finding_remediation_actions_1 (finding_id),
  INDEX ix_database_finding_remediation_actions_2 (owner_id),
  FOREIGN KEY (finding_id) REFERENCES database_verification_findings(id) ON DELETE SET NULL,
  FOREIGN KEY (owner_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS candidate_import_field_mappings (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  batch_id BIGINT NULL,
  source_column VARCHAR(191) NOT NULL,
  target_field VARCHAR(80) NOT NULL,
  transform_key VARCHAR(80) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_candidate_import_field_mappings (batch_id,source_column),
  FOREIGN KEY (batch_id) REFERENCES candidate_import_batches(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS recruitment_match_score_components (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  result_id BIGINT NULL,
  component_key VARCHAR(80) NOT NULL,
  component_score DECIMAL(7,3) NOT NULL CHECK (component_score BETWEEN 0 AND 100),
  component_weight DECIMAL(7,6) NOT NULL CHECK (component_weight BETWEEN 0 AND 1),
  evidence_summary VARCHAR(500) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_recruitment_match_score_components (result_id,component_key),
  FOREIGN KEY (result_id) REFERENCES recruitment_match_results(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS recruitment_job_publication_channels (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  job_id BIGINT NULL,
  channel_code VARCHAR(80) NOT NULL,
  external_reference VARCHAR(191) NULL,
  publication_status ENUM('draft','published','withdrawn','failed') NOT NULL DEFAULT 'draft',
  published_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_recruitment_job_publication_channels (job_id,channel_code),
  FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS interview_reschedule_proposals (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  interview_id BIGINT NULL,
  proposed_by BIGINT NULL,
  proposed_start DATETIME NOT NULL,
  duration_minutes SMALLINT UNSIGNED NOT NULL CHECK (duration_minutes > 0),
  timezone_name VARCHAR(80) NOT NULL,
  proposal_status ENUM('pending','accepted','declined','expired') NOT NULL DEFAULT 'pending',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_interview_reschedule_proposals_1 (interview_id),
  INDEX ix_interview_reschedule_proposals_2 (proposed_by),
  FOREIGN KEY (interview_id) REFERENCES interviews(id) ON DELETE SET NULL,
  FOREIGN KEY (proposed_by) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS onboarding_equipment_requests (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  onboarding_id BIGINT NULL,
  asset_id BIGINT NULL,
  equipment_category VARCHAR(100) NOT NULL,
  needed_by DATE NULL,
  request_status ENUM('requested','allocated','delivered','cancelled') NOT NULL DEFAULT 'requested',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_onboarding_equipment_requests_1 (onboarding_id),
  INDEX ix_onboarding_equipment_requests_2 (asset_id),
  FOREIGN KEY (onboarding_id) REFERENCES onboarding(id) ON DELETE SET NULL,
  FOREIGN KEY (asset_id) REFERENCES assets(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS offboarding_access_revocation_tasks (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  offboarding_id BIGINT NULL,
  owner_id BIGINT NULL,
  system_key VARCHAR(100) NOT NULL,
  due_at DATETIME NULL,
  revocation_status ENUM('pending','completed','waived') NOT NULL DEFAULT 'pending',
  completed_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_offboarding_access_revocation_tasks_1 (owner_id),
  UNIQUE KEY ux_offboarding_access_revocation_tasks (offboarding_id,system_key),
  FOREIGN KEY (offboarding_id) REFERENCES offboarding(id) ON DELETE SET NULL,
  FOREIGN KEY (owner_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS service_request_satisfaction_ratings (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  request_id BIGINT NULL,
  employee_id BIGINT NULL,
  rating TINYINT UNSIGNED NOT NULL CHECK (rating BETWEEN 1 AND 5),
  comment_text VARCHAR(500) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_service_request_satisfaction_ratings_1 (employee_id),
  UNIQUE KEY ux_service_request_satisfaction_ratings (request_id,employee_id),
  FOREIGN KEY (request_id) REFERENCES service_requests(id) ON DELETE SET NULL,
  FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hr_task_template_revisions (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  template_id BIGINT NULL,
  author_id BIGINT NULL,
  revision_no INT UNSIGNED NOT NULL,
  template_snapshot JSON NOT NULL,
  published_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_hr_task_template_revisions_1 (author_id),
  UNIQUE KEY ux_hr_task_template_revisions (template_id,revision_no),
  FOREIGN KEY (template_id) REFERENCES hr_task_templates(id) ON DELETE SET NULL,
  FOREIGN KEY (author_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS attendance_device_ingestion_batches (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  device_id BIGINT NULL,
  batch_key VARCHAR(100) NOT NULL,
  event_count INT UNSIGNED NOT NULL,
  accepted_count INT UNSIGNED NOT NULL,
  received_at DATETIME NOT NULL,
  processing_status ENUM('received','processed','failed') NOT NULL DEFAULT 'received',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_attendance_device_ingestion_batches (device_id,batch_key),
  FOREIGN KEY (device_id) REFERENCES attendance_device_registry(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS attendance_correction_supporting_files (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  correction_id BIGINT NULL,
  storage_key VARCHAR(191) NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  content_sha256 CHAR(64) NOT NULL,
  scan_status ENUM('pending','clean','blocked') NOT NULL DEFAULT 'pending',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_attendance_correction_supporting_files_1 (correction_id),
  UNIQUE KEY ux_attendance_correction_supporting_files (storage_key),
  FOREIGN KEY (correction_id) REFERENCES attendance_corrections(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS shift_employee_availability_windows (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NULL,
  starts_at DATETIME NOT NULL,
  ends_at DATETIME NOT NULL,
  availability ENUM('available','unavailable','preferred') NOT NULL,
  timezone_name VARCHAR(80) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_shift_employee_availability_windows (employee_id,starts_at,ends_at),
  FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS leave_request_handover_items (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  leave_request_id BIGINT NULL,
  cover_employee_id BIGINT NULL,
  handover_title VARCHAR(191) NOT NULL,
  due_date DATE NULL,
  completed_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_leave_request_handover_items_1 (leave_request_id),
  INDEX ix_leave_request_handover_items_2 (cover_employee_id),
  FOREIGN KEY (leave_request_id) REFERENCES leave_requests(id) ON DELETE SET NULL,
  FOREIGN KEY (cover_employee_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS timesheet_entry_revision_history (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  entry_id BIGINT NULL,
  changed_by BIGINT NULL,
  revision_no INT UNSIGNED NOT NULL,
  hours_before DECIMAL(8,2) NOT NULL,
  hours_after DECIMAL(8,2) NOT NULL,
  change_reason VARCHAR(255) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_timesheet_entry_revision_history_1 (changed_by),
  UNIQUE KEY ux_timesheet_entry_revision_history (entry_id,revision_no),
  FOREIGN KEY (entry_id) REFERENCES timesheet_entries(id) ON DELETE SET NULL,
  FOREIGN KEY (changed_by) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS payroll_run_component_totals (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  pay_run_id BIGINT NULL,
  component_id BIGINT NULL,
  currency_code CHAR(3) NOT NULL,
  total_amount DECIMAL(18,4) NOT NULL,
  employee_count INT UNSIGNED NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_payroll_run_component_totals_1 (component_id),
  UNIQUE KEY ux_payroll_run_component_totals (pay_run_id,component_id,currency_code),
  FOREIGN KEY (pay_run_id) REFERENCES pay_runs_v2(id) ON DELETE SET NULL,
  FOREIGN KEY (component_id) REFERENCES payroll_component_catalog(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS payroll_bank_reconciliation_entries (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  disbursement_item_id BIGINT NULL,
  bank_reference_digest CHAR(64) NOT NULL,
  settled_amount DECIMAL(18,4) NOT NULL,
  currency_code CHAR(3) NOT NULL,
  reconciliation_status ENUM('pending','matched','mismatch') NOT NULL DEFAULT 'pending',
  settled_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_payroll_bank_reconciliation_entries_1 (disbursement_item_id),
  UNIQUE KEY ux_payroll_bank_reconciliation_entries (bank_reference_digest),
  FOREIGN KEY (disbursement_item_id) REFERENCES payroll_disbursement_items(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS payslip_employee_dispute_requests (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  payslip_id BIGINT NULL,
  employee_id BIGINT NULL,
  dispute_category VARCHAR(80) NOT NULL,
  dispute_status ENUM('open','under_review','resolved','withdrawn') NOT NULL DEFAULT 'open',
  resolved_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_payslip_employee_dispute_requests_1 (payslip_id),
  INDEX ix_payslip_employee_dispute_requests_2 (employee_id),
  FOREIGN KEY (payslip_id) REFERENCES payslips(id) ON DELETE SET NULL,
  FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS benefit_enrollment_change_events (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  enrollment_id BIGINT NULL,
  changed_by BIGINT NULL,
  effective_date DATE NOT NULL,
  change_type ENUM('enroll','modify','cancel') NOT NULL,
  review_status ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_benefit_enrollment_change_events_1 (enrollment_id),
  INDEX ix_benefit_enrollment_change_events_2 (changed_by),
  FOREIGN KEY (enrollment_id) REFERENCES benefit_enrollments(id) ON DELETE SET NULL,
  FOREIGN KEY (changed_by) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS expense_line_receipt_links (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  line_item_id BIGINT NULL,
  storage_key VARCHAR(191) NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  scan_status ENUM('pending','clean','blocked') NOT NULL DEFAULT 'pending',
  content_sha256 CHAR(64) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_expense_line_receipt_links_1 (line_item_id),
  UNIQUE KEY ux_expense_line_receipt_links (storage_key),
  FOREIGN KEY (line_item_id) REFERENCES expense_claim_line_items(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS performance_appraisal_rating_breakdown (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  appraisal_id BIGINT NULL,
  criterion_key VARCHAR(80) NOT NULL,
  score DECIMAL(8,3) NOT NULL,
  maximum_score DECIMAL(8,3) NOT NULL CHECK (maximum_score > 0),
  weight DECIMAL(7,6) NOT NULL CHECK (weight BETWEEN 0 AND 1),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_performance_appraisal_rating_breakdown (appraisal_id,criterion_key),
  FOREIGN KEY (appraisal_id) REFERENCES performance_appraisals(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS performance_checkin_agenda_items (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  checkin_id BIGINT NULL,
  item_order SMALLINT UNSIGNED NOT NULL,
  topic VARCHAR(191) NOT NULL,
  item_status ENUM('planned','discussed','deferred') NOT NULL DEFAULT 'planned',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_performance_checkin_agenda_items (checkin_id,item_order),
  FOREIGN KEY (checkin_id) REFERENCES performance_checkins(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS development_milestone_completion_evidence (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  milestone_id BIGINT NULL,
  evidence_reference VARCHAR(191) NOT NULL,
  review_status ENUM('pending','accepted','rejected') NOT NULL DEFAULT 'pending',
  submitted_at DATETIME NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_development_milestone_completion_evidence_1 (milestone_id),
  FOREIGN KEY (milestone_id) REFERENCES performance_development_milestones(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS training_course_learning_units (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  course_id BIGINT NULL,
  unit_no SMALLINT UNSIGNED NOT NULL,
  unit_title VARCHAR(191) NOT NULL,
  estimated_minutes INT UNSIGNED NULL,
  required_flag BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_training_course_learning_units (course_id,unit_no),
  FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS training_enrollment_unit_progress (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  enrollment_id BIGINT NULL,
  unit_id BIGINT NULL,
  progress_percent TINYINT UNSIGNED NOT NULL DEFAULT 0 CHECK (progress_percent <= 100),
  completed_at DATETIME NULL,
  last_viewed_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_training_enrollment_unit_progress_1 (unit_id),
  UNIQUE KEY ux_training_enrollment_unit_progress (enrollment_id,unit_id),
  FOREIGN KEY (enrollment_id) REFERENCES enrollments(id) ON DELETE SET NULL,
  FOREIGN KEY (unit_id) REFERENCES training_course_learning_units(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS employee_pulse_question_options (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  question_id BIGINT NULL,
  option_order SMALLINT UNSIGNED NOT NULL,
  option_label VARCHAR(191) NOT NULL,
  numeric_value DECIMAL(8,3) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_employee_pulse_question_options (question_id,option_order),
  FOREIGN KEY (question_id) REFERENCES employee_pulse_question_bank(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS asset_reservation_requests (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  asset_id BIGINT NULL,
  employee_id BIGINT NULL,
  starts_at DATETIME NOT NULL,
  ends_at DATETIME NOT NULL,
  reservation_status ENUM('pending','approved','rejected','cancelled') NOT NULL DEFAULT 'pending',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_asset_reservation_requests_1 (asset_id),
  INDEX ix_asset_reservation_requests_2 (employee_id),
  FOREIGN KEY (asset_id) REFERENCES assets(id) ON DELETE SET NULL,
  FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS product_version_release_checklists (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  version_id BIGINT NULL,
  owner_id BIGINT NULL,
  check_key VARCHAR(80) NOT NULL,
  check_status ENUM('pending','passed','failed','waived') NOT NULL DEFAULT 'pending',
  checked_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_product_version_release_checklists_1 (owner_id),
  UNIQUE KEY ux_product_version_release_checklists (version_id,check_key),
  FOREIGN KEY (version_id) REFERENCES product_catalog_versions(id) ON DELETE SET NULL,
  FOREIGN KEY (owner_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS project_milestone_dependency_links (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  milestone_id BIGINT NULL,
  predecessor_id BIGINT NULL,
  dependency_type ENUM('finish_to_start','start_to_start') NOT NULL DEFAULT 'finish_to_start',
  lag_days SMALLINT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_project_milestone_dependency_links_1 (predecessor_id),
  UNIQUE KEY ux_project_milestone_dependency_links (milestone_id,predecessor_id),
  FOREIGN KEY (milestone_id) REFERENCES project_catalog_milestones(id) ON DELETE SET NULL,
  FOREIGN KEY (predecessor_id) REFERENCES project_catalog_milestones(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS employee_document_retention_schedules (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  document_id BIGINT NULL,
  retention_until DATE NOT NULL,
  hold_flag BOOLEAN NOT NULL DEFAULT FALSE,
  reviewed_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY ux_employee_document_retention_schedules (document_id),
  FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS secure_document_access_audit_events (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  vault_id BIGINT NULL,
  actor_id BIGINT NULL,
  action_type ENUM('view','download','denied') NOT NULL,
  occurred_at DATETIME NOT NULL,
  request_digest CHAR(64) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_secure_document_access_audit_events_1 (vault_id),
  INDEX ix_secure_document_access_audit_events_2 (actor_id),
  FOREIGN KEY (vault_id) REFERENCES document_vault(id) ON DELETE SET NULL,
  FOREIGN KEY (actor_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ai_knowledge_ingestion_jobs (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  article_id BIGINT NULL,
  requested_by BIGINT NULL,
  content_digest CHAR(64) NOT NULL,
  ingestion_status ENUM('queued','running','complete','failed') NOT NULL DEFAULT 'queued',
  finished_at DATETIME NULL,
  error_code VARCHAR(80) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_ai_knowledge_ingestion_jobs_1 (article_id),
  INDEX ix_ai_knowledge_ingestion_jobs_2 (requested_by),
  FOREIGN KEY (article_id) REFERENCES ai_knowledge_articles(id) ON DELETE SET NULL,
  FOREIGN KEY (requested_by) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ai_answer_evaluation_runs (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  article_id BIGINT NULL,
  reviewer_id BIGINT NULL,
  evaluation_key VARCHAR(100) NOT NULL,
  model_identifier VARCHAR(100) NOT NULL,
  grounded_score DECIMAL(5,2) NULL CHECK (grounded_score BETWEEN 0 AND 100),
  review_status ENUM('pending','passed','failed') NOT NULL DEFAULT 'pending',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_ai_answer_evaluation_runs_1 (article_id),
  INDEX ix_ai_answer_evaluation_runs_2 (reviewer_id),
  FOREIGN KEY (article_id) REFERENCES ai_knowledge_articles(id) ON DELETE SET NULL,
  FOREIGN KEY (reviewer_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ai_action_confirmation_events (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  proposal_id VARCHAR(48) NULL,
  actor_id BIGINT NULL,
  confirmation_type ENUM('approved','rejected','expired') NOT NULL,
  confirmed_at DATETIME NOT NULL,
  request_digest CHAR(64) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_ai_action_confirmation_events_1 (proposal_id),
  INDEX ix_ai_action_confirmation_events_2 (actor_id),
  UNIQUE KEY ux_ai_action_confirmation_events (request_digest),
  FOREIGN KEY (proposal_id) REFERENCES ai_action_proposals(id) ON DELETE SET NULL,
  FOREIGN KEY (actor_id) REFERENCES employees(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
