"""Append AB only to the exact pinned AA controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleAB'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()



s=load('compare.js')
s=s.replace('const singles={',"const singles={sourceAB:['QAA','QAB'],linkAB:['QAA','QAB'],")
s=s.replace('Object.entries({sourceAA:',"Object.entries({sourceAB:'單手 · AA × AB 逐招',linkAB:'單手 · AA × AB 連招',sourceAA:")
s=s.replace('QAA:36','QAA:36,QAB:37').replace("QAA:'AA · 握柄與直立迴旋'","QAA:'AA · 握柄與直立迴旋',QAB:'AB · 蹬轉與承重'").replace("S.inertia=['linkAA'","S.inertia=['linkAB','linkAA'")
s=s.replace("'QAA'].includes(choice)","'QAA','QAB'].includes(choice)")
s=s.replace("(meta.revision===36&&meta.stage==='SQAA')","(meta.revision===36&&meta.stage==='SQAA')||(meta.revision===37&&meta.stage==='SQAB')")
s=s.replace('35,36].includes','35,36,37].includes')
s=s.replace("if(S.projectRevision===36){",'''if(S.projectRevision===37){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · AA → AB';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、移重踏步、承力制動':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 蹬地側傾、收展、落地卸力':S.role.includes('spin')?'迴旋斬 · 髖先行、腰帶肩、展臂收勢':'正反手握持 · 換握見連招';
   }else if(S.projectRevision===36){''')
assert all(t in s for t in ['QAB:37','SQAB','sourceAB:',"inertia=['linkAB'"])
prepare('compare.js',s)
s=load('versions.js').replace("'QZ','QAA']","'QZ','QAA','QAB']").replace("['QAA','單手 · AA 握柄與直立迴旋']","['QAA','單手 · AA 握柄與直立迴旋'],['QAB','單手 · AB 蹬轉與承重']").replace("==='QAA'?'linkAA':'linkQ'","==='QAA'?'linkAA':$('ver').value==='QAB'?'linkAB':'linkQ'")
assert 'linkAB' in s and s.count("'QAB'")>=4
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('AA_PLAYER,DATA','AA_PLAYER,AB_PLAYER,DATA')
    else:x=x.replace('AA_PLAYER =','AB_PLAYER = '+repr(pins)+'\nAA_PLAYER =')
    i=x.index('if file in AA_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in AB_PLAYER and digest(current.read_bytes()) == AB_PLAYER[file]:\n'+space+'    current=DATA/"SingleAB/before"/file\n'+space+'    require(digest(current.read_bytes())==AA_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
