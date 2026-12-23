@echo off
cd /d "%~dp0..\..\"
docker compose -f docker-compose.full.yml exec -T api python generate_monthly_payroll.py %*
exit /b %errorlevel%
