"""Append X only to the exact pinned W controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleX'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()

s=load('compare.js')
s=s.replace('const singles={',"const singles={sourceX:['QW','QX'],linkX:['QW','QX'],").replace('Object.entries({sourceW:',"Object.entries({sourceX:'單手 · W × X 逐招',linkX:'單手 · W × X 連招',sourceW:")
s=s.replace('QW:32','QW:32,QX:33').replace("QW:'W · 支撐與換握'","QW:'W · 支撐與換握',QX:'X · 刺擊與直劈'").replace("S.inertia=['linkW'","S.inertia=['linkX','linkW'")
s=s.replace("if(choice==='QW')await installW(pack,row);","if(['QW','QX'].includes(choice))await installW(pack,row);")
s=s.replace("meta.revision!==32||meta.stage!=='SQW'","!((meta.revision===32&&meta.stage==='SQW')||(meta.revision===33&&meta.stage==='SQX'))")
s=s.replace("if(S.projectRevision===32&&!S.flow)", "if(S.projectRevision===33&&!S.flow)$('change').textContent='W × X · 刺擊看刀尖送入與抽回，直劈看落刃平面。切換連招測試收勢。';else if(S.projectRevision===32&&!S.flow)")
s=s.replace('function planFlow(){',(here/'reference.js').read_text(encoding='utf8')+'\nfunction planFlow(){')
s=s.replace('function advanceReference(){','function advanceReference(){\n if(S.projectRevision===33)return referenceX(S.views[0],0,true);')
s=s.replace('function reference8(v,dt){','function reference8(v,dt){\n if(S.projectRevision===33)return referenceX(v,dt);')
prepare('compare.js',s)
s=load('versions.js').replace("'QV','QW']","'QV','QW','QX']").replace("['QW','單手 · W 支撐與換握']","['QW','單手 · W 支撐與換握'],['QX','單手 · X 刺擊與直劈']").replace("==='QW'?'linkW':'linkQ'","==='QW'?'linkW':$('ver').value==='QX'?'linkX':'linkQ'")
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('W_PLAYER,DATA','W_PLAYER,X_PLAYER,DATA')
    else:x=x.replace('W_PLAYER =','X_PLAYER = '+repr(pins)+'\nW_PLAYER =')
    i=x.index('if file in W_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in X_PLAYER and digest(current.read_bytes()) == X_PLAYER[file]:\n'+space+'    current=DATA/"SingleX/before"/file\n'+space+'    require(digest(current.read_bytes())==W_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
