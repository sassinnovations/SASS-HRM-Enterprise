@echo off
cd /d "%~dp0..\..\"
python scripts\test-governance-controls-disposable-mysql.py
exit /b %errorlevel%
