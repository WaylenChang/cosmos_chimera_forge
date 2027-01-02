"""Freeze review inputs, outputs, evidence and control history."""
from base_x import *
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
root=XDIR.parents[5]
room=XDIR.parent
files=[p for d in (XDIR,X) for p in d.iterdir() if p.is_file() and p.suffix not in ('.glb','.partial','.zip')]
files.extend(p for p in (X/'before').rglob('*') if p.is_file())
files.extend(pathq(s,b) for s in STEMS for b in 'WX')
files.extend([room/'compare.js',room/'versions.js',room/'G/check_g.py',root/'tools/acg-character/check_poles_handoff.py'])
assert not json.loads((X/'summary.json').read_bytes())['edges']['cross']
assert all(json.loads((X/(s+'.json')).read_bytes())['sha']==sha(pathq(s,'X')) for s in STEMS)
files.extend(W.glob('grasp*.npy'))
files.extend(HERE_W/p for p in ['base_w.py','build_w.py','refine_w.py'])
archive=X/'SingleX-verified.zip'
assert all(p.is_file() for p in files)
with ZipFile(archive,'x',ZIP_DEFLATED,compresslevel=1) as z:
    for p in files:z.write(p,p.relative_to(root))
with ZipFile(archive) as z:
    for p in files:assert hashlib.sha256(z.read(p.relative_to(root).as_posix())).hexdigest()==sha(p)
print(len(files),sha(archive))

