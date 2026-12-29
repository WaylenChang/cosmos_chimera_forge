"""Inspect representative support positions in the original hip frame."""
from measure328 import run,read
import stage415

def edit(code,probe,out):
    import json
    s=probe[:probe.index(' const plan=')]+" const plan=[['pet_s',10],['climb_move',8]];\n"+probe[probe.index(' const snapshots='):]
    s=s.replace('  const geometry=[];',"""  const geometry=[];
  if(j!==0&&j!==8)return;
  const b=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
  const sk=b.skeleton, k=sk.bones.findIndex(t=>t.name==='Hips');
  const x=new THREE.Vector3(),hip=sk.bones[k].matrixWorld.clone().multiply(sk.boneInverses[k]).invert();
  const mm=p=>p.toArray().map(t=>Math.round(t*1000));
  for(const bone of sk.bones)if(/(Up|Low)perLeg|LowerLeg/.test(bone.name))geometry.push([bone.name,mm(bone.getWorldPosition(x).applyMatrix4(hip))]);
  const {skinIndex:id,skinWeight:w,position:p}=b.geometry.attributes;
  let y=-1,z=0;
  const stations=Array.from({length:13},()=>[0,-2,0,0]);
  for(let i=0;i<p.count;i++){
    if(!/UpperLeg/.test(sk.bones[id.getX(i)].name))continue;
    b.boneTransform(i,x.fromBufferAttribute(p,i)).applyMatrix4(b.matrixWorld).applyMatrix4(hip);
    const a=stations[Math.round(x.z*20)];
    if(a&&x.y>a[1])a.splice(0,4,x.x,x.y,x.z,w.getX(i));
  }
  geometry.push(['top',stations.filter(q=>q[1]>-2).map(a=>a.slice(0,3).map(s=>Math.round(1000*s)))]);
  v.clone.traverseVisible(m=>{
   if(!m.isMesh||!/^(Knife_pleat(002|016|024|037)|Front_banner)$/.test(m.name))return;
   const p=m.geometry.attributes.position,n=p.count/2,w=n===285?15:27;
   const a=[];
   for(let i=(w-1)/2;i<n;i+=w*4)a.push(mm(m.boneTransform(i,x.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(hip)));
   geometry.push([m.name,a]);
  });
  snapshots.push({clip:v.clip.name,j,geometry});return;
""")
    return code.replace(json.dumps(probe),json.dumps(s))
out=run(True,True,stage415.ROOM,False,edit)
for s in read(out,'result')['snapshots']:
    print(s['clip'],s['j'])
    for row in s['geometry']: print(*row)
