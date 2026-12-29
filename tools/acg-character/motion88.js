// All components use world axes. Rotation around the hips belongs to
// the relative term, including its centripetal and tangential acceleration.
function motion88(){
 const V=THREE.Vector3, last=new V(),base=new V(),relative=new V();
 const actorV=new V(),localV=new V(),actorA=new V(),localA=new V();
 const velocity=new V(),acceleration=new V(),load=new V(),next=new V();
 let ready=false,prior=0;
 return {actorV,localV,actorA,localA,velocity,acceleration,load,
  sample(point,origin,dt){
   if(ready&&dt===0&&last.distanceToSquared(point)<1e-12&&base.distanceToSquared(origin)<1e-12)return 0;
   const reset=!ready||!(dt>1e-5&&dt<=.16)||last.distanceTo(point)>.45;
   function update(position,old,v,a){
    if(reset)v.setScalar(0);
    else next.subVectors(position,old).divideScalar(dt);
    if(reset||!prior)a.setScalar(0);
    else a.subVectors(next,v).multiplyScalar(2/(dt+prior));
    if(!reset)v.copy(next);
    old.copy(position);
   }
   update(origin,base,actorV,actorA);
   update(last.subVectors(point,origin),relative,localV,localA);
   last.copy(point);ready=true;prior=reset?0:dt;
   velocity.addVectors(actorV,localV);
   acceleration.addVectors(actorA,localA);
   // Estimated linear drag against still air, in inverse seconds.
   load.set(0,-9.81,0).sub(acceleration).addScaledVector(velocity,-.65);
   return reset?-1:1;
  }};
}
function support88(view){
 const hips=view.meshes.find(({mesh})=>mesh.isSkinnedMesh).mesh.skeleton.bones.find(b=>b.name==='Hips');
 if(!hips)throw Error('Missing garment root');
 const origin=new THREE.Vector3();
 return (rate,limit)=>bob88(rate,limit,()=>origin.setFromMatrixPosition(hips.matrixWorld));
}
function bob88(rate,limit,origin){
 const V=THREE.Vector3,x=new V(),v=new V(),force=new V(),motion=motion88();
 return {x,v,force,...motion,step(point,axis,dt){
  const action=motion.sample(point,origin(),dt);
  if(!action)return;
  const reset=action<0;
  if(reset)v.setScalar(0);
  force.copy(motion.load);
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
