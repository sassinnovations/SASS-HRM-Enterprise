@echo off
cd /d "%~dp0..\..\server"
if exist .env (
 echo Use a clean staging source copy without server\.env for isolated regression tests.
 exit /b 1
)
python payroll_documents_test.py
exit /b %errorlevel%
