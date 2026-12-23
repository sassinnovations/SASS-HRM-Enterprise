"""Run every current backend regression in isolated subprocesses and disposable SQLite databases.

Never reads or connects to a configured production database. Run from a clean
checkout/extraction. Exit nonzero on any failed or timed-out test.
"""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,json,os,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',type=Path,help='Optional JSON report (test names, exit codes and seconds)')
    args=parser.parse_args()
    if any((ROOT/p).exists() for p in ('.env','server/.env')):
        parser.error('Run tests from a clean extraction without production .env files.')
    if not 1<=args.workers<=12:parser.error('--workers must be between 1 and 12')
    files=sorted((ROOT/'server').glob('*_test.py'))
    if not files:parser.error('No backend regression scripts found')
    def run(path):
        start=time.monotonic()
        with TemporaryDirectory(prefix='sass-release-qa-') as tmp:
            env={k:v for k,v in os.environ.items() if not k.startswith(('MYSQL','SMTP_','OPENAI_','GEMINI_','GOOGLE_API_KEY','SASS_HRM_DISPOSABLE_MYSQL_TEST'))}
            env.update(DB_ENGINE='sqlite',SASS_HRM_TESTING='1',
                       JWT_SECRET='isolated-release-regression-test-only-0123456789abcdef',
                       DATABASE_PATH=str(Path(tmp)/'test.sqlite'),AI_COPILOT_GENERATION='0',
                       TEST_DB_ENGINE='sqlite',PYTHONUNBUFFERED='1')
            try:
                result=subprocess.run([sys.executable,str(path)],cwd=ROOT/'server',env=env,
                    stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=300)
                code,out=result.returncode,result.stdout
            except subprocess.TimeoutExpired as exc:
                code,out=124,(exc.stdout or b'')+b'\nTIMEOUT'
        return dict(name=path.name,code=code,seconds=round(time.monotonic()-start,1)),out
    rows=[]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(run,path) for path in files]):
            row,out=future.result();rows.append(row)
            print(('PASS' if not row['code'] else 'FAIL')+f" {row['name']} ({row['seconds']}s)",flush=True)
            if row['code']:print(out.decode(errors='replace'),flush=True)
    rows.sort(key=lambda row:row['name'])
    failed=sum(bool(row['code']) for row in rows)
    print(f'{len(rows)-failed}/{len(rows)} current backend scripts passed',flush=True)
    if args.output:args.output.write_text(json.dumps(rows,indent=2)+'\n')
    return int(bool(failed))

if __name__=='__main__':raise SystemExit(main())
