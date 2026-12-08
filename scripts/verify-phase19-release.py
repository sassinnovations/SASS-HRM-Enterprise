"""Clean-copy release checks. No production DB, configuration, or external service access.
Run with --install-frontend to restore locked npm dependencies (internet required).
The automated gate never certifies complete browser/service/hardware operation.
"""
import argparse, datetime, json, os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install-frontend',action='store_true')
    args=parser.parse_args()
    if any((ROOT / p).exists() for p in ('server/.env','.env','web/.env','web/.env.local','web/.env.production','web/.env.production.local')):
        print('BLOCKED: extract a clean test copy without deployment .env files.');return 2
    dest=ROOT/'verification_phase19'/'release_gate';dest.mkdir(parents=True,exist_ok=True)
    env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','USER','SYSTEMROOT','WINDIR','TEMP','TMP','LANG','LC_ALL','LD_LIBRARY_PATH','VIRTUAL_ENV','USERPROFILE','APPDATA','LOCALAPPDATA','DOCKER_HOST','DOCKER_CONTEXT','DOCKER_CONFIG','DOCKER_TLS_VERIFY','DOCKER_CERT_PATH','COMSPEC','PATHEXT'}}
    report={'started_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':{},'manual_gates':['Authenticated browser read and write workflows for authorized synthetic roles','Live AI generation','SMTP recipient receipt','Physical fingerprint, iris and camera integrations','Review remaining foundation workflows and historical schema drift'],'production_certified':False}
    def record(name,state,detail,code=None):
        report['checks'][name]={'state':state,'detail':detail,'exit_code':code}
        (dest/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(f'{state}: {name}: {detail}',flush=True)
    def run(name,cmd,cwd=ROOT,timeout=1800,blocked_codes=()):
        with (dest/(name+'.log')).open('w',encoding='utf-8') as f:
            try:
                r=subprocess.run(cmd,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
            except (OSError,subprocess.TimeoutExpired) as exc:
                record(name,'BLOCKED',type(exc).__name__);return False
        state='PASS' if r.returncode==0 else 'BLOCKED' if r.returncode in blocked_codes else 'FAIL'
        record(name,state,'See '+name+'.log',r.returncode);return r.returncode==0
    run('backend_regressions',[sys.executable,str(ROOT/'scripts/run-phase19-regression.py')])
    if not shutil.which('docker'):
        record('isolated_mysql','BLOCKED','Docker executable unavailable')
    else:
        run('isolated_mysql',[sys.executable,str(ROOT/'scripts/test-phase19-disposable-mysql.py')],blocked_codes=(2,))
    npm=shutil.which('npm.cmd' if os.name=='nt' else 'npm')
    if not npm:
        record('frontend_build','BLOCKED','npm unavailable')
    else:
        # Windows .cmd needs cmd.exe. All arguments are fixed literals, not user input.
        prefix=[os.environ.get('COMSPEC','cmd.exe'),'/d','/c',npm] if os.name=='nt' else [npm]
        installed=(ROOT/'web/node_modules/vite/package.json').is_file()
        if args.install_frontend:
            installed=run('frontend_install',prefix+['ci','--no-audit','--no-fund'],ROOT/'web',timeout=600)
        if installed:
            run('frontend_build',prefix+['run','build'],ROOT/'web',timeout=600)
        else:
            record('frontend_build','BLOCKED','Locked npm dependencies not restored; use --install-frontend in a clean test copy')
    print('Production readiness remains unverified. Manual gates are listed in results.json.')
    states={item['state'] for item in report['checks'].values()}
    return 1 if 'FAIL' in states else 2 if 'BLOCKED' in states else 0

if __name__=='__main__':raise SystemExit(main())
