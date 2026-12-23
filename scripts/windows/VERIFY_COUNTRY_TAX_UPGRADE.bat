@echo off
setlocal
cd /d "%~dp0..\..\server"
for %%F in (country_tax_calculator_test.py tax_reference_history_test.py mysql_sql_compat_test.py mysql_connection_audit_test.py mysql_schema_status_test.py full_mysql_schema_test.py) do (
 python %%F
 if errorlevel 1 exit /b 1
)
exit /b 0
