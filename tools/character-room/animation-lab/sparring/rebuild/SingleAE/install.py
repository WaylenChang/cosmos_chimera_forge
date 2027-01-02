"""Append AE only to the exact pinned AD controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleAE'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()



s=load('compare.js')
s=s.replace('const singles={',"const singles={sourceAE:['QAD','QAE'],linkAE:['QAD','QAE'],")
s=s.replace('Object.entries({sourceAD:',"Object.entries({sourceAE:'單手 · AD × AE 逐招',linkAE:'單手 · AD × AE 連招',sourceAD:")
s=s.replace('QAD:39','QAD:39,QAE:40').replace("QAD:'AD · 空中平衡與踏轉'","QAD:'AD · 空中平衡與踏轉',QAE:'AE · 進動與全圈橫斬'").replace("S.inertia=['linkAD'","S.inertia=['linkAE','linkAD'")
s=s.replace("'QAD'].includes(choice)","'QAD','QAE'].includes(choice)")
s=s.replace("(meta.revision===39&&meta.stage==='SQAD')","(meta.revision===39&&meta.stage==='SQAD')||(meta.revision===40&&meta.stage==='SQAE')")
s=s.replace('35,36,37,38,39].includes','35,36,37,38,39,40].includes')
s=s.replace("if(S.projectRevision===39){",'''if(S.projectRevision===40){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · AD → AE';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、移重踏步、承力制動':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 軸心進動、展收換側、屈膝卸力':S.role.includes('spin')?'橫斬第 '+(c.event.tick-20)+'–'+(c.event.tick+48)+' 幀 · 不含起收':'正反手握持 · 換握見連招';
   }else if(S.projectRevision===39){''')
assert all(t in s for t in ['QAE:40','SQAE','sourceAE:',"inertia=['linkAE'"])
s=s.replace('function swordTrace(v){','''// The optional paired trace uses the AE attack window on both versions.
// Keep playing the entire action so its entry and recovery stay visible.
function cutWindow(){
 return params.get('cut')==='1' && S.projectRevision===40 && !S.flow && S.views.at(-1).c.level;
}
function cutTrace(v,window){
 const [first,last]=window;
 const clip=v.action.getClip();
 const blades=v.root.children.filter(o=>o.name.startsWith('Tool')&&!o.name.includes('shield'));
 const probes=blades.map(o=>{
  const sample=k=>clip.tracks.find(x=>x.name===o.name+'.'+k).createInterpolant();
  const pos=sample('position'),rot=sample('quaternion'),length=o.geometry.boundingBox.max.y;
  return t=>new T.Vector3(0,length,0).applyQuaternion(new T.Quaternion().fromArray(rot.evaluate(t)))
     .add(new T.Vector3().fromArray(pos.evaluate(t)));
 });
 const points=[];
 for(let j=2*first;j<2*last;j++)for(const probe of probes)points.push(probe(j/240),probe((j+1)/240));
 const line=new T.LineSegments(new T.BufferGeometry().setFromPoints(points),
  new T.LineBasicMaterial({color:v===S.views[0]?0xffc47c:0x68f9d8,transparent:true,opacity:.95,depthWrite:false}));
 line.userData.cut={first,stride:2*probes.length};
 v.scene.add(line);
 return line;
}
function swordTrace(v){
 const window=cutWindow();
 if(window)return cutTrace(v,window);''')
s=s.replace('   path.setDrawRange(0,1+Math.floor((path.attributes.position.count-1)*clipTime/clipLength));','''   const cut=v.trace.userData.cut;
   if(cut)path.setDrawRange(0,Math.min(path.attributes.position.count,cut.stride*Math.max(0,Math.floor(clipTime*240+.0001)-2*cut.first)));
   else path.setDrawRange(0,1+Math.floor((path.attributes.position.count-1)*clipTime/clipLength));''')
s=s.replace("    $('source').textContent=c.id+' · AD → AE';","    if(cutWindow())$('trail').textContent='橫斬軌跡';\n    $('source').textContent=c.id+' · AD → AE';")
prepare('compare.js',s)
s=load('versions.js').replace("'QAD']","'QAD','QAE']").replace("['QAD','單手 · AD 空中平衡與踏轉']","['QAD','單手 · AD 空中平衡與踏轉'],['QAE','單手 · AE 進動與全圈橫斬']").replace("==='QAD'?'linkAD':'linkQ'","==='QAD'?'linkAD':$('ver').value==='QAE'?'linkAE':'linkQ'")
assert 'linkAE' in s and s.count("'QAE'")>=4
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('AD_PLAYER,DATA','AD_PLAYER,AE_PLAYER,DATA')
    else:x=x.replace('AD_PLAYER =','AE_PLAYER = '+repr(pins)+'\nAD_PLAYER =')
    i=x.index('if file in AD_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in AE_PLAYER and digest(current.read_bytes()) == AE_PLAYER[file]:\n'+space+'    current=DATA/"SingleAE/before"/file\n'+space+'    require(digest(current.read_bytes())==AD_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
