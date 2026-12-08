@echo off
setlocal
cd /d "%~dp0"
echo ================================================================
echo SASS HRM - consolidated source and isolated regression audit
echo ================================================================
echo No existing MySQL database is modified by these checks.
set "PYTHON=python"
if exist "server\.venv\Scripts\python.exe" set "PYTHON=server\.venv\Scripts\python.exe"
"%PYTHON%" scripts\test-consolidation.py || goto FAILED
echo.
echo PASS: Source and isolated tests completed.
echo IMPORTANT: Live MySQL, Docker, and browser testing are separate.
echo Use CHECK_FULL_MYSQL_SCHEMA.bat for a READ-ONLY live DB check.
echo Run npm ci and npm run build inside web to verify the production bundle.
exit /b 0
:FAILED
echo.
echo FAILED: See the first error above. Do not reset your MySQL database.
exit /b 1
