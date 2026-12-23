@echo off
cd /d "%~dp0..\..\"
python scripts\test-report-quality-disposable-mysql.py
exit /b %errorlevel%
