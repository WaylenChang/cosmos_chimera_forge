/* Triangle ranges on the pinned Review25 meshes. The rolled edges have
   separate bevels between their two cap fans. Keep those bevels intact. */
function openings31(meshes,role,cleanup){
 const cuffs=[508,388,30,478,30];
 const cuts=role==='roen'?{
  'Cuff facing':cuffs,'Turn-up':cuffs,'Rib knit':[1404,1092,30,1374,30],
  'Balloon sleeve':[2108,2062,46],Bermudas:[2460,2406,54]
 }:role==='yeh_chengxi'?{
  'Trouser leg':[1244,1198,46],'Cuffed hem':[956,864,92],
  Braid:[380,288,92],'Cuff seam':[668,576,92],'Cuff lining':[668,576,92],
  Turnback:[1244,1152,92],'Puffed cotton':[2396,2350,46],Piping:[668,576,92]
 }:{};
 for(const m of meshes){
  const base=(m.userData.name||m.name).split('.')[0],rule=cuts[base];
  if(!rule||!['bottoms','outer'].includes(m.userData.wardrobeSlot))continue;
  const original=m.geometry,material=m.material;
  if(original.index.count!==3*rule[0]){
   if(['Braid','Piping'].includes(base))continue;
   throw Error('Unexpected cuff topology '+m.name);
  }
  const g=original.clone(),ids=original.index.array,keep=[];
  for(let i=0;i<ids.length/3;i++){
   if(i>=rule[1]&&i<rule[1]+rule[2]||i>=rule[3]&&i<rule[3]+rule[4])continue;
   keep.push(ids[i*3],ids[i*3+1],ids[i*3+2]);
  }
  g.setIndex(keep);
  const mat=material.clone();mat.side=THREE.DoubleSide;
  m.geometry=g;m.material=mat;
  cleanup.push(()=>{
   if(m.geometry===g)m.geometry=original;
   if(m.material===mat)m.material=material;
   g.dispose();mat.dispose();
  });
 }
}

// Sew the first section into the outward fold of the bag. Integrate
// subsequent sections in world space so acceleration travels down the tape.
function webbing31(length,count){
 const V=THREE.Vector3,ds=length/count;
 const nodes=Array.from({length:count+1},()=>new V()),speed=nodes.map(()=>new V());
 const tangent=nodes.map(()=>new V()),lastVelocity=new V(),velocity=new V();
 const accel=new V(),target=new V(),force=new V(),gravity=new V(0,-1,0);
 let ready=false,moving=false;
 function step(root,dir,dt,back){
  const reset=!ready||dt<0||root.distanceTo(nodes[0])>.24;
  if(!reset&&!dt)return;
  const steps=reset?1:Math.ceil(dt*150),h=reset?0:dt/steps;
  accel.setScalar(0);
  if(reset)moving=false;
  else{
   velocity.subVectors(root,nodes[0]).divideScalar(dt);
   if(moving)accel.subVectors(velocity,lastVelocity).divideScalar(dt).clampLength(0,30);
   lastVelocity.copy(velocity);moving=true;
  }
  nodes[0].copy(root);
  for(let k=0;k<steps;k++){
   for(let i=1;i<=count;i++){
    const t=(i-1)/(count-1),seam=Math.exp(-5*t);
    const u=tangent[i],v=speed[i],rate=37-23*t;
    // The direction of apparent gravity includes the moving stitch's
    // acceleration. Bending stiffness transfers load between sections.
    target.copy(dir).lerp(gravity,.75*(1-seam))
     .addScaledVector(back,.93*seam+.08)
     .addScaledVector(accel,-.032*(1-seam));
    target.addScaledVector(dir,Math.max(0,.38-target.dot(dir)));
    target.addScaledVector(back,Math.max(0,-.26-target.dot(back)));
    target.normalize();
    if(reset){u.copy(target);v.setScalar(0)}
    else{
     force.subVectors(target,u).multiplyScalar(rate*rate);
     if(i>1)force.addScaledVector(tangent[i-1],620).addScaledVector(u,-620);
     if(i<count)force.addScaledVector(tangent[i+1],620).addScaledVector(u,-620);
     v.addScaledVector(force,h).multiplyScalar(Math.exp(-1.25*rate*h));
     u.addScaledVector(v,h).normalize();
     v.addScaledVector(u,-v.dot(u));
    }
    nodes[i].copy(nodes[i-1]).addScaledVector(u,ds);
   }
  }
  ready=true;
 }
 return {nodes,length,step};
}

// Preserve the modeled cord cross-sections and fringe. Move the rigid
// finial with the last station, and the woven highlights with the fringe.
function pendants31(meshes,role,updates,cleanup){
 const V=THREE.Vector3,navy=role==='yeh_chengxi';
 if(role==='roen')return;
 const pack=meshes.filter(m=>m.userData.wardrobeSlot==='pack');
 const name=m=>m.userData.name||m.name;
 const find=n=>pack.find(m=>name(m)===n);
 for(const j of navy?[0,1,2]:[0,1]){
  const suffix=j?'.00'+j:'';
  const cord=find((navy?'Cord':'Tassel tie')+suffix);
  const group=navy?[cord,find('Finial'+suffix)]:[
   cord,find('Ferrule.00'+(j+2)),find('Fringe.00'+(j+2)),
   ...[6,7,8].map(k=>find('Silk gleam.'+String(k+3*j).padStart(3,'0')))
  ];
  if(group.some(m=>!m?.isSkinnedMesh))throw Error('Incomplete pouch attachment '+j);
  const {position:p,skinIndex,skinWeight}=cord.geometry.attributes;
  const root=new V(),influences=new Map();
  const box=new THREE.Box3().setFromBufferAttribute(p);
  let count=0;
  for(let i=0;i<p.count;i++){
   if(p.getY(i)<box.max.y-.004)continue;
   root.add(new V().fromBufferAttribute(p,i));count++;
   for(let k=0;k<4;k++){
    const id=skinIndex.array[i*4+k],w=skinWeight.array[i*4+k];
    if(w)influences.set(id,(influences.get(id)||0)+w);
   }
  }
  root.divideScalar(count);
  const length=root.y-(navy?box.min.y:.934),chain=webbing31(length,14);
  const skin=cord.skeleton,frame=new THREE.Matrix4(),bone=new THREE.Matrix4();
  const origin=new V(),dir=new V(),out=new V(),offset=new V();
  const pieces=group.map((m,index)=>{
   const source=m.geometry,g=source.clone(),rest=source.attributes.position;
   m.geometry=g;
   cleanup.push(()=>{if(m.geometry===g)m.geometry=source;g.dispose()});
   const stations=Array.from({length:rest.count},(_,i)=>{
    const y=index===1?(navy?box.min.y:1.014):rest.getY(i);
    return Math.max(0,Math.min(14,(root.y-y)*14/length));
   });
   return {g,rest,stations};
  });
  const offsets=chain.nodes.map(()=>new V());
  updates.push(dt=>{
   frame.elements.fill(0);
   for(const [id,w] of influences){
    bone.multiplyMatrices(skin.bones[id].matrixWorld,skin.boneInverses[id]);
    for(let i=0;i<16;i++)frame.elements[i]+=bone.elements[i]*w/count;
   }
   origin.copy(root).applyMatrix4(frame);
   dir.set(0,-1,0).transformDirection(frame);
   out.set(navy?Math.sign(root.x):0,0,navy?-.2:-1).transformDirection(frame);
   chain.step(origin,dir,dt,out);
   frame.invert();
   for(let i=0;i<=14;i++){
    offsets[i].copy(chain.nodes[i]).applyMatrix4(frame).sub(root);
    offsets[i].y+=length*i/14;
    offsets[i].multiplyScalar(navy?.80:.64);
   }
   for(const {g,rest,stations} of pieces){
    const p=g.attributes.position;
    for(let i=0;i<p.count;i++){
     const t=stations[i],a=Math.min(13,Math.floor(t));
     offset.lerpVectors(offsets[a],offsets[a+1],t-a);
     p.setXYZ(i,rest.getX(i)+offset.x,rest.getY(i)+offset.y,rest.getZ(i)+offset.z);
    }
    p.needsUpdate=true;
    g.computeVertexNormals();
   }
  });
 }
}
