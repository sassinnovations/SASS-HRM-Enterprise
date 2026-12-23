"""Offline checks for launch instructions and fresh Docker setup safety."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1]

def check():
    version=json.loads((ROOT/'web/package.json').read_text())['version']
    for name in ('START_HERE.bat','START_LOCAL_DEV.bat'):
        text=(ROOT/name).read_text()
        # Launchers may omit a numeric label; if one is shown, it must match API.
        labels=re.findall(r'(?im)^echo SASS HRM Enterprise v([\d.]+)',text)
        assert all(label==version for label in labels),name
    setup=(ROOT/'scripts/setup-real.ps1').read_text()
    assert setup.index("if ((Test-Path '.env')") < setup.index('docker volume ls') < setup.index('$mysqlPass=New-Secret')
    for volume in ('sass_hrm_real_sass_hrm_mysql_data','sass_hrm_mysql_data','COMPOSE_PROJECT_NAME'):
        assert volume in setup
    assert setup.index('An existing SASS HRM MySQL volume was found') < setup.index('Set-Content')
    assert 'RESTORE_EXISTING_CONFIG.bat' in setup and (ROOT/'RESTORE_EXISTING_CONFIG.bat').is_file()
    assert 'START_MYSQL.bat, then CREATE_ADMIN.bat' not in setup
    assert re.search(r'Next: START_DOCKER_FULL\.bat.*wait for readiness, then CREATE_ADMIN\.bat',setup)
    launcher=(ROOT/'SETUP_SASS_HRM.bat').read_text()
    assert launcher.index('set "rc=%errorlevel%"') < launcher.index('\npause') < launcher.index('exit /b %rc%')
    admin=(ROOT/'CREATE_ADMIN.bat').read_text()
    assert 'exec -T api python' in admin and '/api/ready' in admin
    assert 'This database already has employee records' in admin
    print('PASS: launch version labels, correct full-stack-before-first-admin order, existing-volume check before credential generation, setup failure exit-code contract')

if __name__=='__main__':check()
