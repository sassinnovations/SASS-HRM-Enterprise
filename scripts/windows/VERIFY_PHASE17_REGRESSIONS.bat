@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\run-phase17-regression.py
exit /b %errorlevel%
