// Bend the inner elbow over a longer interval than the outer elbow.
// Work in the upper arm frame, then undo the original two-bone blend.
function shapeBends(view){
 const {mesh,source}=view.knees,skin=mesh.skeleton;
 const {position:p,skinIndex:j,skinWeight:w}=source.attributes;
 const {position:out}=mesh.geometry.attributes;
 const V=THREE.Vector3,M=THREE.Matrix4,Q=THREE.Quaternion;
 for(const band of view.axillaBands||[])for(const [i] of band.ids)out.copyAt(i,p,i);
 const arms=view.bendBands??=[false,true].flatMap(leg=>['Left','Right'].map((side,index)=>{
  const id=name=>skin.bones.findIndex(b=>b.name===side+name);
  const a=id(leg?'UpperLeg':'UpperArm'),b=id(leg?'LowerLeg':'LowerArm'),sign=index?-1:1;
  const center=new V().setFromMatrixPosition(skin.boneInverses[b].clone().invert());
  const ids=[];
  for(let i=0;i<p.count;i++){
   const u=leg?center.y-p.getY(i):(p.getX(i)-center.x)*sign;
   if(Math.abs(u)>(leg?.273:.13))continue;
   let wa=0,wb=0;
   for(let k=4*i;k<4*i+4;k++){
    if(j.array[k]===a)wa+=w.array[k];
    if(j.array[k]===b)wb+=w.array[k];
   }
   if(wa+wb>.99999)ids.push([i,u,wb]);
  }
  return {a,b,sign,center,ids,leg};
 }));
 const mat=i=>new M().multiplyMatrices(skin.bones[i].matrixWorld,skin.boneInverses[i]);
 const point=new V(),radial=new V(),target=new V(),q=new Q(),mix=new M(),rot=new M();
 for(const {a,b,sign,center,ids,leg} of arms){
  const rel=mat(a).invert().multiply(mat(b));
  const axis=leg?new V(0,-1,0):new V(sign,0,0),end=axis.clone().transformDirection(rel);
  const along=axis.clone().add(end).normalize(),inside=end.clone().sub(axis).normalize();
  const cos=along.dot(axis),sin=inside.dot(end),gain=smooth((.94-cos)/.38);
  const twist=new Q().setFromUnitVectors(end,axis).multiply(new Q().setFromRotationMatrix(rot.extractRotation(rel))).normalize();
  const delta=center.clone().applyMatrix4(rel).sub(center);
  const half=new Q().setFromUnitVectors(axis,along);
  for(const [i,u,t] of ids){
   const alpha=gain*smooth(((leg?.273:.13)-Math.abs(u))/(leg?.067:.038));
   point.fromBufferAttribute(leg&&Math.abs(u)<=.104?out:p,i);
   if(alpha>0){
    const f=smooth(.5+u/(leg?.22:.15));
    q.identity().slerp(twist,f).premultiply(half);
    radial.fromBufferAttribute(p,i).sub(center).addScaledVector(axis,-u).applyQuaternion(q);
    const r=radial.dot(inside);
    const width=Math.max(.035,(leg?.072:.044)*sin/Math.max(leg?.20:.29,cos));
    const h=Math.tanh(u/(r>0?width:(leg?.060:.039)));
    const k=Math.tanh(u/(leg?.071:.047));
    const y=cos*r+sin*u*k+Math.min(0,r)*(1-cos)*(1-k*k)*.86;
    target.copy(center).add(radial).addScaledVector(inside,y-r)
     .addScaledVector(along,cos*u-sin*r*h).addScaledVector(delta,f);
    mix.identity();
    for(let l=0;l<16;l++)mix.elements[l]+=(rel.elements[l]-mix.elements[l])*t;
    if(mix.determinant()>.0001)point.lerp(target.applyMatrix4(mix.invert()),alpha);
   }
   out.setXYZ(i,point.x,point.y,point.z);
  }
 }
 // The overhead pick stroke folds the shoulder in the opposite direction.
 if(view.clip?.name!=='chr_mine_pick')easeShoulders(view,mat);
 easeHip(view,mat);
 out.needsUpdate=true;
}
// Preserve the wrist orientation while advancing the hand clear of the face.
function clearFace(v,save){
 const V=THREE.Vector3,Q=THREE.Quaternion;
 const pos=b=>b.getWorldPosition(new V()),rot=b=>b.getWorldQuaternion(new Q());
 const head=v.bones.get('Head');
 const forward=new V();
 const s=v.knees.mesh.skeleton;
 const headFrame=head.matrixWorld.clone().multiply(s.boneInverses[s.bones.indexOf(head)]);
 forward.set(0,0,1).transformDirection(headFrame);
 const center=new V(0,1.513,.005).applyMatrix4(headFrame);
 const up=new V(0,1,0).transformDirection(headFrame);
 const lateral=new V(1,0,0).transformDirection(headFrame);
 for(const side of ['Right','Left']){
  const [a,b,c]=['UpperArm','LowerArm','Hand'].map(n=>v.bones.get(side+n));
  const A=pos(a),B=pos(b),C=pos(c);
  if(C.distanceTo(center)>.42)continue;
  let depth=0;
  for(const finger of ['Hand','ThumbIntermediate','ThumbDistal','IndexProximal','IndexDistal','MiddleDistal','LittleProximal','LittleDistal']){
   const d=pos(v.bones.get(side+finger)).sub(center);
   const y=d.dot(up),x=d.dot(lateral),z=d.dot(forward);
   const face=.112*Math.sqrt(Math.max(0,1-(x/.117)**2-(y/.151)**2));
   const throat=.066*Math.sqrt(Math.max(0,1-(x/.079)**2-((y+.132)/.106)**2));
   const h=Math.max(face,throat);
   depth=Math.max(depth,(h+.018-z)*smooth(h/.045)*smooth((z+.06)/.064));
  }
  // The recall gesture sweeps back over the sternum with the palm facing in.
  if(v.clip?.name==='chr_recall'&&side==='Right'){
   const chest=v.bones.get('UpperChest');
   const frame=chest.matrixWorld.clone().multiply(s.boneInverses[s.bones.indexOf(chest)]);
   const inv=frame.clone().invert();
   forward.set(0,0,1).transformDirection(frame);
   for(const digit of ['Thumb','Index','Middle','Ring','Little']){
    const mid=pos(v.bones.get(side+digit+'Intermediate'));
    const tip=pos(v.bones.get(side+digit+'Distal'));
    for(const p of [C.clone(),pos(v.bones.get(side+digit+'Proximal')),mid,tip.clone().lerp(mid,-1)]){
     const {x,y,z}=p.applyMatrix4(inv);
     const zone=smooth((.195-Math.abs(x))/.079)*smooth((y-1.02)/.14)*smooth((1.49-y)/.115);
     depth=Math.max(depth,zone*(.158-z));
    }
   }
  }
  if(depth<1e-6)continue;
  const l=A.distanceTo(B),m=B.distanceTo(C);
  const dir=C.clone().addScaledVector(forward,depth).sub(A);
  const d=Math.min(l+m-.001,dir.length());dir.normalize();
  const pole=B.clone().sub(A);pole.addScaledVector(dir,-pole.dot(dir)).normalize();
  const u=(l*l-m*m+d*d)/(2*d);
  const E=A.clone().addScaledVector(dir,u).addScaledVector(pole,Math.sqrt(Math.max(0,l*l-u*u)));
  const W=A.clone().addScaledVector(dir,d),hand=rot(c);
  function orient(bone,q){
   save(bone);bone.quaternion.copy(rot(bone.parent).invert().multiply(q));bone.updateMatrixWorld(true);
  }
  for(const [bone,child,target] of [[a,b,E],[b,c,W]]){
   const o=pos(bone);
   orient(bone,new Q().setFromUnitVectors(pos(child).sub(o).normalize(),target.sub(o).normalize()).multiply(rot(bone)));
  }
  orient(c,hand);
 }
}
// Redistribute the axillary fold in chest space, on both sides of the crease.
function easeShoulders(view,mat){
 const {mesh,source}=view.knees,skin=mesh.skeleton;
 const {position:p,skinIndex:j,skinWeight:w}=source.attributes;
 const out=mesh.geometry.attributes.position,V=THREE.Vector3,M=THREE.Matrix4;
 const id=name=>skin.bones.findIndex(b=>b.name===name);
 const frame=mat(id('UpperChest')).invert(),transforms=new Map();
 const get=i=>{
  if(!transforms.has(i))transforms.set(i,frame.clone().multiply(mat(i)));
  return transforms.get(i);
 };
 const bands=view.axillaBands??=['Left','Right'].map((side,h)=>{
  const sign=h?-1:1,ids=[];
  for(let i=0;i<p.count;i++){
   const x=sign*p.getX(i),y=p.getY(i);
   if(x<.065||x>.315||y<1.15||y>1.374)continue;
   const arm=smooth((x-.122)/.052);
   const fade=smooth((x-.065)/.04)*smooth((.315-x)/.095)*smooth((y-1.15)/.073)*smooth((1.374-y)/.066);
   ids.push([i,arm,fade]);
  }
  return {sign,ids,upper:id(side+'UpperArm')};
 });
 const m=new M(),point=new V();
 for(const {sign,ids,upper} of bands){
  const dir=new V(sign,0,0).transformDirection(get(upper));
  const gain=smooth((.48-dir.x*sign)/.42);
  for(const [i,arm,fade] of ids){
   point.fromBufferAttribute(out,i);
   if(gain>0){
    m.elements.fill(0);
    for(let k=i*4;k<i*4+4;k++){
     const weight=w.array[k];if(!weight)continue;
     const e=get(j.array[k]).elements;
     for(let h=0;h<16;h++)m.elements[h]+=weight*e[h];
    }
    point.applyMatrix4(m);
    const z=point.z,x=sign*point.x;
    const zone=smooth((.14-Math.abs(z))/.09);
    const inward=smooth((.188-x)/.073);
    const outward=smooth((x-.064)/.055);
    point.x+=sign*gain*fade*zone*(arm*.026*inward-(1-arm)*.013*outward);
    point.applyMatrix4(m.invert());
   }
   out.setXYZ(i,point.x,point.y,point.z);
  }
 }
}
// Spread abrupt weight boundaries along the mesh, never across adjacent fingers.
function softenWeights(geo){
 const {position:p,skinWeight:w,skinIndex:j}=geo.attributes;
 const weights=w.clone(),indices=j.clone(),faces=geo.index.array;
 const rows=new Map();
 for(let i=0;i<p.count;i++){
  const gain=smooth((Math.abs(p.getX(i))-.491)/.067);
  if(!gain)continue;
  const local=new Map();
  for(let k=4*i;k<4*i+4;k++)if(w.array[k]>0)local.set(j.array[k],(local.get(j.array[k])||0)+w.array[k]);
  rows.set(i,{gain,local,adj:[]});
 }
 for(let t=0;t<faces.length;t+=3){
  for(let h=0;h<3;h++){
   const a=faces[t+h],b=faces[t+(h+1)%3];
   if(rows.has(a)&&rows.has(b))rows.get(a).adj.push(rows.get(b));
  }
 }
 for(let step=0;step<10;step++){
  for(const row of rows.values()){
   if(!row.adj.length)continue;
   const sums=new Map(),frac=.76*row.gain;
   for(const [b,v] of row.local)sums.set(b,v*(1-frac));
   for(const next of row.adj)for(const [b,v] of next.local)
    sums.set(b,(sums.get(b)||0)+v*frac/row.adj.length);
   row.next=sums;
  }
  for(const row of rows.values())if(row.next)row.local=row.next;
 }
 for(const [i,row] of rows){
  const ranked=[...row.local].sort((a,b)=>b[1]-a[1]).slice(0,4);
  const sum=ranked.reduce((s,p)=>s+p[1],0);
  if(!(sum>0))throw Error('Empty skin weights');
  for(let h=0;h<4;h++){
   indices.array[4*i+h]=ranked[h]?.[0]??0;
   weights.array[4*i+h]=(ranked[h]?.[1]??0)/sum;
  }
 }
 geo.setAttribute('skinIndex',indices);
 geo.setAttribute('skinWeight',weights);
}
// Roll the gluteal fold around the pivot during hip extension.
function easeHip(view,mat){
 const {mesh,source}=view.knees,skin=mesh.skeleton;
 const {position:p,skinIndex:j,skinWeight:w}=source.attributes;
 const out=mesh.geometry.attributes.position,V=THREE.Vector3,M=THREE.Matrix4;
 const id=name=>skin.bones.findIndex(b=>b.name===name);
 const inv=mat(id('Hips')).invert(),transforms=new Map();
 const bands=view.hipBands??=['Left','Right'].map((side,h)=>{
  const sign=h?-1:1,ids=[],leg=id(side+'UpperLeg');
  const pivot=new V().setFromMatrixPosition(skin.boneInverses[leg].clone().invert());
  for(let i=0;i<p.count;i++){
   const x=sign*p.getX(i),y=p.getY(i),z=p.getZ(i);
   if(x<=0||z>=0||y<.70||y>.96)continue;
   const a=smooth(x/.036)*smooth(-z/.045)*smooth((y-.70)/.065)*smooth((.96-y)/.09);
   ids.push([i,a,smooth((.94-y)/.245)]);
  }
  return {ids,leg,pivot};
 });
 const m=new M(),point=new V(),target=new V(),q=new THREE.Quaternion();
 for(const {ids,leg,pivot} of bands){
  const rel=inv.clone().multiply(mat(leg));
  const turn=new THREE.Quaternion().setFromRotationMatrix(new M().extractRotation(rel)).normalize();
  const gain=smooth((-new V(0,-1,0).transformDirection(rel).z-.10)/.45);
  for(const [i,a,t] of ids){
   point.fromBufferAttribute(p,i);
   if(gain>0){
    m.elements.fill(0);
    for(let k=i*4;k<i*4+4;k++){
     const weight=w.array[k],b=j.array[k];if(!weight)continue;
     if(!transforms.has(b))transforms.set(b,inv.clone().multiply(mat(b)));
     const e=transforms.get(b).elements;
     for(let h=0;h<16;h++)m.elements[h]+=weight*e[h];
    }
    target.copy(point).sub(pivot).applyQuaternion(q.identity().slerp(turn,t)).add(pivot);
    point.lerp(target.applyMatrix4(m.invert()),a*gain);
   }
   out.setXYZ(i,point.x,point.y,point.z);
  }
 }
}
