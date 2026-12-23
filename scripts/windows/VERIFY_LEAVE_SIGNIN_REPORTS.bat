@echo off
setlocal
cd /d "%~dp0..\..\server"
for %%F in (leave_signin_insights_test.py leave_management_test.py leave_categories_test.py leave_policy_controls_test.py admin_signin_reporting_test.py admin_signin_pagination_test.py phase18_login_review_test.py security_center_v45_test.py exports_v24_test.py mysql_sql_compat_test.py) do (
    python %%F
    if errorlevel 1 exit /b 1
)
exit /b 0
