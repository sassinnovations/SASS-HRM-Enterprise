@echo off
setlocal
cd /d "%~dp0"
echo Offline verification only. This will not write to your live MySQL database.
python scripts\check-page-routing.py || exit /b 1
python scripts\check-feature-pages.py || exit /b 1
python scripts\audit_feature_links.py --check || exit /b 1
cd server || exit /b 1
python feature_records_test.py || exit /b 1
python feature_records_extended_test.py || exit /b 1
python feature_records_phase3_test.py || exit /b 1
python feature_records_phase4_test.py || exit /b 1
python feature_records_phase5_test.py || exit /b 1
python feature_records_phase6_test.py || exit /b 1
python feature_records_phase7_test.py || exit /b 1
python feature_records_phase8_test.py || exit /b 1
python phase9_workflow_test.py || exit /b 1
python phase10_workflow_test.py || exit /b 1
python phase11_workflow_test.py || exit /b 1
python phase13_policy_revision_test.py || exit /b 1
python phase14_policy_campaign_test.py || exit /b 1
python employee_services_v20_test.py || exit /b 1
python leave_management_test.py || exit /b 1
python training_unit_progress_test.py || exit /b 1
python feature_screen_integrations_test.py || exit /b 1
python consolidated_catalog_crud_test.py || exit /b 1
python mysql_connection_audit_test.py || exit /b 1
python mysql_schema_status_test.py || exit /b 1
python -m unittest module_mysql_provisioning_test enterprise_feature_data_test enterprise_workflow_data_test || exit /b 1
python database_feature_coverage.py --check || exit /b 1
echo PASS: selected offline integration checks. Live MySQL and full browser workflow tests remain required.
exit /b 0
