@echo off
cd /d "%~dp0..\..\"
python scripts\test-career-privacy-disposable-mysql.py
exit /b %errorlevel%
