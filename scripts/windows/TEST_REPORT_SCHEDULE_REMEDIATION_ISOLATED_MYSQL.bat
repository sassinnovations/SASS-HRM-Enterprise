@echo off
cd /d "%~dp0..\..\"
python scripts\test-report-schedule-remediation-disposable-mysql.py
exit /b %errorlevel%
