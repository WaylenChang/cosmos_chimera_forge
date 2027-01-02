"""Freeze review inputs, outputs, evidence and control history."""
from base_z import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import verify
verify()
ZDIR=Path(__file__).resolve().parent
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
root=ZDIR.parents[5]
room=ZDIR.parent
files=[p for d in (ZDIR,Z) for p in d.iterdir() if p.is_file() and p.suffix not in ('.glb','.partial','.zip')]
files.extend(p for p in (Z/'before').rglob('*') if p.is_file())
files.extend(pathq(s,b) for s in STEMS for b in 'YZ')
files.extend([room/'compare.js',room/'versions.js',room/'G/check_g.py',root/'tools/acg-character/check_poles_handoff.py'])
assert not json.loads((Z/'summary.json').read_bytes())['edges']['cross']
assert all(json.loads((Z/(s+'.json')).read_bytes())['sha']==sha(pathq(s,'Z')) for s in STEMS)
files.extend(YDIR/p for p in ['base_y.py','build_y.py','balance.py','force.py','axial.py'])
files.extend(p for p in (Z/'before').parent.glob('menu*/*') if p.is_file())
files.extend([OUT/'SingleQ/catalog.csv',OUT/'SingleQ/inputs.json'])
files.extend(XDIR/p for p in ['base_x.py','audit_x.py','dynamics.py','stroke.py','wrist.py'])
files.extend(W.glob('grasp*.npy'))
files.extend(HERE_W/p for p in ['base_w.py','build_w.py','refine_w.py'])
archive=Z/'SingleZ-verified.zip'
assert all(p.is_file() for p in files)
with ZipFile(archive,'x',ZIP_DEFLATED,compresslevel=1) as z:
    for p in files:z.write(p,p.relative_to(root))
with ZipFile(archive) as z:
    for p in files:assert hashlib.sha256(z.read(p.relative_to(root).as_posix())).hexdigest()==sha(p)
print(len(files),sha(archive))

