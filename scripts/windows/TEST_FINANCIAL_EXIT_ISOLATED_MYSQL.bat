@echo off
cd /d "%~dp0..\..\"
python scripts\test-financial-exit-disposable-mysql.py
exit /b %errorlevel%
