@echo off
setlocal
cd /d "%~dp0"
echo Phase 66 targeted feature cleanup. This does NOT reset the HRM database.
echo Stop the API and other writers, keep MySQL running, and verify a full backup first.
set /p DBNAME=Enter the exact existing MySQL database name: 
if not defined DBNAME exit /b 1
python scripts\cleanup-retired-features.py --expected-database "%DBNAME%"
if errorlevel 1 goto fail
echo.
echo Review the plan above and confirm it only contains the retired features.
set /p BACKUP=Absolute path to verified full MySQL .sql backup (without quotes): 
if not defined BACKUP exit /b 1
set /p CONFIRM=Type APPLY to permanently remove only the listed retired tables and settings: 
if not "%CONFIRM%"=="APPLY" exit /b 0
python scripts\cleanup-retired-features.py --expected-database "%DBNAME%" --apply --backup-file "%BACKUP%"
if errorlevel 1 goto fail
echo Targeted cleanup completed. Restart the Phase 66 app.
pause
exit /b 0
:fail
echo Cleanup stopped. Inspect the error and backup before restarting the application.
pause
exit /b 1
