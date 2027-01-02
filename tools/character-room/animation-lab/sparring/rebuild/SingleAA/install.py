"""Append AA only to the exact pinned Z controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleAA'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()


s=load('compare.js')
s=s.replace('const singles={',"const singles={sourceAA:['QZ','QAA'],linkAA:['QZ','QAA'],").replace('Object.entries({sourceZ:',"Object.entries({sourceAA:'單手 · Z × AA 逐招',linkAA:'單手 · Z × AA 連招',sourceZ:")
s=s.replace('QZ:35','QZ:35,QAA:36').replace("QZ:'Z · 換握與盾衝'","QZ:'Z · 換握與盾衝',QAA:'AA · 握柄與直立迴旋'").replace("S.inertia=['linkZ'","S.inertia=['linkAA','linkZ'")
s=s.replace("single?'_sq'+choice[1]","single?'_sq'+choice.slice(1)").replace("'QY','QZ'].includes(choice)","'QY','QZ','QAA'].includes(choice)")
s=s.replace("(meta.revision===35&&meta.stage==='SQZ')","(meta.revision===35&&meta.stage==='SQZ')||(meta.revision===36&&meta.stage==='SQAA')")
s=s.replace('[33,34,35].includes(S.projectRevision)','[33,34,35,36].includes(S.projectRevision)')
s=s.replace('v.row.revision===35&&','[35,36].includes(v.row.revision)&&').replace('S.projectRevision===35&&','[35,36].includes(S.projectRevision)&&')
# AA and Z have matching edge IDs, including the two different idle ports.
# The older control mapping is only for the previous Z comparison.
s=s.replace("if(S.projectRevision===35){"+chr(10)+"    const shield=",'''if(S.projectRevision===36){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · Z → AA';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、蹬地推進、承力回穩':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 起跳、直立迴旋、落地卸力':S.role.includes('spin')?'迴旋斬 · 旋轉中心與配重':'切換連招可看換握中的手指接觸。';
   }else if(S.projectRevision===35){
    const shield=''')
assert 'QAA:36' in s and 'SQAA' in s and '舞空迴旋斬' in s
prepare('compare.js',s)
s=load('versions.js').replace("'QY','QZ']","'QY','QZ','QAA']").replace("['QZ','單手 · Z 換握與盾衝']","['QZ','單手 · Z 換握與盾衝'],['QAA','單手 · AA 握柄與直立迴旋']").replace("==='QZ'?'linkZ':'linkQ'","==='QZ'?'linkZ':$('ver').value==='QAA'?'linkAA':'linkQ'")
s=s.replace("'_sq'+version[1]","'_sq'+version.slice(1)").replace("'SQ'+version[1]","'SQ'+version.slice(1)")
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('Z_PLAYER,DATA','Z_PLAYER,AA_PLAYER,DATA')
    else:x=x.replace('Z_PLAYER =','AA_PLAYER = '+repr(pins)+'\nZ_PLAYER =')
    i=x.index('if file in Z_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in AA_PLAYER and digest(current.read_bytes()) == AA_PLAYER[file]:\n'+space+'    current=DATA/"SingleAA/before"/file\n'+space+'    require(digest(current.read_bytes())==Z_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
