"""Compose the local Review31 viewer from the preserved Review30 stage."""
import hashlib
import json
from pathlib import Path
import sys
import shutil

dest = Path(sys.argv[1]).resolve()
src = dest.parent / 'review30'
room = Path(__file__).resolve().parents[1] / 'character-room'
if dest.name != 'review31':
    raise ValueError(dest)
dest.mkdir(exist_ok=True)
if not (dest/'stage.json').exists():
    (dest/'stage.json').write_text('{"port":18361}', encoding='utf8')
port=int(json.loads((dest/'stage.json').read_bytes())['port'])
for name, digest in json.loads((src/'served.json').read_bytes()).items():
    path = src / name.replace('-astra_fit','')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    if path.suffix=='.glb' and not (dest/path.name).exists():
        shutil.copyfile(path,dest/path.name)
    if path.suffix=='.glb' and (dest/path.name).read_bytes()!=path.read_bytes():
        raise ValueError(path.name)
s=(src/'studio.js').read_text(encoding='utf8')
def patch(a,b):
    global s
    if s.count(a)!=1:
        raise ValueError(a)
    s=s.replace(a,b)
patch('function chain27(', (room/'openings31.js').read_text(encoding='utf8')+'\nfunction chain27(')
patch(' function hide(m){',' openings31(meshes,role,cleanup);\n pendants31(meshes,role,updates,cleanup);\n function hide(m){')
patch('const count=14,cloth=chain27(length,count)',"""const rear=/^(Webbing|Tie)/.test(n);
  const count=14,cloth=rear?webbing31(length,count):chain27(length,count)""")
patch('cloth.step(origin,dir,dt,s.front?front:null);',"""cloth.step(origin,dir,dt,rear?new V(.55*Math.sign(root.x),0,-1).transformDirection(s.frame):s.front?front:null);""")
patch('roen?y>.63&&y<1.005:yeh?y>(asset.outfit.get(\'bottoms\')===\'alternate\'?.723:.758)', 'roen?y>.789&&y<1.005:yeh?y>.898')
patch('x<(roen?.348:yeh?.301:.29)','x<(roen?.225:yeh?.206:.29)')
patch('髮流與配戴 30','束帶與衣口 31')
(dest/'studio.js').write_text(s,encoding='utf8')
runner=(room/'check31.cjs').read_text(encoding='utf8').replace('18361',str(port))
(dest/'verify.cjs').write_text(runner,encoding='utf8')
shutil.copyfile(room/'probe31.js',dest/'probe31.js')
