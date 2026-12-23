@echo off
cd /d "%~dp0..\..\"
python scripts\test-attendance-evidence-disposable-mysql.py
exit /b %errorlevel%
