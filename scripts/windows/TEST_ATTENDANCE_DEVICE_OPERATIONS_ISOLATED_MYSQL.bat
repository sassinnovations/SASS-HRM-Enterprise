@echo off
cd /d "%~dp0..\..\"
python scripts\test-attendance-device-operations-disposable-mysql.py
exit /b %errorlevel%
