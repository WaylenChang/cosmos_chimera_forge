"""Amemori neckline revision on the unobstructed 81 rooms."""
from stage_strap76 import BASE, ROLES, room
import sys,json,shutil
from check_collar77 import digest
name,port=sys.argv[1:3]
assert name.isalnum() and name.startswith('rain82')
target=BASE/name
if '--serve' in sys.argv:
    server=room(target)
    original=BASE/'hang61fit63c'
    for p in [*original.glob('*.bin'),original/'original.json']:
        server.room_overrides['/'+p.name]=p
    server.serve_forever()
    sys.exit()
loaded=name.endswith('pack')
src=BASE/('seat81c3pack' if loaded else 'seat81c')
for f,h in json.loads((src/'review/served.json').read_bytes()).items():
    assert digest(src/f.replace('-astra_fit',''))==h
def read(n):return (src/n).read_text(encoding='utf8')
s=read('studio.js').replace(src.name,name)
key='  const src=coat.geometry.attributes;'
assert s.count(key)==1
s=s.replace(key,"""  // Refit before copying the two seam owners into the curved returns.
  for(const m of meshes){
   if(!/^(Inner|Kosode|Lapel|Lacquer braid)([.]|$)/.test(m.userData.name||m.name))continue;
   if(m===find('Inner'))reshape(m,()=>{});
   const {position:p,skinIndex:ids,skinWeight:weights}=m.geometry.attributes;
   const bones=m.skeleton.bones,chest=bones.findIndex(b=>b.name==='UpperChest');
   if(chest<0)throw Error('Missing upper chest');
   for(let i=0;i<p.count;i++){
    const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
    const side=1-S(.056,.108,Math.abs(x)),ease=S(1.275,1.405,y)*side;
    const back=1-S(-.045,.025,z);
    const rim=S(1.392,1.432,y);
    const drop=.015*ease*(1-back)+(.012+.006*back)*rim*side;
    const flare=S(.025,.052,Math.abs(x))*(1-S(.076,.112,Math.abs(x)));
    const shoulder=back*(.62+.38*flare)*(1-S(.076,.110,Math.abs(x)))*S(1.315,1.378,y)*(1-rim);
    p.setXYZ(i,x*(1+.085*ease),y-drop+.005*shoulder,z*(1+.045*ease)-.008*shoulder);
    // Transfer head and neck influences only. Preserve shoulder and arm flexion.
    let total=0;
    for(let j=4*i;j<4*i+4;j++){
     if(['Head','Neck'].includes(bones[ids.array[j]].name))ids.array[j]=chest;
     total+=weights.array[j];
    }
    if(Math.abs(total-1)>.001)throw Error('Weight sum');
   }
   p.needsUpdate=ids.needsUpdate=true;
   m.geometry.computeVertexNormals();m.geometry.computeBoundingSphere();
  }
"""+key)
runner=read('verify.cjs').replace(':'+('18837' if loaded else '18834')+'/',':'+port+'/')
audit=read('audit.js').replace("['angle','neck77','nape77']","['front','neck77','nape77']")
target.mkdir()
for r in ROLES:shutil.copyfile(src/(r+'.glb'),target/(r+'.glb'))
for f,v in [('stage.json',json.dumps(dict(port=int(port)))),('studio.js',s),('verify.cjs',runner),('audit.js',audit)]:
    (target/f).write_text(v,encoding='utf8',newline='\n')
