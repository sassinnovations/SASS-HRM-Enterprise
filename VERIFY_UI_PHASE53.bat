@echo off
setlocal
cd /d "%~dp0"
python scripts\check-feature-pages.py || exit /b 1
python scripts\check-branding.py || exit /b 1
python scripts\check-unified-display-v53.py
exit /b %errorlevel%
