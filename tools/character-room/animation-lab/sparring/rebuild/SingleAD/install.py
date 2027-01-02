"""Append AD only to the exact pinned AC controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleAD'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()



s=load('compare.js')
s=s.replace('const singles={',"const singles={sourceAD:['QAC','QAD'],linkAD:['QAC','QAD'],")
s=s.replace('Object.entries({sourceAC:',"Object.entries({sourceAD:'單手 · AC × AD 逐招',linkAD:'單手 · AC × AD 連招',sourceAC:")
s=s.replace('QAC:38','QAC:38,QAD:39').replace("QAC:'AC · 原地起跳與一圈斬'","QAC:'AC · 原地起跳與一圈斬',QAD:'AD · 空中平衡與踏轉'").replace("S.inertia=['linkAC'","S.inertia=['linkAD','linkAC'")
s=s.replace("'QAC'].includes(choice)","'QAC','QAD'].includes(choice)")
s=s.replace("(meta.revision===38&&meta.stage==='SQAC')","(meta.revision===38&&meta.stage==='SQAC')||(meta.revision===39&&meta.stage==='SQAD')")
s=s.replace('35,36,37,38].includes','35,36,37,38,39].includes')
s=s.replace("if(S.projectRevision===38){",'''if(S.projectRevision===39){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · AC → AD';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、移重踏步、承力制動':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 蹬地展身、動態平衡、屈膝卸力':S.role.includes('spin')?'迴旋斬 · 足底承重、整圈帶刃':'正反手握持 · 換握見連招';
   }else if(S.projectRevision===38){''')
assert all(t in s for t in ['QAD:39','SQAD','sourceAD:',"inertia=['linkAD'"])
prepare('compare.js',s)
s=load('versions.js').replace("'QAC']","'QAC','QAD']").replace("['QAC','單手 · AC 原地起跳與一圈斬']","['QAC','單手 · AC 原地起跳與一圈斬'],['QAD','單手 · AD 空中平衡與踏轉']").replace("==='QAC'?'linkAC':'linkQ'","==='QAC'?'linkAC':$('ver').value==='QAD'?'linkAD':'linkQ'")
assert 'linkAD' in s and s.count("'QAD'")>=4
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('AC_PLAYER,DATA','AC_PLAYER,AD_PLAYER,DATA')
    else:x=x.replace('AC_PLAYER =','AD_PLAYER = '+repr(pins)+'\nAC_PLAYER =')
    i=x.index('if file in AC_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in AD_PLAYER and digest(current.read_bytes()) == AD_PLAYER[file]:\n'+space+'    current=DATA/"SingleAD/before"/file\n'+space+'    require(digest(current.read_bytes())==AC_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
