@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup-real.ps1"
set "rc=%errorlevel%"
if not "%rc%"=="0" echo Setup did not complete. Review the message above; do not reset the existing database.
pause
exit /b %rc%
