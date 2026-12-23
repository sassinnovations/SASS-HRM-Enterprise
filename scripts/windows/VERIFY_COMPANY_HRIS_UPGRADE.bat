@echo off
setlocal
cd /d "%~dp0..\..\"
python CHECK_COMPANY_HRIS_SETUP.py
if errorlevel 1 exit /b 1
cd server
for %%F in (hris_import_management_test.py hris_import_safety_upgrade_test.py data_quality_import_test.py data_quality_import_schema_test.py organization_setup_test.py organization_settings_v26_test.py data_quality_v38_test.py mysql_sql_compat_test.py) do (
 python %%F
 if errorlevel 1 exit /b 1
)
exit /b 0
