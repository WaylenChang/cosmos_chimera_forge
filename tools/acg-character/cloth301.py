"""Backtrack multi-yarn tension on contact with the unmasked thigh skin."""
from cloth300 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth301'


def material(code):
    # Reuse the sleeve solver's moving triangle hierarchy and intersection test.
    a=code.index(' const points=new Map()',code.index('function armContact196('))
    b=code.index(' function check(p,activeOnly=false)',a)
    kernel=code[a:b]
    kernel=kernel[:kernel.index(' const correction=')]+kernel[kernel.index(' const rows='):]
    kernel=kernel.replace("'No arm triangles for '+side","'Missing thigh surface'")
    contact="""function thigh301(view){
 const V=THREE.Vector3,body=view.meshes.find(x=>x.mesh.userData.fittingOnlyLayer==='body').mesh;
 const g=body.geometry.fittingSource||body.geometry,idx=window.armSurface196(g);
 const {skinWeight:w,skinIndex:j,position:p}=g.attributes,triangles=[];
 const read=(i,v)=>body.boneTransform(i,v.fromBufferAttribute(p,i)).applyMatrix4(body.matrixWorld);
 const leg=new Uint8Array(p.count);
 for(let i=0;i<p.count;i++){
  let k=4*i;
  for(let h=k+1;h<4*i+4;h++)if(w.array[h]>w.array[k])k=h;
  leg[i]=/UpperLeg/.test(body.skeleton.bones[j.array[k]].name);
 }
 for(let i=0;i<idx.length;i+=3){
  if(leg[idx[i]]||leg[idx[i+1]]||leg[idx[i+2]])triangles.push([idx[i],idx[i+1],idx[i+2]]);
 }
"""+kernel+"""
 return {
  update(){for(const [i,v] of points)read(i,v);refit(root)},
  intersects(s){
   const ix=s.t.geo.index.array;
   const point=i=>i<s.n?s.world[i]:s.lining[i-s.n];
   for(let i=0;i<ix.length;i+=3){
    a=point(ix[i]);b=point(ix[i+1]);c=point(ix[i+2]);
    box.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(c);
    best=Infinity;visit(root);
    if(best!==Infinity)return true;
   }
   return false;
  }
 };
}
"""
    code=change(code,'function skirtFinish(targets){',contact+'function skirtFinish(targets){\n let thigh;')
    code=change(code,'  skirts();finish?.();','  skirts();finish?.(view);')
    code=change(code,' return ()=>{\n  for(const [sk,table] of frames)', ''' return view=>{
  thigh??=thigh301(view);
  thigh.update();
  for(const [sk,table] of frames)''')
    code=change(code,'   for(const stride of [16,8,4,2]){','''   const complianceScale=group[0].tension301??1;
   if(complianceScale>0)for(const stride of [16,8,4,2]){''')
    code=change(code,'      shift[i].clampLength(0,.2*pitch[i]);','      shift[i].clampLength(0,.2*pitch[i]).multiplyScalar(complianceScale);')
    a=code.index('  cloth290(surfaces,48);')
    b=code.index('   for(let i=0;i<n;i++){\n    shift(p,i,refs[i],delta.subVectors(world[i],move[i]));',a)
    inner=code[code.index('   for(let i=0;i<n;i++)lining[i].copy',a):b]
    return code[:a]+'''  const panels=surfaces.filter(s=>!s.tube);
  for(const s of panels){
   s.start301??=s.world.map(v=>v.clone());
   for(let i=0;i<s.n;i++)s.start301[i].copy(s.world[i]);
  }
  let active=panels;
  for(const strength of [1,.35,.1,0]){
   for(const s of active){
    s.tension301=strength;
    for(let i=0;i<s.n;i++)s.world[i].copy(s.start301[i]);
   }
   cloth290(active,48);
   const contacts=new Set();
   for(const surface of active){
   const {n,width,world,gap,lining,guide,innerCut}=surface;
'''+inner+'''    if(strength&&thigh.intersects(surface))contacts.add(surface.part);
   }
   if(!contacts.size)break;
   // Keep every sewn ring together during the line search.
   active=active.filter(s=>contacts.has(s.part));
  }
  for(const surface of panels){
   const {t,n,p,refs,world,move,lining}=surface;
'''+code[b:]


def stage():
    assert digest(base/'studio.js')=='77efbbe003e355dafff299743e2d80111265fab7a881f55a1f51cc5bd5926299'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19100,19101)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
