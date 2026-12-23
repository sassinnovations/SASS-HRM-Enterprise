@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\verify-phase19-release.py %*
exit /b %errorlevel%
