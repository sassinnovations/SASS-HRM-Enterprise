"""Copy local deployment configuration from an existing installation, without changing credentials."""
from pathlib import Path
import argparse, importlib.util, os
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('config_check',Path(__file__).with_name('check-runtime-config.py'))
check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)

def restore(source:Path,destination:Path=ROOT):
    source=source.resolve();destination=destination.resolve()
    files=(Path('.env'),Path('server/.env'))
    if source==destination: raise ValueError('Select the previous installation folder, not the new one.')
    if not (destination/'server').is_dir(): raise ValueError('Destination is not an extracted HRM project.')
    if any((destination/p).exists() or (destination/p).is_symlink() for p in files): raise ValueError('Destination already contains configuration. No files overwritten.')
    check.verify(source)
    payloads=[(source/p).read_bytes() for p in files]
    created=[]
    try:
        for relative,data in zip(files,payloads):
            path=destination/relative
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            created.append(path)
            with os.fdopen(fd,'wb') as out: out.write(data)
        check.verify(destination)
    except BaseException:
        for path in created: path.unlink(missing_ok=True)
        raise
    print('PASS: existing configuration copied without changing passwords, keys or database volumes.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('source',type=Path,nargs='?',help='Previous extracted local SASS HRM folder')
    parser.add_argument('--interactive',action='store_true',help='Prompt for the previous installation directory')
    args=parser.parse_args()
    if args.interactive and args.source is None:
        try: value=input('Previous installation folder (blank to cancel): ').strip().strip(chr(34))
        except (EOFError,KeyboardInterrupt): raise SystemExit(2)
        if not value: raise SystemExit(2)
        args.source=Path(value)
    if args.source is None: parser.error('provide source or --interactive')
    try: restore(args.source)
    except (OSError,ValueError) as exc:
        # OSError may contain filesystem paths, never dump configuration values.
        print('FAIL:',str(exc));raise SystemExit(1)
