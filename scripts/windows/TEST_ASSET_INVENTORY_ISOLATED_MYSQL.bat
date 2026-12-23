@echo off
cd /d "%~dp0..\..\"
python scripts\test-asset-inventory-disposable-mysql.py
exit /b %errorlevel%
