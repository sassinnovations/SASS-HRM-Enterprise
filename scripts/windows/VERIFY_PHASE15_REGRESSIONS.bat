@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\run-phase15-regression.py
exit /b %errorlevel%
