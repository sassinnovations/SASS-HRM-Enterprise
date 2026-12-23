@echo off
setlocal
cd /d "%~dp0..\..\"
echo Runs six workflow tests in a NEW disposable MySQL 8.4 Docker container.
echo Existing MySQL databases and volumes are not used.
python scripts\test-phase4-disposable-mysql.py
exit /b %errorlevel%
