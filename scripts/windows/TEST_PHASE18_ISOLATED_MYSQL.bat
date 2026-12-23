@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\test-phase18-disposable-mysql.py
exit /b %errorlevel%
