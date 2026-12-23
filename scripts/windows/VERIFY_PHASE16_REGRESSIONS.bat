@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\run-phase16-regression.py
exit /b %errorlevel%
