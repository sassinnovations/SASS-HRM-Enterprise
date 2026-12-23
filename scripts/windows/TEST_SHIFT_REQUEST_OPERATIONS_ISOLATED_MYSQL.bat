@echo off
cd /d "%~dp0..\..\"
python scripts\test-shift-request-operations-disposable-mysql.py
exit /b %errorlevel%
