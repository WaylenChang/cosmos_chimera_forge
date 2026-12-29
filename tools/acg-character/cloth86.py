"""Build an isolated derivative of the verified Swing 85 room."""
import json
import shutil
from hashlib import sha256
from pathlib import Path
from stage_strap76 import BASE, ROLES

here = Path(__file__).parent
src, dst = BASE / 'rain82swing85', BASE / 'rain82cloth86'
pins = json.loads((src / 'test150624/served.json').read_bytes())
if pins['studio.js'] != '39ec608155e4842fe654b4df7c89879d807b5ccdceaef98e35f90a459e256918':
    raise ValueError('Wrong Swing 85')
for key, digest in pins.items():
    if sha256((src / key.replace('-astra_fit','')).read_bytes()).hexdigest() != digest:
        raise ValueError(key)
dst.mkdir(exist_ok=True)
for role in ROLES:
    f = role + '.glb'
    if not (dst/f).exists():
        shutil.copyfile(src/f,dst/f)
    if (src/f).read_bytes() != (dst/f).read_bytes():
        raise ValueError(f)
s = (src/'studio.js').read_text(encoding='utf8').replace(src.name,dst.name)
def edit(key, replacement):
    global s
    if s.count(key)!=1:
        raise ValueError(key)
    s=s.replace(key,replacement)

edit('function mount85(view,state){',(here/'cloth86.js').read_text(encoding='utf8')+'\nfunction mount85(view,state){')
edit('  state.swing85.advance(elapsed);',"""  state.swing85.advance(elapsed);
  view.cloth86??=cloth86(view);
  view.cloth86.advance(elapsed);""")
edit(' delete view.fabric26;', ' delete view.cloth86;\n delete view.fabric26;')
edit('  const previous75=new Map();\n  updates.push(dt=>{','  const previous75=new Map();\n  const fitBand86=dt=>{')
edit('  });\n }\n\n band63?.();',"""  };
  if(rain)finalBand86=fitBand86;
  else updates.push(fitBand86);
 }

 band63?.();""")
edit('function tailor27(view,role,parts,streams){','function tailor27(view,role,parts,streams){\n let finalBand86;')
edit(' state.tailor.finish();',' state.tailor.finish(elapsed);')
edit('finish(){for(const f of sleeveFinishes)f();press56?.()}', 'finish(dt){for(const f of sleeveFinishes)f();press56?.();finalBand86?.(dt)}')
edit('    const last=previous75.get(m);','    const last=rain?null:previous75.get(m);')
edit('   if(!(dt>=0&&dt<.1))previous75.clear();','   if(!(dt>=0&&dt<=(rain?.16:.099999)))previous75.clear();')
# Apply constrained tangential stretch on the fitted surface. Moving the
# probe origins instead made tiny loads switch ray hits by centimetres.
edit('      a.v.addScaledVector(a.v.axis,lift+ease);',"""      a.v.addScaledVector(a.v.axis,lift+ease);
      if(rain){
       // The torso already carries gross movement. Limit only the fitted
       // residual in chest space before adding the tangential load.
       const previous=previous75.get(m);
       if(previous){
        tmp.fromArray(previous,3*a.i);
        a.v.sub(tmp).clampLength(0,.24*dt).add(tmp);
       }
       a.v.toArray(pose,3*a.i);
       const load=view.cloth86.rail(r.c.x,j,pad);
       load.addScaledVector(r.n,-load.dot(r.n));
       a.v.add(load);
      }""")
edit('      const dx=dst.getX(k)-p.getX(k);','      const dx=dst.getX(k)-p.getX(k),dy=dst.getY(k)-p.getY(k);')
edit('edge.setXYZ(i,x+dx*amount,src.getY(i),src.getZ(i)+dz*amount);','edge.setXYZ(i,x+dx*amount,src.getY(i)+dy*amount,src.getZ(i)+dz*amount);')
edit('   }else restDrape();',"""    view.cloth86.sleeve(pair,side,upper());
   }else restDrape();""")
edit('  if(!live)return skirts();','  view.cloth86.skirts(targets);\n  if(!live)return skirts();')
edit(' applyVisibility=function(){\n  priorVisibility();',""" applyVisibility=function(){
  // Visibility reassigns source geometries even for an unchanged cut.
  // Keep per-view cloth and its velocity history across pack toggles.
  const keep=[];
  for(const view of views){
   if(!view.cloth86||!view.fabric26||asset?.model?.userData?.rainProfile!=='amemori_sumiha')continue;
   const signature=JSON.stringify([...asset.outfit].filter(([k])=>k!=='pack'));
   const pack=asset.outfit.get('pack');
   if(signature!==view.cloth86.signature||pack===view.cloth86.pack||[pack,view.cloth86.pack].includes('alternate'))continue;
   for(const e of view.meshes)if(e.slot&&['middle','bottoms','pack','hat','ear'].includes(e.slot))
    keep.push([e.mesh,e.mesh.geometry,e.mesh.material]);
  }
  priorVisibility();
  for(const [mesh,geometry,material] of keep){mesh.geometry=geometry;mesh.material=material}""")
edit('  view.cloth86.advance(elapsed);',"""  view.cloth86.signature=JSON.stringify([...asset.outfit].filter(([k])=>k!=='pack'));
  view.cloth86.pack=asset.outfit.get('pack');
  view.cloth86.advance(elapsed);""")
edit(' let outfit,drawn=false;', ' let outfit,pack86,drawn=false;')
edit('   const signature=JSON.stringify([...asset.outfit]);',"""   const signature=JSON.stringify([...asset.outfit].filter(([k])=>k!=='pack'));
   const changed=pack86!==asset.outfit.get('pack');
   pack86=asset.outfit.get('pack');""")
edit('    bob.step(u.copy(origin).addScaledVector(axis,length),axis,dt);',"""    const interval=changed&&root.m.userData.wardrobeSlot==='pack'?-1:dt;
    bob.step(u.copy(origin).addScaledVector(axis,length),axis,interval);""")
edit('     b.bob.step(u,axis,dt);','     b.bob.step(u,axis,interval);')
def write(f,text):
    (dst/f).write_text(text,encoding='utf8',newline='\n')
write('studio.js',s)
write('stage.json',json.dumps(dict(port=18886)))
write('verify.cjs',(src/'verify.cjs').read_text(encoding='utf8').replace('18885','18886').replace('180000','360000'))
catalog=(src/'catalog.js').read_text(encoding='utf8')
catalog=catalog.replace('const elements=',"const cloth=v.cloth86;const elements=[...cloth.sides.flatMap(h=>[h.pleat,h.outer,h.wrist,h.elbow,h.strap].map(bob=>({bob}))),...").replace('map(g=>g.tail),...s.hairNodes];','map(g=>g.tail),...s.hairNodes]];')
catalog=catalog.replace('elements.length!==29','elements.length!==39').replace('s.advance(i?dt:-1);','s.advance(i?dt:-1);cloth.advance(i?dt:-1);')
write('catalog.js',catalog)
camera=(src/'probe.js').read_text(encoding='utf8')
camera=camera[camera.index(' function shot('):camera.index('     pictures.run=')]
write('probe.js',(here/'probe_cloth86.js').read_text(encoding='utf8').replace('// CAMERA',camera))


shutil.copyfile(here/'contact_cloth86.js',dst/'contact.js')
runner=(dst/'verify.cjs').read_text(encoding='utf8')
runner=runner.replace('asset?.actualClips.size===158',"asset?.actualClips.size===159 && asset.actualClips.has('clip:study:chr_sleeve_cycle')").replace('retry<120','retry<300').replace('retry===119','retry===299')
runner=runner.replace("const base='http", "const control=process.env.CONTACT==='85';\nconst base=control?'http://127.0.0.1:18885/':'http")
runner=runner.replace("path.join(room,'.',name", "path.join(room,control?'../rain82swing85':'.',name")
write('verify.cjs',runner.replace("process.env.CATALOG==='1'?", "process.env.CONTACT?'contact.js':process.env.CATALOG==='1'?"))
