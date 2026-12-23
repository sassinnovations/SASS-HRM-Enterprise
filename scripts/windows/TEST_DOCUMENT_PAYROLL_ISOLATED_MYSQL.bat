@echo off
cd /d "%~dp0..\..\"
python scripts\test-document-payroll-disposable-mysql.py
exit /b %errorlevel%
