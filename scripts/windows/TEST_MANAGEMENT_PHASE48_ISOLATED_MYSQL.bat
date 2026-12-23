@echo off
cd /d "%~dp0..\..\"
python scripts\test-management-phase48-disposable-mysql.py
exit /b %errorlevel%
