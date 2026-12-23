@echo off
cd /d "%~dp0..\..\"
python scripts\test-management-phase46-disposable-mysql.py
exit /b %errorlevel%
