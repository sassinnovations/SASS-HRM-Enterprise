#!/usr/bin/env python3
"""Explicitly launch a NEW isolated MySQL 8.4 container for phase 8 API tests.
No production configuration, bind mounts, or named data volumes are used.
Requires Docker and server Python requirements; removes only its own container.
"""
import os,secrets,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent

def main():
    if not shutil.which('docker'):
        print('BLOCKED: Docker unavailable. Install/start Docker Desktop before running this test.',file=sys.stderr)
        return 2
    token=secrets.token_hex(6)
    name='sass-hrm-test-'+token
    database='sass_hrm_test_'+token
    password=secrets.token_hex(24)
    # Use environment variables, not passwords in command-line arguments.
    env=dict(os.environ,MYSQL_ROOT_PASSWORD=secrets.token_hex(24),MYSQL_DATABASE=database,MYSQL_USER='sass_test',MYSQL_PASSWORD=password)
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
        import pymysql
        for attempt in range(90):
            try:
                conn=pymysql.connect(host='127.0.0.1',port=int(port),user='sass_test',password=password,database=database,connect_timeout=2)
                conn.close();break
            except pymysql.MySQLError: time.sleep(2)
        else:
            print('BLOCKED: isolated MySQL did not become ready.',file=sys.stderr);return 2
        return subprocess.call([sys.executable,'feature_records_phase8_test.py'],cwd=ROOT/'server',env=testenv)
    finally:
        subprocess.run(['docker','rm','--force','--volumes',cid],stdout=subprocess.DEVNULL,check=False)
if __name__=='__main__': raise SystemExit(main())
