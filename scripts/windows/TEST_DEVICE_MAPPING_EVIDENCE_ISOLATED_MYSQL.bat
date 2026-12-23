@echo off
cd /d "%~dp0..\..\"
python scripts\test-device-mapping-evidence-disposable-mysql.py
exit /b %errorlevel%
