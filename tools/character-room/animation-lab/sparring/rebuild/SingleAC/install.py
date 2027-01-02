"""Append AC only to the exact pinned AB controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleAC'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()



s=load('compare.js')
s=s.replace('const singles={',"const singles={sourceAC:['QAB','QAC'],linkAC:['QAB','QAC'],")
s=s.replace('Object.entries({sourceAB:',"Object.entries({sourceAC:'單手 · AB × AC 逐招',linkAC:'單手 · AB × AC 連招',sourceAB:")
s=s.replace('QAB:37','QAB:37,QAC:38').replace("QAB:'AB · 蹬轉與承重'","QAB:'AB · 蹬轉與承重',QAC:'AC · 原地起跳與一圈斬'").replace("S.inertia=['linkAB'","S.inertia=['linkAC','linkAB'")
s=s.replace("'QAB'].includes(choice)","'QAB','QAC'].includes(choice)")
s=s.replace("(meta.revision===37&&meta.stage==='SQAB')","(meta.revision===37&&meta.stage==='SQAB')||(meta.revision===38&&meta.stage==='SQAC')")
s=s.replace('35,36,37].includes','35,36,37,38].includes')
s=s.replace("if(S.projectRevision===37){",'''if(S.projectRevision===38){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · AB → AC';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、移重踏步、承力制動':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 原地蹬跳、連續環斬、低姿落地':S.role.includes('spin')?'迴旋斬 · 單次整圈、腰胯帶刃':'正反手握持 · 換握見連招';
   }else if(S.projectRevision===37){''')
assert all(t in s for t in ['QAC:38','SQAC','sourceAC:',"inertia=['linkAC'"])
prepare('compare.js',s)
s=load('versions.js').replace("'QAB']","'QAB','QAC']").replace("['QAB','單手 · AB 蹬轉與承重']","['QAB','單手 · AB 蹬轉與承重'],['QAC','單手 · AC 原地起跳與一圈斬']").replace("==='QAB'?'linkAB':'linkQ'","==='QAB'?'linkAB':$('ver').value==='QAC'?'linkAC':'linkQ'")
assert 'linkAC' in s and s.count("'QAC'")>=4
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('AB_PLAYER,DATA','AB_PLAYER,AC_PLAYER,DATA')
    else:x=x.replace('AB_PLAYER =','AC_PLAYER = '+repr(pins)+'\nAB_PLAYER =')
    i=x.index('if file in AB_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in AC_PLAYER and digest(current.read_bytes()) == AC_PLAYER[file]:\n'+space+'    current=DATA/"SingleAC/before"/file\n'+space+'    require(digest(current.read_bytes())==AB_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
