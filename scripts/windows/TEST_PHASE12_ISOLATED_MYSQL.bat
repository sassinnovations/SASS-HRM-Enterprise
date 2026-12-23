@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\test-phase12-disposable-mysql.py
exit /b %errorlevel%
