@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\test-leave-signin-disposable-mysql.py
exit /b %errorlevel%
