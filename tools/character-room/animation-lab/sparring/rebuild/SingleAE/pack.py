"""Freeze review inputs, outputs, evidence and control history."""
from base_ae import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import verify
verify()
AE_DIR=Path(__file__).resolve().parent
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
root=AE_DIR.parents[5]
room=AE_DIR.parent
files=[p for d in (AE_DIR,AE) for p in d.iterdir() if p.is_file() and p.suffix not in ('.glb','.partial','.zip')]
files.extend(p for p in (AE/'before').rglob('*') if p.is_file())
files.extend(pathq(s,b) for s in STEMS for b in ('AD','AE'))
files.extend([room/'compare.js',room/'versions.js',room/'G/check_g.py',root/'tools/acg-character/check_poles_handoff.py'])
assert not json.loads((AE/'summary.json').read_bytes())['edges']['cross']
assert all(json.loads((AE/(s+'.json')).read_bytes())['sha']==sha(pathq(s,'AE')) for s in STEMS)
files.append(room/'SingleAD/README.md')
files.extend([room/'poles_job.py',room/'SingleAC/README.md'])
files.extend(AE.glob('dual-*.glb'))
files.append(room.parent/'cdp.cjs')
files.extend((room/'SingleAC').glob('*.py'))
files.extend((room/'SingleAD').glob('*.py'))
files.extend((room/'SingleAA').glob('*.py'))
files.extend(AB.glob('grasp*.npy'))
files.extend((room/'SingleAB').glob('*.py'))
files.extend(AD/(s+'.json') for s in STEMS)
files.extend(AB/n for n in ('angles.npy','abduction.npy'))
files.extend((room/'SingleZ').glob('*.py'))
files.extend(Z/(s+'.json') for s in STEMS)
files.extend(pathq(s,'Y') for s in STEMS)
files.append(W/'angles.npy')
files.extend(YDIR/p for p in ['base_y.py','build_y.py','balance.py','force.py','axial.py'])
files.extend(p for p in (AE/'before').parent.glob('menu*/*') if p.is_file())
files.extend([OUT/'SingleQ/catalog.csv',OUT/'SingleQ/inputs.json'])
files.extend(XDIR/p for p in ['base_x.py','audit_x.py','dynamics.py','stroke.py','wrist.py'])
files.extend(W.glob('grasp*.npy'))
files.extend(HERE_W/p for p in ['base_w.py','build_w.py','refine_w.py'])
archive=AE/'SingleAE-verified.zip'
assert all(p.is_file() for p in files)
assert all('study' not in p.parts and p.suffix not in ('.mp4','.mp3','.wav') for p in files)
assert len(set(files))==len(files)
with ZipFile(archive,'x',ZIP_DEFLATED,compresslevel=1) as z:
    for p in files:z.write(p,p.relative_to(root))
with ZipFile(archive) as z:
    for p in files:assert hashlib.sha256(z.read(p.relative_to(root).as_posix())).hexdigest()==sha(p)
print(len(files),sha(archive))

