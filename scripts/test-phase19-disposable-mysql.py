#!/usr/bin/env python3
"""Explicitly launch a NEW isolated MySQL 8.4 container for Phase 11 API, Phase 12 concurrency and Phase 13 policy tests plus Phase 14 campaign, Phase 15 workflow and Phase 16 personal preference tests.
No production configuration, bind mounts, or named data volumes are used.
Requires Docker and server Python requirements; removes only its own container.
"""
import os,secrets,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent

def run_test(script):
    if (ROOT/'server/.env').exists():
        print('BLOCKED: Use a clean extracted test copy without server/.env.',file=sys.stderr);return 2
    if not shutil.which('docker'):
        print('BLOCKED: Docker unavailable. Install/start Docker Desktop before running this test.',file=sys.stderr)
        return 2
    token=secrets.token_hex(6)
    name='sass-hrm-test-'+token
    database='sass_hrm_test_'+token
    password=secrets.token_hex(24)
    # Use environment variables, not passwords in command-line arguments.
    env=dict({k:v for k,v in os.environ.items() if k in {'PATH','HOME','USER','SYSTEMROOT','WINDIR','TEMP','TMP','LANG','LC_ALL','LD_LIBRARY_PATH','VIRTUAL_ENV','DOCKER_HOST','DOCKER_CONTEXT','DOCKER_CONFIG','DOCKER_TLS_VERIFY','DOCKER_CERT_PATH','USERPROFILE','APPDATA','LOCALAPPDATA'}},MYSQL_ROOT_PASSWORD=secrets.token_hex(24),MYSQL_DATABASE=database,MYSQL_USER='sass_test',MYSQL_PASSWORD=password)
    run=['docker','run','--detach','--name',name,'--publish','127.0.0.1::3306','--env','MYSQL_ROOT_PASSWORD','--env','MYSQL_DATABASE','--env','MYSQL_USER','--env','MYSQL_PASSWORD','mysql:8.4']
    result=subprocess.run(run,env=env,capture_output=True,text=True)
    if result.returncode:
        print('BLOCKED: Could not launch isolated MySQL 8.4 container.',file=sys.stderr)
        return 2
    cid=result.stdout.strip()
    if not cid: return 2
    try:
        port=subprocess.check_output(['docker','port',cid,'3306/tcp'],text=True).strip().splitlines()[0].rsplit(':',1)[-1]
        testenv=dict(env,MYSQL_HOST='127.0.0.1',MYSQL_PORT=port,SASS_HRM_DISPOSABLE_MYSQL_TEST='1',DB_ENGINE='mysql',SASS_HRM_TESTING='1')
        # Avoid SMTP/remote provider side effects during the isolated API run.
        for key in list(testenv):
            if key.startswith(('SMTP_','OPENAI_','ANTHROPIC_','MYSQLHOST','MYSQLPORT','MYSQLUSER','MYSQLPASSWORD','MYSQLDATABASE')): testenv.pop(key,None)
        try: import pymysql
        except ImportError:
            print('BLOCKED: Install server requirements (PyMySQL).',file=sys.stderr);return 2
        for attempt in range(90):
            try:
                conn=pymysql.connect(host='127.0.0.1',port=int(port),user='sass_test',password=password,database=database,connect_timeout=2)
                conn.close();break
            except pymysql.MySQLError: time.sleep(2)
        else:
            print('BLOCKED: isolated MySQL did not become ready.',file=sys.stderr);return 2
        print('Running',script,'in its own disposable MySQL database',flush=True)
        return subprocess.call([sys.executable,script],cwd=ROOT/'server',env=testenv)
    finally:
        subprocess.run(['docker','rm','--force','--volumes',cid],stdout=subprocess.DEVNULL,check=False)
def main():
    # Earlier policy scripts create overlapping synthetic account codes. Never share their database.
    for script in ('phase11_workflow_test.py','phase12_concurrency_probe.py','phase13_policy_revision_test.py','phase14_policy_campaign_test.py','phase15_workflow_test.py','phase16_preferences_test.py','phase17_session_revocation_test.py','phase18_login_review_test.py','phase19_reminder_delivery_test.py'):
        status=run_test(script)
        if status: return status
    return 0

if __name__=='__main__': raise SystemExit(main())
