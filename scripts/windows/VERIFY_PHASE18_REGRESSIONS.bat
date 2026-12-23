@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\run-phase18-regression.py
exit /b %errorlevel%
