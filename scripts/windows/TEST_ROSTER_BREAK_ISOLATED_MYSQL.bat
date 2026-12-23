@echo off
cd /d "%~dp0..\..\"
python scripts\test-roster-break-disposable-mysql.py
exit /b %errorlevel%
