@echo off
cd /d "%~dp0..\..\"
python scripts\test-coverage-service-disposable-mysql.py
exit /b %errorlevel%
