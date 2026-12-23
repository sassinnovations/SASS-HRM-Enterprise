@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\verify-phase18-release.py %*
exit /b %errorlevel%
