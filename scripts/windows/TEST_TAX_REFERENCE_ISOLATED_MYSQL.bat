@echo off
setlocal
cd /d "%~dp0..\..\"
python scripts\test-tax-reference-disposable-mysql.py
exit /b %errorlevel%
