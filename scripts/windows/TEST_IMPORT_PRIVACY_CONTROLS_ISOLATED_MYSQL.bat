@echo off
cd /d "%~dp0..\..\"
python scripts\test-import-privacy-controls-disposable-mysql.py
exit /b %errorlevel%
