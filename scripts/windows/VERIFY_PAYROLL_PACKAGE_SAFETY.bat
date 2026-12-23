@echo off
cd /d "%~dp0..\..\server"
if exist .env (
 echo Use a clean staging source copy without server\.env for isolated regression tests.
 exit /b 1
)
for %%T in (payroll_package_version_test.py payroll_documents_test.py payroll_workbench_controls_test.py payroll_esi_review_test.py payroll_delete_test.py) do (
 python %%T
 if errorlevel 1 exit /b 1
)
exit /b 0
