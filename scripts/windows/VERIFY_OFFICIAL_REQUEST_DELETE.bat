@echo off
cd /d "%~dp0..\..\server"
python official_work_detail_delete_test.py || exit /b 1
