@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\test-phase19-disposable-mysql.py
exit /b %errorlevel%
