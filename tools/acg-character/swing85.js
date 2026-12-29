// Small-angle secondary motion in world metres. Track the authored mass
// position, including rotation about the support, without re-adding root travel.
function bob85(rate,limit){
 const V=THREE.Vector3,x=new V(),v=new V(),last=new V(),oldV=new V();
 const velocity=new V(),force=new V(),down=new V(0,-9.81,0);
 let prior=0,ready=false;
 return {x,v,velocity,force,step(point,axis,dt){
  if(ready&&dt===0&&last.distanceToSquared(point)<1e-12)return;
  const reset=!ready||!(dt>1e-5&&dt<=.16)||last.distanceTo(point)>.45;
  force.copy(down);
  if(reset){
   prior=0;velocity.setScalar(0);v.setScalar(0);
  }else{
   velocity.subVectors(point,last).divideScalar(dt);
   // Velocities represent interval midpoints, even at variable frame rates.
   if(prior)force.addScaledVector(oldV.sub(velocity),2/(dt+prior));
   prior=dt;oldV.copy(velocity);
  }
  ready=true;last.copy(point);
  force.addScaledVector(axis,-force.dot(axis)).clampLength(0,55);
  if(reset){x.copy(force).multiplyScalar(1/(rate*rate)).clampLength(0,limit);return}
  const count=Math.ceil(dt*240),h=dt/count;
  for(let i=0;i<count;i++){
   v.addScaledVector(force,h).addScaledVector(x,-rate*rate*h).multiplyScalar(Math.exp(-1.12*rate*h));
   v.addScaledVector(axis,-v.dot(axis));
   x.addScaledVector(v,h);x.addScaledVector(axis,-x.dot(axis));
   if(x.lengthSq()>limit*limit){
    x.setLength(limit);
    v.addScaledVector(x,-Math.max(0,v.dot(x))/(limit*limit));
   }
  }
 }};
}

function mount85(view,state){
 const V=THREE.Vector3,M=THREE.Matrix4,S=smooth26;
 const groups=new Map(),pieces=[],hair=[],matrices=new Map();
 const head=state.streams.get('hair');
 for(const side of [-1,1])for(const z of [-.107,.068]){
  hair.push({point:new V(.094*side,1.455,z),bob:bob85(z<0?29:34,.019),local:new V()});
 }
 // Free length, natural frequency and travel are material estimates.
 // The highest ring of the supporting mesh supplies the actual skin blend.
 function add(m,key,root,length,rate,limit,fade=0){
  const source=m.geometry,g=(m.userData.wardrobeSlot==='bottoms'||state.parts.some(part=>part.geo===source))?source:source.clone(),p=g.attributes.position;
  const group=groups.get(key)??{key,length,bob:bob85(rate,limit),q:new THREE.Quaternion(),origin:new V()};
  groups.set(key,group);
  const piece={m,source,g,p,group,fade,rest:p.array.slice(),normal:g.attributes.normal.array.slice()};
  if(root){
   if(group.root)throw Error('Duplicate support '+key);
   group.root=piece;group.bind=p.clone();
   const top=new THREE.Box3().setFromBufferAttribute(p).max.y;
   group.ring=[];
   for(let i=0;i<p.count;i++)if(p.getY(i)>top-.003)group.ring.push(i);
   group.top=top;
   // The free tail follows a moving station on the first segment.
   if(/^(pack|middle|bow|slip|pennant|console)/.test(key)){
    group.tail={bob:bob85(rate*1.35,limit*.36),q:new THREE.Quaternion(),pivot:new V(),joint:length*.45};
   }
  }
  m.geometry=g;pieces.push(piece);
 }
 for(const {mesh:m} of view.meshes){
  if(!m.isSkinnedMesh)continue;
  const e=m.userData,n=e.name||m.name,[base,suffix]=n.split('.'),id=Number(suffix||0);
  const slot=e.wardrobeSlot;
  if(slot==='ear'&&['Braided drop','Tip'].includes(base)){
   const side=base==='Tip'?id:Math.floor(id/7);
   add(m,'ear'+side,base==='Braided drop'&&id%7===0,.061,18,.023);
  }
  if(slot==='hat'&&['Brocade.003','Ribbon binding.003','Gold thread','Brocade.002','Ribbon binding.002'].includes(n)){
   const j=base==='Gold thread'?3:id;
   add(m,'bow'+j,base==='Brocade',j===3?.128:.076,25,.022,.059);
  }
  if(['middle','pack'].includes(slot)&&['Tassel tie','Tassel cord','Ferrule','Fringe','Silk gleam'].includes(base)){
   const side=(base==='Silk gleam'?Math.floor(id/3):id)%2;
   add(m,slot+side,base.startsWith('Tassel'),.096,17,.034);
  }
  if(slot==='pack'&&['Lantern','Holder','Dapple'].includes(base)){
   add(m,'lamp'+(base==='Dapple'?Math.floor(id/10):id),base==='Holder',.115,22,.027);
  }
  if(slot==='bottoms'){
   if(['Game strap','Game strap cord','Pocket game ivory','Pocket game shell','Key','D pad','Screen','Tab'].includes(base))
    add(m,'console',base==='Game strap',.21,20,.032,.095);
   if(base==='Pennant')add(m,'pennant',true,.31,18,.045,.31);
   if(base==='Waist sling')add(m,'sling'+id,true,.16,27,.014,.19);
   if(e.studyPart==='Apron'){
    if(base==='Prayer slip')add(m,'slip',true,.235,20,.032,.225);
    else add(m,'banner',base==='Front banner',.19,25,.018,.19);
   }
  }
 }
 for(const a of groups.values())if(!a.root||!a.ring.length)throw Error('Missing support '+a.key);
 const blend=new M(),tmp=new M(),u=new V(),w=new V(),axis=new V(),delta=new V();
 function skin(piece,i){
  const {m,g}=piece,sk=m.skeleton,{skinWeight,skinIndex}=g.attributes;
  let bones=matrices.get(sk);
  if(!bones){bones=[];matrices.set(sk,bones)}
  const dst=blend.elements;dst.fill(0);
  for(let j=4*i;j<4*i+4;j++){
   const weight=skinWeight.array[j];if(!weight)continue;
   const k=skinIndex.array[j];
   const b=bones[k]??=new M().multiplyMatrices(sk.bones[k].matrixWorld,sk.boneInverses[k]);
   for(let l=0;l<16;l++)dst[l]+=weight*b.elements[l];
  }
  return blend.multiply(m.bindMatrix);
 }
 let outfit,drawn=false;
 function restore(){
  if(!drawn)return;
  for(const {g,p,rest,normal} of pieces){
   p.array.set(rest);p.needsUpdate=true;
   g.attributes.normal.array.set(normal);g.attributes.normal.needsUpdate=true;
  }
  drawn=false;
 }
 return {groups,pieces,hairNodes:hair,restore,
  advance(dt){
   const signature=JSON.stringify([...asset.outfit]);
   if(signature!==outfit)dt=-1;
   outfit=signature;matrices.clear();
   const frame=head.matrix(),inverse=new THREE.Matrix3().setFromMatrix4(tmp.copy(frame).invert());
   axis.set(0,-1,0).transformDirection(frame);
   for(const h of hair){
    h.bob.step(u.copy(h.point).applyMatrix4(frame),axis,dt);
    h.local.copy(h.bob.x).applyMatrix3(inverse);
   }
   for(const a of groups.values()){
    const {root,ring,origin,bob,length,q}=a;
    origin.setScalar(0);axis.setScalar(0);
    for(const i of ring){
     const f=skin(root,i);
     origin.add(u.fromBufferAttribute(a.bind,i).applyMatrix4(f));
     axis.add(u.set(0,-1,0).transformDirection(f));
    }
    origin.divideScalar(ring.length);axis.normalize();
    bob.step(u.copy(origin).addScaledVector(axis,length),axis,dt);
    q.setFromUnitVectors(axis,w.copy(axis).addScaledVector(bob.x,1/length).normalize());
    if(a.tail){
     const b=a.tail;
     b.pivot.copy(origin).addScaledVector(axis,b.joint);
     axis.applyQuaternion(q);
     u.copy(origin).addScaledVector(axis,length);
     b.bob.step(u,axis,dt);
     b.q.setFromUnitVectors(axis,w.copy(axis).addScaledVector(b.bob.x,1/(length-b.joint)).normalize());
    }
   }
  },
  hair(p){
   const left=S(-.085,.085,p.x),front=S(-.087,.056,p.z);
   return delta.copy(hair[0].local).lerp(hair[1].local,front)
    .lerp(w.copy(hair[2].local).lerp(hair[3].local,front),left);
  },
  draw(){
   for(const piece of pieces){
    const {g,m,p,rest,normal,group:a,fade}=piece;
    if(!m.visible){rest.set(p.array);normal.set(g.attributes.normal.array);continue}
    rest.set(p.array);normal.set(g.attributes.normal.array);
    for(let i=0;i<p.count;i++){
     const t=fade?S(0,fade,a.top-p.getY(i)):1;
     if(!t)continue;
     const f=skin(piece,i);
     if(Math.abs(f.determinant())<1e-9)throw Error('Singular skin '+m.name);
     u.fromBufferAttribute(p,i).applyMatrix4(f).sub(a.origin);
     w.copy(u).applyQuaternion(a.q);
     u.lerp(w,t).add(a.origin);
     if(a.tail){
      const b=a.tail,d=a.top-p.getY(i);
      const follow=S(b.joint*.65,b.joint*1.35,d);
      if(follow){
       delta.copy(b.pivot).sub(a.origin).applyQuaternion(a.q).add(a.origin);
       w.copy(u).sub(delta).applyQuaternion(b.q).add(delta);
       u.lerp(w,follow);
      }
     }
     u.applyMatrix4(f.invert());
     p.setXYZ(i,u.x,u.y,u.z);
    }
    p.needsUpdate=true;g.computeVertexNormals();
   }
   drawn=true;
  },
  dispose(){
   restore();
   for(const {m,g,source} of pieces){if(g!==source){if(m.geometry===g)m.geometry=source;g.dispose()}}
  }
 };
}
