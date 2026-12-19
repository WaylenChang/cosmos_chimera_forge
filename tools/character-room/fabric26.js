// Review25 only. Install inside the studio closure before the frame hook.
const smooth26=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
function prepare26(view,role){
 const parts=[],streams=new Map(),V=THREE.Vector3;
 for(const {mesh} of view.meshes){
  const e=mesh.userData,name=e.name||mesh.name,base=name.split('.')[0];
  const hair=e.reviewLayer==='hair' && /^(Silk lock|Lock|Silk glint|Ink separation|Fiber light|Lustre|Ribbon of light)$/.test(base);
  const card=role==='roen' && /^(Lanyard\.001|Loop\.002|Pass holder|Access card|Hologram|Flash\.001)$/.test(name);
  const pocket=role==='roen' && e.wardrobeSlot==='bottoms' && /^(Utility tape|Fold)$/.test(base);
  const strap=card||pocket||(role==='roen' && e.wardrobeSlot==='pack' && /^(Tie|Webbing)$/.test(base));
  const badge=/^(Admiralty(\.00[1-4])?|Eye)$/.test(name);
  const pack=role==='yeh_chengxi' && e.wardrobeSlot==='pack' &&
   (badge||/^Lock\.04[23]$/.test(name)||/^(Shoulder strap|Shoulder pad|Strap end|Strap anchor|Strap keeper|Snap hook|Sleeve)$/.test(base) ||
    /^(Buckle\.0(05|06|07|08|14|15|16|17)|Keeper\.00[2367]|Prong\.00[13])$/.test(name));
  if(!mesh.isSkinnedMesh||!(hair||strap||pack||e.drapeSide))continue;
  const source=mesh.geometry,geo=source.clone(),p=geo.attributes.position;
  mesh.geometry=geo;
  geo.computeBoundingBox();
  const box=geo.boundingBox,c=box.getCenter(new V());
  const side=e.drapeSide==='L'?'Left':'Right';
  const leg=c.x>0?'Left':'Right';
  const bone=card?'Hips':pocket?leg+'UpperLeg':hair?'Head':strap?'Chest':side+'LowerArm';
  const key=card?'pass':pocket?leg+'Tape':hair?'hair':strap?name:pack?'pack':side;
  const skin=mesh.skeleton;
  function matrixOf(id){
   const index=skin.bones.findIndex(b=>b.name===id);
   if(index<0)throw Error(id);
   return ()=>new THREE.Matrix4().multiplyMatrices(skin.bones[index].matrixWorld,skin.boneInverses[index]);
  }
  if(!pack&&!streams.has(key))streams.set(key,{
   matrix:matrixOf(bone),front:card||pocket,
   anchor:card?new V(-.068,.997,.112):pocket?new V(Math.sign(c.x)*.19,.707,.104):hair?new V(0,1.48,-.09):strap?new V(c.x,box.max.y,c.z):new V(side==='Left'?.39:-.39,1.325,0),
   rate:hair?23:strap?12:10,limit:hair?.019:strap?.059:.10,hair,strap
  });
  const weights=new Float32Array(p.count);
  for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
   if(pack){
    // Retain both rear stitches. Bring the front arc and its hardware in together.
    if(badge){p.setXYZ(i,x+.113,y-.028,z+.023);continue}
    const front=smooth26(-.02,.145,z),top=smooth26(1.14,1.30,y);
    p.setXYZ(i,x-Math.sign(x)*front*(.012+.014*top),
     y-.016*smooth26(1.315,1.4,y),z-front*(.034+.025*top));
   }else if(hair){
    weights[i]=smooth26(0,.16,1.57-y)*.7+.3*smooth26(.105,.225,Math.abs(x));
   }else if(strap)continue;
   else weights[i]=smooth26(.277,.376,Math.abs(x));
  }
  if(pack){geo.computeVertexNormals();geo.computeBoundingSphere()}
  parts.push({source,geo,mesh,key,weights,upper:e.drapeSide&&matrixOf(side+'UpperArm')});
 }
 return {parts,streams};
}
function update26(view,time,role){
 if(view.fabric26?.parts.some(p=>p.mesh.geometry!==p.geo))release26(view);
 const state=view.fabric26??=prepare26(view,role),V=THREE.Vector3;
 let dt=time-state.time;
 if(dt<0 && !window.freeze && state.clip===view.clip && view.clip && state.time>view.clip.duration-.09 && time<.09)dt+=view.clip.duration;
 state.time=time;
 for(const s of state.streams.values()){
  const frame=s.matrix(),point=s.anchor.clone().applyMatrix4(frame);
  const inverse=frame.clone().invert();
  const gravity=new V(0,-1,0);
  if(!(dt>=0&&dt<=.16)||!s.point||state.clip!==view.clip){
   s.offset=new V();s.speed=new V();s.velocity=null;
  }else if(dt>1e-5){
   const velocity=point.clone().sub(s.point).divideScalar(dt);
   const acceleration=velocity.clone().sub(s.velocity||velocity).divideScalar(dt).clampLength(0,36);
   s.velocity=velocity;
   // Damped mass in the moving attachment frame, integrated in seconds.
   const steps=Math.ceil(dt*120),h=dt/steps;
   for(let i=0;i<steps;i++){
    s.speed.addScaledVector(acceleration,-h*.62).addScaledVector(s.offset,-h*s.rate*s.rate);
    s.speed.multiplyScalar(Math.exp(-1.23*s.rate*h));
    s.offset.addScaledVector(s.speed,h).clampLength(0,s.limit);
   }
  }
  s.point=point;
  s.local=s.offset.clone().applyMatrix3(new THREE.Matrix3().setFromMatrix4(inverse));
  if(s.strap){
   const down=gravity.clone().transformDirection(inverse);
   const dir=new V(0,-1,0).lerp(down,s.front?.38:.76).addScaledVector(s.local,s.front?4.8:8.8);
   // The pocket and pass rest against the front of the shorts.
   if(s.front)dir.z=Math.max(0,dir.z);
   dir.normalize();
   s.swing=new THREE.Quaternion().setFromUnitVectors(new V(0,-1,0),dir);
  }
  s.frame=frame;
  s.down=gravity.addScaledVector(s.offset,3.6).normalize();
 }
 state.clip=view.clip;
 const v=new V(),delta=new V();
 for(const {mesh,key,geo,source,weights,upper} of state.parts){
  if(key==='pack'||!mesh.visible)continue;
  const s=state.streams.get(key),p=geo.attributes.position,rest=source.attributes.position;
  if(!upper){
   for(let i=0;i<p.count;i++){
    v.fromBufferAttribute(rest,i);
    if(s.strap)v.sub(s.anchor).applyQuaternion(s.swing).add(s.anchor);
    else v.addScaledVector(s.local,weights[i]);
    p.setXYZ(i,v.x,v.y,v.z);
   }
  }else{
   // Carry the opening with the forearm, then express gravity in each local frame.
   const inv=upper().invert(),relative=inv.clone().multiply(s.frame);
   const down=s.down.clone().transformDirection(inv);
   const w=mesh.morphTargetInfluences;
   w[0]=down.x;w[1]=1+down.y;w[2]=down.z;
   const drop=source.morphAttributes.position[0];
   for(let i=0;i<p.count;i++){
    v.fromBufferAttribute(rest,i);
    const length=drop.getX(i);
    delta.copy(v);delta.y+=length;
    delta.applyMatrix4(relative);
    delta.y-=length;
    v.lerp(delta,weights[i]);
    p.setXYZ(i,v.x,v.y,v.z);
   }
  }
  p.needsUpdate=true;
  if(upper||s.strap)geo.computeVertexNormals();
 }
}
function release26(view){
 for(const {mesh,geo,source} of view.fabric26?.parts||[]){
  if(mesh.geometry===geo)mesh.geometry=source;
  geo.dispose();
 }
 delete view.fabric26;
}


