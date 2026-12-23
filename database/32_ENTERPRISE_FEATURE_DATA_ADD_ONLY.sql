-- Add-only enterprise functional data foundations; no application data or workflow activation.
CREATE TABLE IF NOT EXISTS employee_dashboard_widgets (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NOT NULL,
  widget_key VARCHAR(80) NOT NULL,
  position SMALLINT UNSIGNED NOT NULL,
  visible BOOLEAN NOT NULL DEFAULT TRUE,
  preferences JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_employee_dashboard_widgets_parent (employee_id),
  UNIQUE KEY ux_employee_dashboard_widgets_natural (employee_id,widget_key),
  FOREIGN KEY (employee_id) REFERENCES employees(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS employee_action_snoozes (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NOT NULL,
  action_key VARCHAR(120) NOT NULL,
  snoozed_until DATETIME NOT NULL,
  reason VARCHAR(255) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_employee_action_snoozes_parent (employee_id),
  UNIQUE KEY ux_employee_action_snoozes_natural (employee_id,action_key),
  FOREIGN KEY (employee_id) REFERENCES employees(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS notification_delivery_attempts (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  notification_id BIGINT NOT NULL,
  channel ENUM('email','in_app','push') NOT NULL,
  attempted_at DATETIME NOT NULL,
  result ENUM('pending','sent','failed') NOT NULL,
  error_code VARCHAR(80) NULL,
  attempt_number SMALLINT UNSIGNED NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_notification_delivery_attempts_parent (notification_id),
  UNIQUE KEY ux_notification_delivery_attempts_natural (notification_id,channel,attempt_number),
  FOREIGN KEY (notification_id) REFERENCES notifications(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS calendar_event_recurrence_rules (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  event_id BIGINT NOT NULL,
  frequency ENUM('daily','weekly','monthly','yearly') NOT NULL,
  repeat_interval SMALLINT UNSIGNED NOT NULL CHECK (repeat_interval > 0),
  until_date DATE NULL,
  timezone_name VARCHAR(80) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_calendar_event_recurrence_rules_parent (event_id),
  UNIQUE KEY ux_calendar_event_recurrence_rules_natural (event_id),
  FOREIGN KEY (event_id) REFERENCES personal_calendar_events(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS organization_reporting_lines (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NOT NULL,
  manager_id BIGINT NOT NULL,
  effective_from DATE NOT NULL,
  effective_to DATE NULL,
  relationship_type ENUM('primary','matrix') NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_organization_reporting_lines_parent (employee_id),
  UNIQUE KEY ux_organization_reporting_lines_natural (employee_id,manager_id,effective_from,relationship_type),
  FOREIGN KEY (employee_id) REFERENCES employees(id),
  FOREIGN KEY (manager_id) REFERENCES employees(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS employee_mfa_enrollments (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NOT NULL,
  method ENUM('totp','webauthn') NOT NULL,
  credential_reference VARCHAR(191) NOT NULL,
  enrolled_at DATETIME NOT NULL,
  revoked_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_employee_mfa_enrollments_parent (employee_id),
  UNIQUE KEY ux_employee_mfa_enrollments_natural (employee_id,credential_reference),
  FOREIGN KEY (employee_id) REFERENCES employees(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;





CREATE TABLE IF NOT EXISTS candidate_resume_file_metadata (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  candidate_id BIGINT NOT NULL,
  object_key VARCHAR(191) NOT NULL,
  original_filename VARCHAR(255) NOT NULL,
  sha256 CHAR(64) NOT NULL,
  byte_count BIGINT UNSIGNED NOT NULL,
  scan_state ENUM('pending','clean','blocked') NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_candidate_resume_file_metadata_parent (candidate_id),
  UNIQUE KEY ux_candidate_resume_file_metadata_natural (candidate_id,sha256),
  FOREIGN KEY (candidate_id) REFERENCES candidates(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS recruitment_jd_match_weight_profiles (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  jd_id BIGINT NOT NULL,
  profile_name VARCHAR(120) NOT NULL,
  skill_weight DECIMAL(5,2) NOT NULL,
  experience_weight DECIMAL(5,2) NOT NULL,
  education_weight DECIMAL(5,2) NOT NULL,
  CHECK (skill_weight >= 0 AND experience_weight >= 0 AND education_weight >= 0 AND skill_weight + experience_weight + education_weight = 100),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_recruitment_jd_match_weight_profiles_parent (jd_id),
  UNIQUE KEY ux_recruitment_jd_match_weight_profiles_natural (jd_id,profile_name),
  FOREIGN KEY (jd_id) REFERENCES recruitment_job_descriptions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS interview_availability_slots (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  interview_id BIGINT NOT NULL,
  employee_id BIGINT NOT NULL,
  starts_at DATETIME NOT NULL,
  ends_at DATETIME NOT NULL,
  timezone_name VARCHAR(80) NOT NULL,
  response ENUM('proposed','accepted','declined') NOT NULL,
  CHECK (ends_at > starts_at),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_interview_availability_slots_parent (interview_id),
  UNIQUE KEY ux_interview_availability_slots_natural (interview_id,employee_id,starts_at),
  FOREIGN KEY (interview_id) REFERENCES interviews(id),
  FOREIGN KEY (employee_id) REFERENCES employees(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;





CREATE TABLE IF NOT EXISTS leave_entitlement_adjustment_requests (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NOT NULL,
  leave_category VARCHAR(80) NOT NULL,
  effective_date DATE NOT NULL,
  delta_days DECIMAL(7,2) NOT NULL CHECK (delta_days <> 0),
  reason VARCHAR(500) NOT NULL,
  status ENUM('pending','approved','rejected') NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_leave_entitlement_adjustment_requests_parent (employee_id),
  FOREIGN KEY (employee_id) REFERENCES employees(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS attendance_device_sync_checkpoints (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  device_id BIGINT NOT NULL,
  checkpoint_key VARCHAR(191) NOT NULL,
  last_sync_at DATETIME NULL,
  last_event_at DATETIME NULL,
  sync_state ENUM('pending','ok','error') NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_attendance_device_sync_checkpoints_parent (device_id),
  UNIQUE KEY ux_attendance_device_sync_checkpoints_natural (device_id,checkpoint_key),
  FOREIGN KEY (device_id) REFERENCES attendance_device_registry(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS shift_coverage_requirements (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  shift_id BIGINT NOT NULL,
  department_id BIGINT NOT NULL,
  effective_date DATE NOT NULL,
  minimum_staff SMALLINT UNSIGNED NOT NULL,
  maximum_staff SMALLINT UNSIGNED NULL,
  CHECK (maximum_staff IS NULL OR maximum_staff >= minimum_staff),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_shift_coverage_requirements_parent (shift_id),
  UNIQUE KEY ux_shift_coverage_requirements_natural (shift_id,department_id,effective_date),
  FOREIGN KEY (shift_id) REFERENCES shifts(id),
  FOREIGN KEY (department_id) REFERENCES departments(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS payroll_run_exchange_rate_snapshots (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  run_id BIGINT NOT NULL,
  base_currency CHAR(3) NOT NULL,
  quote_currency CHAR(3) NOT NULL,
  rate DECIMAL(20,10) NOT NULL CHECK (rate > 0),
  as_of_date DATE NOT NULL,
  source_label VARCHAR(160) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_payroll_run_exchange_rate_snapshots_parent (run_id),
  UNIQUE KEY ux_payroll_run_exchange_rate_snapshots_natural (run_id,base_currency,quote_currency),
  FOREIGN KEY (run_id) REFERENCES pay_runs_v2(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS tax_rule_set_revisions (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  created_by BIGINT NOT NULL,
  jurisdiction VARCHAR(80) NOT NULL,
  tax_year VARCHAR(16) NOT NULL,
  revision_number INT UNSIGNED NOT NULL,
  rules_json JSON NOT NULL,
  source_url VARCHAR(500) NOT NULL,
  effective_from DATE NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_tax_rule_set_revisions_parent (created_by),
  UNIQUE KEY ux_tax_rule_set_revisions_natural (jurisdiction,tax_year,revision_number),
  FOREIGN KEY (created_by) REFERENCES employees(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS expense_claim_line_items (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  expense_id BIGINT NOT NULL,
  line_number INT UNSIGNED NOT NULL,
  description VARCHAR(255) NOT NULL,
  amount DECIMAL(18,2) NOT NULL CHECK (amount >= 0),
  currency CHAR(3) NOT NULL,
  expense_date DATE NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_expense_claim_line_items_parent (expense_id),
  UNIQUE KEY ux_expense_claim_line_items_natural (expense_id,line_number),
  FOREIGN KEY (expense_id) REFERENCES expenses(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;




CREATE TABLE IF NOT EXISTS employee_pulse_question_bank (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  survey_id BIGINT NOT NULL,
  question_order SMALLINT UNSIGNED NOT NULL,
  prompt VARCHAR(500) NOT NULL,
  response_type ENUM('rating','choice','text') NOT NULL,
  options_json JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_employee_pulse_question_bank_parent (survey_id),
  UNIQUE KEY ux_employee_pulse_question_bank_natural (survey_id,question_order),
  FOREIGN KEY (survey_id) REFERENCES surveys(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS asset_warranty_contracts (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  asset_id BIGINT NOT NULL,
  provider_name VARCHAR(160) NOT NULL,
  contract_reference VARCHAR(100) NOT NULL,
  start_date DATE NOT NULL,
  expiry_date DATE NOT NULL,
  CHECK (expiry_date >= start_date),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_asset_warranty_contracts_parent (asset_id),
  UNIQUE KEY ux_asset_warranty_contracts_natural (asset_id,contract_reference),
  FOREIGN KEY (asset_id) REFERENCES assets(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;




CREATE TABLE IF NOT EXISTS employee_document_version_metadata (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  document_id BIGINT NOT NULL,
  version_number INT UNSIGNED NOT NULL,
  content_sha256 CHAR(64) NOT NULL,
  original_filename VARCHAR(255) NOT NULL,
  byte_count BIGINT UNSIGNED NOT NULL,
  encrypted_object_reference VARCHAR(191) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_employee_document_version_metadata_parent (document_id),
  UNIQUE KEY ux_employee_document_version_metadata_natural (document_id,version_number),
  FOREIGN KEY (document_id) REFERENCES documents(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS secure_document_access_grants (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  document_id BIGINT NOT NULL,
  grantee_id BIGINT NOT NULL,
  permission ENUM('read','download') NOT NULL,
  expires_at DATETIME NOT NULL,
  revoked_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_secure_document_access_grants_parent (document_id),
  UNIQUE KEY ux_secure_document_access_grants_natural (document_id,grantee_id,permission),
  FOREIGN KEY (document_id) REFERENCES document_vault(id),
  FOREIGN KEY (grantee_id) REFERENCES employees(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ai_knowledge_article_revisions (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  article_id BIGINT NOT NULL,
  revision_number INT UNSIGNED NOT NULL,
  content_sha256 CHAR(64) NOT NULL,
  published_at DATETIME NULL,
  approved_by BIGINT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_ai_knowledge_article_revisions_parent (article_id),
  UNIQUE KEY ux_ai_knowledge_article_revisions_natural (article_id,revision_number),
  FOREIGN KEY (article_id) REFERENCES ai_knowledge_articles(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ai_action_execution_receipts (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  proposal_id VARCHAR(48) NOT NULL,
  execution_key CHAR(64) NOT NULL,
  started_at DATETIME NOT NULL,
  finished_at DATETIME NULL,
  outcome ENUM('pending','succeeded','failed','cancelled') NOT NULL,
  error_code VARCHAR(80) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_ai_action_execution_receipts_parent (proposal_id),
  UNIQUE KEY ux_ai_action_execution_receipts_natural (execution_key),
  FOREIGN KEY (proposal_id) REFERENCES ai_action_proposals(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
