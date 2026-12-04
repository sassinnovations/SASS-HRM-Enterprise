from pathlib import Path
import importlib.util,tempfile
spec=importlib.util.spec_from_file_location('restore',Path(__file__).with_name('restore-existing-config.py'))
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
with tempfile.TemporaryDirectory() as tmp:
    src,dst,bad=[Path(tmp)/name for name in ('src','dst','bad')]
    for folder in (src,dst,bad): (folder/'server').mkdir(parents=True)
    shared='MYSQL_DATABASE=synthetic\nMYSQL_USER=qa\nMYSQL_PASSWORD=synthetic-test-only\n'
    (src/'.env').write_text(shared+'MYSQL_ROOT_PASSWORD=synthetic-root-test-only\n')
    (src/'server/.env').write_text(shared+'DB_ENGINE=mysql\nMYSQL_PORT=3307\nMYSQL_HOST=127.0.0.1\nJWT_SECRET='+'x'*48+'\nVAULT_FERNET_KEY=synthetic-preservation-test\n')
    mod.restore(src,dst)
    for path in ('.env','server/.env'): assert (src/path).read_bytes()==(dst/path).read_bytes()
    try: mod.restore(src,dst)
    except ValueError: pass
    else: raise AssertionError('Overwrite permitted')
    (src/'server/.env').write_text('MYSQL_PASSWORD=wrong\n')
    try: mod.restore(src,bad)
    except ValueError: pass
    else: raise AssertionError('Inconsistent source accepted')
    assert not (bad/'.env').exists() and not (bad/'server/.env').exists()
print('PASS: configuration preservation, mismatch rejection and no overwrite')
