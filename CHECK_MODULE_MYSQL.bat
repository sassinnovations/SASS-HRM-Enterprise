@echo off
setlocal
cd /d "%~dp0"
python server\module_mysql_provisioning.py %*
exit /b %errorlevel%
