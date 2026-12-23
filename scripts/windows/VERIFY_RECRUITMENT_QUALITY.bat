@echo off
setlocal
cd /d "%~dp0..\..\"
if exist server\.env (
 echo BLOCKED: Use a clean extracted test copy without server\.env.
 exit /b 2
)
set SASS_HRM_DISPOSABLE_MYSQL_TEST=0
set PYTHONDONTWRITEBYTECODE=1
cd server
python recruitment_quality_controls_test.py
exit /b %errorlevel%
