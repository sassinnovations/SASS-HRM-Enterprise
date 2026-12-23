@echo off
setlocal
cd /d "%~dp0"
:menu
cls
echo ==========================================
echo SASS HRM ENTERPRISE - OPERATIONS CENTER
echo ==========================================
echo 1. Start full Docker application
echo 2. New installation setup (empty database only)
echo 3. Back up MySQL
echo 4. Restore existing configuration
echo 5. Create administrator (if needed)
echo 6. Read-only MySQL table checks
echo 7. Offline backend regression tests (clean copy)
echo 8. Frontend production build verification
echo 9. Open specialist tools directory
echo 0. Exit
choice /c 1234567890 /n /m "Select: "
if errorlevel 255 exit /b 1
if errorlevel 10 exit /b 0
if errorlevel 9 goto tools
if errorlevel 8 goto frontend
if errorlevel 7 goto regression
if errorlevel 6 goto mysqlcheck
if errorlevel 5 goto admin
if errorlevel 4 goto restore
if errorlevel 3 goto backup
if errorlevel 2 goto setup
if errorlevel 1 goto start
exit /b 1
:start
call "%~dp0START_DOCKER_FULL.bat"
goto result
:setup
echo Only use for a new installation. Existing deployments must restore their configuration.
choice /c YN /n /m "Continue with new installation? "
if errorlevel 2 goto menu
if not errorlevel 1 goto menu
call "%~dp0SETUP_SASS_HRM.bat"
goto result
:backup
call "%~dp0BACKUP_MYSQL.bat"
goto result
:restore
python "%~dp0scripts\restore-existing-config.py" --interactive
goto result
:admin
call "%~dp0CREATE_ADMIN.bat"
goto result
:mysqlcheck
call "%~dp0CHECK_ALL_DATABASE_CONNECTIONS.bat"
if errorlevel 1 goto result
call "%~dp0CHECK_MODULE_MYSQL.bat" --live
goto result
:regression
call "%~dp0VERIFY_ALL_BACKEND_REGRESSIONS.bat"
goto result
:frontend
call "%~dp0VERIFY_FRONTEND_BUILD.bat"
goto result
:tools
start "" explorer.exe "%~dp0scripts\windows"
goto result
:result
echo.
echo Last command exit code: %errorlevel%
pause
goto menu
