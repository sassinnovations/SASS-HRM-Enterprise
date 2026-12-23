@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\run-payroll-recalculation-regression.py
exit /b %errorlevel%
