@echo off
cd /d "%~dp0..\..\"
python scripts\test-hris-import-disposable-mysql.py
exit /b %errorlevel%
