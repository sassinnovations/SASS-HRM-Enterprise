@echo off
setlocal
cd /d "%~dp0"
if not exist server\mysql_schema.sql cd /d "%~dp0..\.."
echo SASS HRM current release verification - clean test copy only.
python scripts\check-page-routing.py || exit /b 1
python scripts\check-feature-pages.py || exit /b 1
python scriptsudit_feature_links.py --check || exit /b 1
python scriptsun-release-regression.py || exit /b 1
echo PASS: current isolated backend regression checks.
exit /b 0
