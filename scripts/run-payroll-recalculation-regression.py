import subprocess,os,sys,time,json,concurrent.futures,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent.parent; dest=root/'verification_payroll_recalculation_rerun'; logs=dest/'backend';logs.mkdir(parents=True,exist_ok=True)
if (root/'server/.env').exists():
 raise SystemExit('BLOCKED: use a clean extracted test copy without server/.env; do not run against your deployment.')
base={k:v for k,v in os.environ.items() if k in {'PATH','HOME','USER','SYSTEMROOT','WINDIR','TEMP','TMP','LANG','LC_ALL','LD_LIBRARY_PATH','VIRTUAL_ENV','USERPROFILE','APPDATA','LOCALAPPDATA'}}
base.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',JWT_SECRET='test-only-strong-secret-string-0123456789-abcdef',AI_COPILOT_GENERATION='0',PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1')
def run(p):
 t=time.monotonic()
 with tempfile.TemporaryDirectory() as d:
  env=dict(base,DATABASE_PATH=str(Path(d)/'test.sqlite'))
  with (logs/(p.stem+'.log')).open('w') as f:
   try: r=subprocess.run([sys.executable,p.name],cwd=root/'server',env=env,stdout=f,stderr=subprocess.STDOUT,timeout=120); code=r.returncode
   except subprocess.TimeoutExpired: code=124; f.write('\nTIMEOUT\n')
 return dict(test=p.name,exit_code=code,seconds=round(time.monotonic()-t,2))
tests=sorted(set((root/'server').glob('payroll_*test.py'))|set((root/'server').glob('compensation_*test.py')))
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 for f in concurrent.futures.as_completed([ex.submit(run,p) for p in tests]):
  x=f.result();results.append(x);print(len(results),x,flush=True); (dest/'backend_results.json').write_text(json.dumps(sorted(results,key=lambda x:x['test']),indent=2))

raise SystemExit(0 if len(results)==len(tests) and all(x['exit_code']==0 for x in results) else 1)
