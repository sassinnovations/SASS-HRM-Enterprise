"""Read-only verification for the SASS HRM — SASS INNOVATIONS ENTERPRISE MySQL schema.

Offline mode compares bundled installers, current table inventory, indexes, foreign keys,
and backend-owned declarations. Live mode additionally queries INFORMATION_SCHEMA;
no user/candidate/payroll records are read or changed.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from pathlib import Path

from mysql_backend import split_ddl
from schema_audit import compare, database_inventory, field, get_required_schema, source_coverage

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / 'server/mysql_schema.sql'
FRESH = ROOT / 'database/02_FRESH_INSTALL_ALL_IN_ONE.sql'
MANUAL = ROOT / 'database/01_application_schema.sql'
INVENTORY = ROOT / 'database/ALL_MYSQL_TABLES.csv'
ADD_ONLY = ROOT / 'database/09_MISSING_MODULE_TABLES_ADD_ONLY.sql'
EXTENSION_ADD_ONLY = ROOT / 'database/10_ADVANCED_HR_MODULES_ADD_ONLY.sql'
HIRING_STAGE_ADD_ONLY = ROOT / 'database/11_HIRING_STAGE_SETTINGS_ADD_ONLY.sql'
WORKFLOW_ADD_ONLY = ROOT / 'database/12_ADDITIONAL_WORKFLOW_TABLES_ADD_ONLY.sql'
OPERATIONAL_ADD_ONLY = ROOT / 'database/13_ADDITIONAL_OPERATIONAL_TABLES_ADD_ONLY.sql'
PLANNING_ADD_ONLY = ROOT / 'database/14_REVIEW_AND_PLANNING_TABLES_ADD_ONLY.sql'
CONTROL_ADD_ONLY = ROOT / 'database/15_ADDITIONAL_CONTROL_TABLES_ADD_ONLY.sql'
ASSET_ADD_ONLY = ROOT / 'database/16_ASSET_MANAGEMENT_PROFILES_INSPECTIONS_ADD_ONLY.sql'
QUALITY_IMPORT_ADD_ONLY = ROOT / 'database/17_HR_DATA_QUALITY_IMPORT_ADD_ONLY.sql'
EVIDENCE_ADD_ONLY = ROOT / 'database/18_ADDITIONAL_OPERATIONAL_EVIDENCE_ADD_ONLY.sql'
EXPENSES_ADD_ONLY = ROOT / 'database/19_EXPENSES_CLAIMS_SETTINGS_ADD_ONLY.sql'
JD_ADD_ONLY = ROOT / 'database/20_RECRUITMENT_JD_LIBRARY_ADD_ONLY.sql'
OPERATIONS_21_ADD_ONLY = ROOT / 'database/21_RECRUITMENT_HR_OPERATIONS_ADD_ONLY.sql'
VERIFICATION_22_ADD_ONLY = ROOT / 'database/22_DATABASE_VERIFICATION_HISTORY_ADD_ONLY.sql'
AI_COPILOT_23_ADD_ONLY = ROOT / 'database/23_AI_COPILOT_ADD_ONLY.sql'
VERIFICATION_22_TABLES = ('database_verification_runs', 'database_verification_findings', 'database_module_checks')
OPERATIONS_21_TABLES = ('recruitment_match_runs', 'recruitment_match_results', 'recruitment_match_review_notes', 'recruitment_jd_revision_markers', 'recruitment_jd_approval_requests', 'candidate_application_links', 'candidate_interview_schedule_changes', 'candidate_shortlist_decisions', 'employee_onboarding_task_assignments', 'attendance_location_exception_reviews', 'leave_request_approval_steps', 'payroll_preflight_validation_results', 'payroll_statutory_filing_receipts', 'expense_receipt_verification_cases', 'asset_stocktake_sessions', 'asset_stocktake_items', 'integration_import_batches', 'integration_import_row_errors')
JD_TABLES = ('jd_import_batches','recruitment_job_descriptions')
EXPENSE_TABLES = ('expense_policy_settings','expense_claim_details','expense_claim_events','expense_reimbursement_records')
EVIDENCE_TABLES = frozenset({'employee_exit_clearance_signoffs', 'employee_hr_case_consents', 'attendance_device_clock_drift_logs', 'leave_supporting_document_reviews', 'timesheet_approval_batches', 'payroll_offcycle_run_requests', 'recruitment_job_skill_requirements', 'recruitment_interview_scorecards', 'recruitment_offer_acceptance_events', 'recruitment_candidate_talent_tags', 'asset_custody_acknowledgements', 'asset_disposal_approvals', 'hr_data_quality_import_row_issues', 'hr_data_quality_import_approval_reviews'})
CONTROL_TABLES = frozenset({'attendance_device_maintenance_cases', 'leave_return_to_work_confirmations', 'attendance_exception_approval_steps', 'payroll_employee_payment_holds', 'payroll_retro_adjustment_requests', 'payroll_payslip_delivery_receipts', 'payroll_month_end_checkpoints', 'recruitment_screening_templates', 'recruitment_screening_responses', 'recruitment_candidate_document_checks', 'recruitment_stage_escalation_cases', 'compliance_evidence_register', 'privacy_data_correction_requests', 'integration_field_mapping_revisions', 'asset_maintenance_requests'})
PLANNING_TABLES = frozenset({'employee_delegation_assignments', 'workforce_headcount_plans', 'attendance_break_logs', 'attendance_shift_swap_requests', 'leave_encashment_requests', 'payroll_variance_review_cases', 'payroll_funding_approval_requests', 'payroll_recovery_schedules', 'candidate_application_source_records', 'recruitment_interview_panel_members', 'recruitment_offer_approval_steps', 'recruitment_candidate_contact_queue', 'employee_policy_version_acceptances', 'hr_ticket_escalation_records', 'integration_connector_health_results'})
OPERATIONAL_TABLES = frozenset({'employee_manager_assignments', 'attendance_roster_publications', 'attendance_remote_work_reviews', 'leave_blackout_periods', 'leave_balance_reconciliations', 'payroll_input_change_requests', 'payroll_cost_center_allocations', 'recruitment_requisition_requests', 'candidate_stage_sla_cases', 'candidate_reference_check_reviews', 'candidate_offer_document_reviews', 'asset_return_confirmations', 'compliance_control_attestations'})
WORKFLOW_TABLES = frozenset({'employee_position_assignments', 'attendance_overtime_requests', 'attendance_shift_change_requests', 'attendance_exception_reviews', 'leave_carryforward_events', 'payroll_component_catalog', 'payroll_employee_components', 'payroll_approval_signoffs', 'candidate_assessment_results', 'candidate_interview_feedback', 'candidate_offer_approvals', 'candidate_duplicate_review_cases', 'data_access_review_cases', 'integration_webhook_receipts', 'retention_hold_requests', 'employee_data_export_requests'})
EXTENSION_TABLES = frozenset({'attendance_device_registry', 'attendance_device_employee_links', 'leave_accrual_ledger', 'payroll_disbursement_batches', 'payroll_disbursement_items', 'payroll_statutory_obligations', 'candidate_consent_events', 'recruitment_job_approvals', 'integration_sync_runs', 'integration_sync_errors', 'data_retention_rules'})
LEGACY_TABLES = frozenset({
    'account_login_events', 'account_signup_requests', 'attendance_capture_events',
    'attendance_photo_evidence', 'attendance_device_nonces'
})
WORKSPACE_MIGRATION_TABLES = (
    'self_service_preferences', 'self_service_drafts', 'employee_calendar_preferences',
    'employee_inbox_reminders', 'employee_security_preferences', 'employee_security_checklist',
    'leave_coverage_warning_options', 'leave_coverage_manual_plans',
)
WORKSPACE_SETTINGS_TABLES = (
    'leave_coverage_personal_preferences', 'self_service_draft_organization',
    'employee_inbox_display_defaults', 'employee_calendar_categories',
    'personal_calendar_event_categories', 'employee_security_checklist_settings',
)
WORKSPACE_VIEW_TABLES = ('self_service_draft_views', 'employee_calendar_agenda_preferences')
SERVICE_VIEW_TABLES = ('employee_service_view_settings',)
DOCUMENT_ATTACHMENT_TABLES = ('document_attachments',)
TABLE_PATTERN = re.compile(r'^CREATE\s+TABLE\s+IF\s+NOT\s+EXISTS\s+`?(\w+)`?\s*\(', re.I)
INDEX_PATTERN = re.compile(r'^CREATE\s+(?:UNIQUE\s+)?INDEX\s+`?(\w+)`?\s+ON\s+`?(\w+)`?\s*\(', re.I)
INLINE_INDEX_PATTERN = re.compile(r'\b(?:UNIQUE\s+)?(?:KEY|INDEX)\s+`?([a-z_][a-z_0-9]*)`?\s*\(', re.I)
FK_PATTERN = re.compile(
    r'\bFOREIGN\s+KEY\s*\(\s*`?(\w+)`?\s*\)\s*'
    r'REFERENCES\s+`?(\w+)`?\s*\(\s*`?(\w+)`?\s*\)', re.I,
)


def sql_objects(contents: str):
    tables, indexes, relations, ordered = {}, set(), set(), []
    for sql in split_ddl(contents):
        match = TABLE_PATTERN.match(sql)
        if match:
            name = match.group(1).lower()
            if name in tables:
                raise ValueError(f'Duplicate declaration: {name}')
            tables[name] = sql
            ordered.append(name)
            for index in INLINE_INDEX_PATTERN.findall(sql):
                indexes.add((name, index.lower()))
            for column, parent, referenced in FK_PATTERN.findall(sql):
                relations.add((name, column.lower(), parent.lower(), referenced.lower()))
        else:
            match = INDEX_PATTERN.match(sql)
            if match:
                indexes.add((match.group(2).lower(), match.group(1).lower()))
    return tables, indexes, relations, ordered


from enterprise_feature_data import FEATURE_DATA_TABLES, RELEASE_32_TABLES, RELEASE_33_TABLES

def check_file_package():
    """Phase 62 canonical check after removing the specifically retired extensions."""
    schema = SCHEMA.read_text(encoding='utf-8')
    required = get_required_schema()
    if issues := source_coverage(required):
        raise ValueError('Backend schema coverage: ' + '; '.join(issues))
    if MANUAL.read_bytes() != SCHEMA.read_bytes():
        raise ValueError('Manual and backend schema differ')
    tables, indexes, foreign_keys, ordered = sql_objects(schema)
    fresh_tables, fresh_indexes, fresh_fks, fresh_order = sql_objects((ROOT/'database/02_FRESH_INSTALL_ALL_IN_ONE.sql').read_text())
    if (tables,indexes,foreign_keys,ordered)!=(fresh_tables,fresh_indexes,fresh_fks,fresh_order):
        raise ValueError('Fresh installer differs from canonical schema')
    for path in (ROOT/'database').glob('*.sql'):
        if path.name in ('00_new_database_only.sql','01_application_schema.sql','02_FRESH_INSTALL_ALL_IN_ONE.sql'):
            continue
        defs, _, relations, _ = sql_objects(path.read_text(encoding='utf-8'))
        if not set(defs)<=set(required):
            raise ValueError(f'Unexpected table in {path.name}')
        if any(parent not in required for _,_,parent,_ in relations):
            raise ValueError(f'Retired parent in {path.name}')
    visited=set()
    for name in ordered:
        for table,col,parent,parent_col in foreign_keys:
            if table != name: continue
            if parent not in required or col not in required[table] or parent_col not in required[parent]:
                raise ValueError(f'Invalid foreign key {table}.{col}')
            if parent != table and parent not in visited:
                raise ValueError(f'Parent declared after child {table}.{col}')
        visited.add(name)
    with INVENTORY.open(newline='',encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    by_name={r['Table']:r for r in rows}
    if len(rows)!=len(required) or set(by_name)!=set(required):
        raise ValueError('Inventory table mismatch')
    for name,cols in required.items():
        if set(c.strip() for c in by_name[name]['Required columns'].split(','))!=cols:
            raise ValueError(f'Inventory columns differ for {name}')
    print(f'PASS: {len(required)} tables, {sum(map(len,required.values()))} columns, {len(foreign_keys)} foreign keys; schema, fresh installer and inventory agree')
    return required,indexes,foreign_keys


def check_live(expected_database: str, required, indexes, relations):
    from mysql_backend import raw_mysql_connection
    connection = raw_mysql_connection()
    try:
        database, existing_tables, existing_columns = database_inventory(connection)
        if database.casefold() != expected_database.casefold():
            raise ValueError(f'Connected to {database!r}; expected {expected_database!r}; refusing to audit wrong database')
        missing_tables, missing_columns = compare(required, existing_tables, existing_columns)
        with connection.cursor() as cursor:
            cursor.execute('''SELECT TABLE_NAME AS object_name, INDEX_NAME AS index_name
                 FROM information_schema.statistics WHERE table_schema = DATABASE()''')
            existing_indexes = {(str(field(row, 'object_name')).lower(), str(field(row, 'index_name')).lower())
                                for row in cursor.fetchall()}
            cursor.execute('''SELECT TABLE_NAME AS object_name, COLUMN_NAME AS column_name,
                     REFERENCED_TABLE_NAME AS referenced_table, REFERENCED_COLUMN_NAME AS referenced_column
                FROM information_schema.key_column_usage
                WHERE table_schema = DATABASE() AND REFERENCED_TABLE_NAME IS NOT NULL''')
            existing_fks = {(str(field(row, 'object_name')).lower(), str(field(row, 'column_name')).lower(),
                             str(field(row, 'referenced_table')).lower(),
                             str(field(row, 'referenced_column')).lower()) for row in cursor.fetchall()}
        absent_indexes = sorted(indexes - existing_indexes)
        absent_fks = sorted(relations - existing_fks)
        print(f'Live database: {database}; tables found: {len(existing_tables)}')
        for label, values in [('MISSING TABLES', missing_tables),
                              ('MISSING COLUMNS', [f'{t}.{c}' for t,c in missing_columns]),
                              ('MISSING NAMED INDEXES', [f'{t}.{idx}' for t,idx in absent_indexes]),
                              ('MISSING FOREIGN KEYS', [f'{t}.{c} -> {parent}.{parent_col}' for t,c,parent,parent_col in absent_fks])]:
            if values:
                print(f'{label} ({len(values)}): ' + ', '.join(values[:25]) + (' …' if len(values) > 25 else ''))
        if any((missing_tables, missing_columns, absent_indexes, absent_fks)):
            print('FAIL: MySQL schema is incomplete. Back up and review an additive migration; never reset volumes.')
            return 2
        print('PASS: live MySQL includes every expected table, column, named index and FK relationship')
        return 0
    finally:
        connection.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description='Check every SASS HRM MySQL schema module (no writes)')
    parser.add_argument('--live', action='store_true', help='Also query information_schema in the running MySQL database')
    parser.add_argument('--file-only', action='store_true', help='Validate only the bundled schema files')
    parser.add_argument('--expected-database', default=(os.getenv('MYSQL_DATABASE') or os.getenv('MYSQLDATABASE') or 'sass_hrm'),
                        help='Expected selected MySQL database name (safety guard)')
    args = parser.parse_args(argv)
    if args.file_only and args.live:
        parser.error('--file-only and --live cannot be used together')
    try:
        required, indexes, relations = check_file_package()
        if args.live:
            return check_live(args.expected_database, required, indexes, relations)
        return 0
    except Exception as exc:
        # Never print connection strings, personal records or passwords.
        if isinstance(exc, ValueError):
            print('FAIL:', str(exc))
        else:
            print('FAIL:', type(exc).__name__, '(see local service logs; do not share credentials)')
        return 3


if __name__ == '__main__':
    sys.exit(main())
