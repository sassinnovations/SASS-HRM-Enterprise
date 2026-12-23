@echo off
cd /d "%~dp0..\..\"
python scripts\test-operational-evidence-disposable-mysql.py
exit /b %errorlevel%
