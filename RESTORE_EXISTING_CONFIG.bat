@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
 echo Usage: RESTORE_EXISTING_CONFIG.bat "C:\path\to\previous\SASS-HRM-Enterprise-main"
 echo Restores existing local credentials. Does not reset or create a MySQL volume.
 exit /b 1
)
python scripts\restore-existing-config.py "%~1"
exit /b %errorlevel%
