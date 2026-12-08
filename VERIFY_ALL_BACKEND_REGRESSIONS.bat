@echo off
setlocal
cd /d "%~dp0"
python scripts\run-backend-regression.py
exit /b %errorlevel%
