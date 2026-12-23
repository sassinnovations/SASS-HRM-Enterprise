@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\test-phase14-disposable-mysql.py
exit /b %errorlevel%
