"""Independent verification gates. No deployment mutation or database resets."""
import argparse,csv,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'verification_phase52'
TESTS=('management_phase52_test.py','management_phase51_test.py','management_phase50_test.py','management_phase49_test.py','management_phase48_test.py','management_phase46_test.py','current_release_migrations_test.py','consolidated_catalog_crud_test.py','feature_consolidation_crud_test.py','organization_workspace_crud_test.py','mysql_connection_audit_test.py','device_mapping_evidence_test.py','shift_request_operations_test.py')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['offline','build','mysql','browser','disposable-mysql','all']);a=p.parse_args();OUT.mkdir(exist_ok=True);results={}
    def record(name,status,reason=''):
        results[name]={'status':status,'reason':reason};print(f'{status}: {name} {reason}',flush=True)
        (OUT/f'{a.mode}_results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    def run(name,cmd,cwd=ROOT,env=None,interactive=False):
        print('\nRunning '+name,flush=True)
        try:
            if interactive:r=subprocess.run(cmd,cwd=cwd,env=env)
            else:
                with (OUT/(name+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(cmd,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=900)
            record(name,'PASS' if r.returncode==0 else 'BLOCKED' if r.returncode==2 else 'FAIL',f'exit {r.returncode}');return r.returncode==0
        except (OSError,subprocess.TimeoutExpired) as e:record(name,'BLOCKED',type(e).__name__);return False
    modes={a.mode} if a.mode!='all' else {'offline','build','mysql','browser','disposable-mysql'}
    if 'offline' in modes:
        run('static_inventory',[sys.executable,'scripts/audit_feature_links.py','--check']);run('route_registry',[sys.executable,'scripts/check-feature-pages.py'])
        if (ROOT/'server/.env').exists():record('isolated_crud','BLOCKED','Use a clean extracted test copy without server/.env')
        else:
            safe={k:v for k,v in os.environ.items() if k in {'PATH','HOME','USER','SYSTEMROOT','WINDIR','TEMP','TMP','LANG','LC_ALL','LD_LIBRARY_PATH','VIRTUAL_ENV','USERPROFILE','APPDATA','LOCALAPPDATA'}}
            for t in TESTS:
                with tempfile.TemporaryDirectory() as tmp:
                    env=dict(safe,SASS_HRM_TESTING='1',DB_ENGINE='sqlite',DATABASE_PATH=str(Path(tmp)/'test.sqlite'),JWT_SECRET='phase47-synthetic-only-key-0123456789abcdef',AI_COPILOT_GENERATION='0',PYTHONDONTWRITEBYTECODE='1')
                    run(t.removesuffix('.py'),[sys.executable,t],ROOT/'server',env)
        record('full_module_crud_certification','NOT_CERTIFIED','Focused tests are not every module; see docs/PHASE52_CRUD_GAPS.csv')
    if 'build' in modes:
        npm=shutil.which('npm.cmd' if os.name=='nt' else 'npm')
        if not npm:record('production_build','BLOCKED','npm unavailable')
        else:
            def command(*args):return ['cmd.exe','/d','/c',npm,*args] if os.name=='nt' else [npm,*args]
            if run('npm_install',command('ci','--no-audit','--no-fund'),ROOT/'web'):
                if run('production_build',command('run','build'),ROOT/'web'):
                    dist=ROOT/'web/dist';record('build_artifacts','PASS' if (dist/'index.html').is_file() and any((dist/'assets').glob('*.js')) else 'FAIL')
            else:record('production_build','BLOCKED','Dependency install did not pass')
    if 'mysql' in modes:
        if not shutil.which('docker'):record('live_mysql','BLOCKED','Docker unavailable')
        else:run('live_mysql',['docker','compose','-f','docker-compose.full.yml','exec','-T','api','python','check_all_mysql_connections.py','--probe-tables'])
    if 'disposable-mysql' in modes:run('disposable_mysql_crud',[sys.executable,'scripts/test-management-phase52-disposable-mysql.py'])
    if 'browser' in modes:run('authenticated_browser',[sys.executable,'scripts/verify-authenticated-pages.py'],interactive=True)
    print('Report:',OUT/f'{a.mode}_results.json')
    return 0 if all(v['status']=='PASS' for v in results.values()) else 1
if __name__=='__main__':sys.exit(main())
