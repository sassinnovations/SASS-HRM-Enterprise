@echo off
cd /d "%~dp0server"
python generate_monthly_payroll.py %*
exit /b %errorlevel%
