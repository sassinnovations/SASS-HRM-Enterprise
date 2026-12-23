@echo off
cd /d "%~dp0..\..\"
python scripts\test-followup-reviews-disposable-mysql.py
exit /b %errorlevel%
