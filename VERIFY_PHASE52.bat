@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
 echo Usage: VERIFY_PHASE52.bat offline ^| build ^| mysql ^| browser ^| disposable-mysql ^| all
 echo Run offline and disposable-mysql in a CLEAN extracted copy with no server\.env.
 echo Run mysql and browser on a running local staging stack. No database reset.
 exit /b 2
)
python scripts\verify-phase52.py %*
exit /b %errorlevel%
