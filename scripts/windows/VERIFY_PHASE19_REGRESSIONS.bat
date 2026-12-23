@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\run-phase19-regression.py
exit /b %errorlevel%
