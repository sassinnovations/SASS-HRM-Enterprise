@echo off
setlocal
cd /d "%~dp0"
if exist ".env" goto needs_clean
if exist "server\.env" goto needs_clean
if not exist "web\node_modules\.bin\vite.cmd" (
    echo Install frontend dependencies with npm ci in web first.
    exit /b 1
)
pushd web
call npm run build
if errorlevel 1 goto web_failed
node --test
if errorlevel 1 goto web_failed
popd
python scripts\check-feature-pages.py || exit /b 1
python scripts\check-clean-workspace-v43.py || exit /b 1
python scripts\check-unified-display-v53.py || exit /b 1
python scripts\check-interface-scale.py || exit /b 1
python scripts\check-phase54-browser.py || exit /b 1
echo SASS HRM interface checks passed.
exit /b 0
:web_failed
popd
exit /b 1
:needs_clean
echo Run in a separate clean extraction without .env files. Keep your deployment configuration intact.
exit /b 1
