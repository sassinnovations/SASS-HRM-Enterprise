@echo off
cd /d "%~dp0..\..\server"
python admin_signin_reporting_test.py
if errorlevel 1 exit /b 1
python admin_signin_pagination_test.py
if errorlevel 1 exit /b 1
python phase18_login_review_test.py
if errorlevel 1 exit /b 1
python security_center_v45_test.py
if errorlevel 1 exit /b 1
python phase17_session_revocation_test.py
if errorlevel 1 exit /b 1
python account_permanent_deletion_test.py
exit /b %errorlevel%
