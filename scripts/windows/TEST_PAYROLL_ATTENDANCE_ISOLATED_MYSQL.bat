@echo off
cd /d "%~dp0..\..\"
python scripts\test-payroll-attendance-disposable-mysql.py
exit /b %errorlevel%
