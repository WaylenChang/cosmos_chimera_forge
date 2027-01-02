"""Append AF only to the exact pinned AE controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleAF'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()



s=load('compare.js')
s=s.replace("const singles={","const singles={sourceAF:['QAD','QAF'],linkAF:['QAD','QAF'],sourceEAF:['QAE','QAF'],linkEAF:['QAE','QAF'],")
s=s.replace('Object.entries({sourceAE:',"Object.entries({sourceAF:'單手 · AD × AF 逐招',linkAF:'單手 · AD × AF 連招',sourceEAF:'單手 · AE × AF 逐招',linkEAF:'單手 · AE × AF 連招',sourceAE:")
s=s.replace('QAE:40','QAE:40,QAF:41').replace("QAE:'AE · 進動與全圈橫斬'","QAE:'AE · 進動與全圈橫斬',QAF:'AF · 動態平衡與原姿迴旋'").replace("S.inertia=['linkAE'","S.inertia=['linkAF','linkEAF','linkAE'")
s=s.replace("'QAE'].includes(choice)","'QAE','QAF'].includes(choice)")
s=s.replace("(meta.revision===40&&meta.stage==='SQAE')","(meta.revision===40&&meta.stage==='SQAE')||(meta.revision===41&&meta.stage==='SQAF')")
s=s.replace('35,36,37,38,39,40].includes','35,36,37,38,39,40,41].includes')
s=s.replace("S.projectRevision===40 && !S.flow","[40,41].includes(S.projectRevision) && !S.flow")
s=s.replace('if(S.projectRevision===40){','''if(S.projectRevision===41){
    $('trail').textContent=cutWindow()?'橫斬軌跡':c.event.surface==='shield'?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+(S.views[0].row.revision===40?' · AE → AF':' · AD → AF');
    if(!S.flow)$('change').textContent=S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 腰肩錯開、雙腿交替展收':c.level?'保留原姿高低 · 橫斬第 '+c.level.join('–')+' 幀 · 不含起收':'沿用 AD 招式';
   }else if(S.projectRevision===40){''')
assert all(t in s for t in ['QAF:41','SQAF','sourceAF:',"inertia=['linkAF'"])
prepare('compare.js',s)
s=load('versions.js').replace("'QAE']","'QAE','QAF']").replace("['QAE','單手 · AE 進動與全圈橫斬']","['QAE','單手 · AE 進動與全圈橫斬'],['QAF','單手 · AF 動態平衡與原姿迴旋']").replace("==='QAE'?'linkAE':'linkQ'","==='QAE'?'linkAE':$('ver').value==='QAF'?'linkAF':'linkQ'")
assert 'linkAF' in s and s.count("'QAF'")>=4
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('AE_PLAYER,DATA','AE_PLAYER,AF_PLAYER,DATA')
    else:x=x.replace('AE_PLAYER =','AF_PLAYER = '+repr(pins)+'\nAE_PLAYER =')
    i=x.index('if file in AE_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in AF_PLAYER and digest(current.read_bytes()) == AF_PLAYER[file]:\n'+space+'    current=DATA/"SingleAF/before"/file\n'+space+'    require(digest(current.read_bytes())==AE_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
