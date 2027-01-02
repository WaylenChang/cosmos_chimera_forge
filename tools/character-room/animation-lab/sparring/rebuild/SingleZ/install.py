"""Append Z only to the exact pinned Y controls. Preserve earlier snapshots."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleZ'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    valid=[(before/n).read_bytes(),s.encode()]+[p.read_bytes() for p in d.glob('menu*/'+n)]
    assert target.read_bytes() in valid,n
    changes[target]=s.encode()


s=load('compare.js')
s=s.replace('const singles={',"const singles={sourceZ:['QY','QZ'],linkZ:['QY','QZ'],sourceXZ:['QX','QZ'],linkXZ:['QX','QZ'],").replace('Object.entries({sourceY:',"Object.entries({sourceZ:'單手 · Y × Z 逐招',linkZ:'單手 · Y × Z 連招',sourceXZ:'單手 · X × Z 逐招',linkXZ:'單手 · X × Z 連招',sourceY:")
s=s.replace('QY:34','QY:34,QZ:35').replace("QY:'Y · 輪斬與重心'","QY:'Y · 輪斬與重心',QZ:'Z · 換握與盾衝'").replace("S.inertia=['linkY'","S.inertia=['linkZ','linkXZ','linkY'")
s=s.replace("if(['QW','QX','QY'].includes(choice))","if(['QW','QX','QY','QZ'].includes(choice))")
s=s.replace("(meta.revision===34&&meta.stage==='SQY')","(meta.revision===34&&meta.stage==='SQY')||(meta.revision===35&&meta.stage==='SQZ')")
s=s.replace('[33,34].includes(S.projectRevision)','[33,34,35].includes(S.projectRevision)')
# Y contains no shield rush or explicit forward stance. Use a visibly
# labelled, unmodified control for those slots on the comparison side.
s=s.replace(' S.pair=views.length===2;', ''' if(choices[1]==='QZ'){
  const v=views[0],clips=v.row.clips;
  const fallback={idle_forward:'idle',adv_watch_forward:'adv_watch',atk_shield_charge_start:'guard',atk_shield_charge_loop:'run',atk_shield_charge_finish:'block'};
  for(const [id,base] of Object.entries(fallback)){
   if(!views[1].row.clips[id])continue;
   const clip=T.AnimationClip.findByName(v.pack.animations,base).clone();
   clip.name=id;v.pack.animations.push(clip);
   clips[id]={...clips[base],label:choices[0][1]+' 無此招 · 對照 '+clips[base].label,controlOnly:true};
  }
 }
 S.pair=views.length===2;''')
s=s.replace(' else for(const part of flow.parts.slice(1))segments.push([part.id,0,clips[part.id].frames-1]);',''' else if(S.projectRevision===35){
  if(!flow.combo)for(const item of flow.parts.slice(1)){
   const edge=item.clip;
   const key=edge.mode==='out'?'out_'+clips[edge.first].end:'in_'+clips[edge.last].start;
   if(!clips[key])throw Error('Control missing '+key);
   segments.push([key,0,clips[key].frames-1]);
  }
 }else for(const part of flow.parts.slice(1))segments.push([part.id,0,clips[part.id].frames-1]);''')
s=s.replace("if(current.end==='spin')append(findRole('atk_whirlwind_finish'));",'''if(current.end==='spin')append(findRole('atk_whirlwind_finish'));
   if(S.projectRevision===35&&['dual','dagger_wand_1h'].includes(v.row.stem)&&current.event.at)append('out_'+S.role);''')
s=s.replace("function endOf(v,tip,id){",'''function endOf(v,tip,id){
 if(v.row.revision===35&&(v.row.clips[id]?.event?.key||v.row.clips[id]?.working||'').includes('shield'))return new T.Vector3(0,0,.18);''')
s=s.replace("if(S.projectRevision===34&&!S.flow)",'''if(S.projectRevision===35){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · '+(shield?'Z · 持盾步法與撞擊':'Y → Z');
    if(!S.flow)$('change').textContent=shield?'左側為架防、奔跑或格擋對照，右側為重盾衝擊。':['dual','dagger_wand_1h'].includes(S.views[1].row.stem)?'收勢留在'+(c.hold==='F'?'正手':'反手')+'。切換連招可檢查下一招的換握時機。':'Z · 迴旋斬與承力';
   }else if(S.projectRevision===34&&!S.flow)''')
s=s.replace("  for(const id of routes[port][clips[r].start]){","""  const path=routes[port][clips[r].start];
  const landed=S.projectRevision===35&&flow.parts.at(-1).clip.mode==='out';
  for(const id of landed?path.slice(1):path){""")
s=s.replace("  }else for(const id of stages)append(id);","""  }else for(const id of stages){
   if(S.projectRevision===35&&clips[id].mode==='out'&&clips[id].first===clips[id].last)continue;
   append(id);
  }""")
s=s.replace("function repeatChain(){return $('repeat').classList.contains('on')&&flow.played.length>0}", """function repeatPhase(){return S.projectRevision===35&&!flow.played.length&&['atk_flurry_loop','atk_shield_charge_loop'].includes(S.role)}
function repeatChain(){return $('repeat').classList.contains('on')&&(flow.played.length>0||repeatPhase())}""").replace("repeatChain()?flow.played[0]:S.role","repeatChain()?flow.played[0]||S.role:S.role").replace("names.push('↻ '+shortName(flow.played[0]))","names.push('↻ '+shortName(flow.played[0]||S.role))")
assert 'QZ:35'   in s and 'controlOnly:true' in s and 'SQZ' in s
prepare('compare.js',s)
s=load('versions.js').replace("'QW','QX','QY']","'QW','QX','QY','QZ']").replace("['QY','單手 · Y 輪斬與重心']","['QY','單手 · Y 輪斬與重心'],['QZ','單手 · Z 換握與盾衝']").replace("==='QY'?'linkY':'linkQ'","==='QY'?'linkY':$('ver').value==='QZ'?'linkZ':'linkQ'")
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('Y_PLAYER,DATA','Y_PLAYER,Z_PLAYER,DATA')
    else:x=x.replace('Y_PLAYER =','Z_PLAYER = '+repr(pins)+'\nY_PLAYER =')
    i=x.index('if file in Y_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in Z_PLAYER and digest(current.read_bytes()) == Z_PLAYER[file]:\n'+space+'    current=DATA/"SingleZ/before"/file\n'+space+'    require(digest(current.read_bytes())==Y_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
