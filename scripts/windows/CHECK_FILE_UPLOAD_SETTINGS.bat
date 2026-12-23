@echo off
setlocal
cd /d "%~dp0..\..\server"
echo Testing file uploads, import settings and encrypted-storage prerequisites.
echo These tests use a temporary SQLite database and a simulated scanner, not real employee records.
set "SASS_HRM_TESTING=1"
set "DB_ENGINE=sqlite"
set "JWT_SECRET=upload-regression-only-secret-for-local-tests-123456789"
if exist ".venv\Scripts\python.exe" (set "PY=.venv\Scripts\python.exe") else (set "PY=python")
for %%T in (upload_audit_regression file_upload_settings profile_photo_v44 biometric_attendance organization_setup data_quality_import candidate_library job_descriptions job_descriptions_million module_excel_center ai_copilot_v7 admin_settings_v34) do (
  "%PY%" %%T_test.py
  if errorlevel 1 exit /b 1
)
echo PASS: Upload and settings regression tests passed. Live Docker/MySQL/browser validation is still required.
endlocal
