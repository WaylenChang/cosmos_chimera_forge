"""Append W only to the exact pinned V controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleW'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()
s=load('compare.js')
s=s.replace('const singles={',"const singles={sourceW:['QV','QW'],linkW:['QV','QW'],").replace('Object.entries({sourceV:',"Object.entries({sourceW:'單手 · V × W 逐招',linkW:'單手 · V × W 連招',sourceV:")
s=s.replace('QV:31','QV:31,QW:32').replace("QV:'V · 單手近戰'","QV:'V · 原版',QW:'W · 支撐與換握'").replace("S.inertia=['linkV'","S.inertia=['linkW','linkV'")
s=s.replace(' const scene=new T.Scene(),lens='," if(choice==='QW')await installW(pack,row);\n const scene=new T.Scene(),lens=")
s=s.replace('function planFlow(){',(here/'runtime.js').read_text(encoding='utf8')+'\nfunction planFlow(){')
s=s.replace("if(S.single&&(flow.pending.length||repeatChain()))singleJoin(v,S.role,next);","if(S.single&&(flow.pending.length||repeatChain()))singleJoin(S.projectRevision===32?S.views[0]:v,S.role,next);")
s=s.replace('  const clip=clips[id],start=elapsed,origin=offset.clone();','  v.row.expand?.(id);\n  const clip=clips[id],start=elapsed,origin=offset.clone();')
s=s.replace('   const clip=clips[id],origin=flow.delta.clone()', '   v.row.expand?.(id);\n   const clip=clips[id],origin=flow.delta.clone()')
s=s.replace('function advanceReference(){','function advanceReference(){\n if(S.projectRevision===32)return referenceW(S.views[0],0,true);')
s=s.replace('function reference8(v,dt){','function reference8(v,dt){\n if(S.projectRevision===32)return referenceW(v,dt);')
s=s.replace("if(S.flow)showQueue();","if(S.flow)showQueue();\n   if(S.projectRevision===32&&!S.flow)$('change').textContent='V × W · 檢查指腹、腕肘與雙腳。切換「V × W 連招」可排入下一招。';")
prepare('compare.js',s)
s=load('versions.js').replace("'QU','QV']","'QU','QV','QW']").replace("['QV','單手 · V 連招與反擊']","['QV','單手 · V 連招與反擊'],['QW','單手 · W 支撐與換握']").replace("==='QV'?'linkV':'linkQ'","==='QV'?'linkV':$('ver').value==='QW'?'linkW':'linkQ'")
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('Q_PLAYER,DATA','Q_PLAYER,W_PLAYER,DATA')
    else:x=x.replace('Q_PLAYER =','W_PLAYER = '+repr(pins)+'\nQ_PLAYER =')
    i=x.index('if file in Q_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in W_PLAYER and digest(current.read_bytes()) == W_PLAYER[file]:\n'+space+'    current=DATA/"SingleW/before"/file\n'+space+'    require(digest(current.read_bytes())==Q_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
