@echo off
setlocal
cd /d "%~dp0..\..\"
echo Runs seven workflow tests in a NEW disposable MySQL 8.4 Docker container.
echo Existing MySQL databases and volumes are not used.
python scripts\test-phase5-disposable-mysql.py
exit /b %errorlevel%
