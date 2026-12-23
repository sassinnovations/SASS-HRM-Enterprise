@echo off
cd /d "%~dp0..\..\"
python scripts\test-recruitment-quality-disposable-mysql.py
exit /b %errorlevel%
