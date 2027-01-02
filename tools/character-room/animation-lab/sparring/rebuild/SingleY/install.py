"""Append Y only to the exact pinned X controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleY'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()


s=load('compare.js')
s=s.replace('const singles={',"const singles={sourceY:['QX','QY'],linkY:['QX','QY'],").replace('Object.entries({sourceX:',"Object.entries({sourceY:'單手 · X × Y 逐招',linkY:'單手 · X × Y 連招',sourceX:")
s=s.replace('QX:33','QX:33,QY:34').replace("QX:'X · 刺擊與直劈'","QX:'X · 刺擊與直劈',QY:'Y · 輪斬與重心'").replace("S.inertia=['linkX'","S.inertia=['linkY','linkX'")
s=s.replace("if(['QW','QX'].includes(choice))","if(['QW','QX','QY'].includes(choice))")
s=s.replace("(meta.revision===33&&meta.stage==='SQX')","(meta.revision===33&&meta.stage==='SQX')||(meta.revision===34&&meta.stage==='SQY')")
s=s.replace('if(S.projectRevision===33)return referenceX','if([33,34].includes(S.projectRevision))return referenceX')
s=s.replace("if(S.projectRevision===33&&!S.flow)", "if(S.projectRevision===34&&!S.flow)$('change').textContent='X × Y · 檢查輪斬手腕、刺擊抽回與重心。切換連招可看完整入勢與收勢。';else if(S.projectRevision===33&&!S.flow)")
prepare('compare.js',s)
s=load('versions.js').replace("'QW','QX']","'QW','QX','QY']").replace("['QX','單手 · X 刺擊與直劈']","['QX','單手 · X 刺擊與直劈'],['QY','單手 · Y 輪斬與重心']").replace("==='QX'?'linkX':'linkQ'","==='QX'?'linkX':$('ver').value==='QY'?'linkY':'linkQ'")
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('X_PLAYER,DATA','X_PLAYER,Y_PLAYER,DATA')
    else:x=x.replace('X_PLAYER =','Y_PLAYER = '+repr(pins)+'\nX_PLAYER =')
    i=x.index('if file in X_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in Y_PLAYER and digest(current.read_bytes()) == Y_PLAYER[file]:\n'+space+'    current=DATA/"SingleY/before"/file\n'+space+'    require(digest(current.read_bytes())==X_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
