@echo off
cd /d "%~dp0..\..\"
python scripts\test-lifecycle-compliance-disposable-mysql.py
exit /b %errorlevel%
