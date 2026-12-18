"use strict";
(()=>{
 const V=THREE.Vector3,Q=THREE.Quaternion,wrapped=sampleMotion;
 const states=new WeakMap(),memory=Symbol('hairCarry'),snapshot=snapshotPose;
 snapshotPose=function(v,camera){
  const pose=snapshot(v,camera),s=states.get(v);
  if(camera&&s)pose[memory]={offset:s.offset.clone(),rate:s.rate.clone()};
  return pose;
 };
 function create(v){
  const carry=v.transition?.[memory]??v.bridge?.source?.[memory];
  const s={offset:carry?.offset||new V(),rate:carry?.rate||new V(),locks:[],pieces:[],owned:new Map(),last:[]};
  for(const [name,b] of v.bones){
   if(/^(Swing_(HairLock|TiedHair|Fringe|Temple|Nape)|Leaf(Outer|Temple)|Rain_\d+_(root|tip))/.test(name)){
    s.locks.push([b,/tip/i.test(name)?1:.48]);
   }
  }
  if(!s.locks.length&&v.bones.has('Section0LowerArmR')){
   for(const {mesh,layer} of v.meshes){
    if(layer!=='hair'||!/tuft|flare|fringe|wisp|strand|curl|sweep|nape|temple|tussle|sideburn/i.test(mesh.name))continue;
    s.pieces.push(mesh);
   }
  }
  v.hairDispose=()=>{for(const g of s.owned.values())g.dispose()};
  states.set(v,s);
  return s;
 }
 function bend(s,mesh,amount){
  let g=mesh.geometry;
  if(!g.userData.freeEnd){
   if(!s.owned.has(g)){
    const source=g,copy=g.clone(),p=copy.attributes.position;
    let lo=Infinity,hi=-Infinity;
    for(let i=0;i<p.count;i++){lo=Math.min(lo,p.getY(i));hi=Math.max(hi,p.getY(i))}
    const u=new Float32Array(p.count);
    for(let i=0;i<p.count;i++){
     const f=(p.getY(i)-lo)/Math.max(.0001,hi-lo);
     const t=/tuft|tussle|flare/i.test(mesh.name)?f:1-f;
     u[i]=t*t*Math.min(.05,hi-lo);
    }
    copy.userData={...source.userData,freeEnd:{source,u}};
    s.owned.set(source,copy);
   }
   mesh.geometry=g=s.owned.get(g);
  }
  const {source,u}=g.userData.freeEnd,a=g.attributes.position,b=source.attributes.position;
  for(let i=0;i<a.count;i++)a.setXYZ(i,b.getX(i)-u[i]*amount.z,b.getY(i),b.getZ(i)+u[i]*amount.x);
  a.needsUpdate=true;
 }
 sampleMotion=function(v,t){
  if(!window.inFitting)return window.baseMotion(v,t);
  const s=states.get(v)||create(v);
  for(const [b,q] of s.last)b.quaternion.copy(q);
  s.last=[];
  const res=window.trial?.v===v||v.hold?wrapped(v,t):window.baseMotion(v,t);
  const head=v.bones.get('Head');
  if(!head)return res;
  const q=head.getWorldQuaternion(new Q()),p=head.getWorldPosition(new V()),dt=t-s.time;
  if(dt>1e-6&&dt<.16){
   const rot=s.q.clone().invert().multiply(q).normalize();
   const vel=p.clone().sub(s.p).applyQuaternion(q.clone().invert()).divideScalar(dt);
   const target=new V(-vel.z*.12+vel.y*.09,0,vel.x*.12).addScaledVector(new V(rot.x,rot.y,rot.z),-.032*Math.sign(rot.w)/dt);
   target.clampLength(0,.105);
   const n=Math.ceil(dt*120),h=dt/n;
   for(let i=0;i<n;i++){
    s.rate.addScaledVector(target.clone().sub(s.offset),580*h).multiplyScalar(Math.exp(-30*h));
    s.offset.addScaledVector(s.rate,h).clampLength(0,.115);
   }
  }else if(dt<0||dt>=.16){s.offset.setScalar(0);s.rate.setScalar(0)}
  s.q=q;s.p=p;s.time=t;
  const enabled=$('hair39')?.checked;
  const a=enabled?s.offset.clone():new V();
  if(/run|jump/.test(v.clip.name)&&s.locks.length)a.multiplyScalar(.28);
  for(const [b,gain] of s.locks){
   s.last.push([b,b.quaternion.clone()]);
   const basis=b.parent.getWorldQuaternion(new Q()).invert().multiply(q);
   const axis=a.clone().applyQuaternion(basis);
   b.quaternion.premultiply(new Q().setFromAxisAngle(axis.clone().normalize(),gain*axis.length())).normalize();
  }
  for(const m of s.pieces)if(m.visible)bend(s,m,a);
  v.hair39={bones:s.locks.length,pieces:s.pieces.length,angle:a.length()};
  return res;
 };
})();
