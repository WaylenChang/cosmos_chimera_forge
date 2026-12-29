// Capture both sockets in the moving torso frame. Interpolating shoulder,
// elbow and wrist rotations independently can turn a long grip end over end.
function hands820(v){
 const chest=v.bones.get('UpperChest');
 chest.updateWorldMatrix(true,false);
 const inv=chest.matrixWorld.clone().invert(),rot=chest.getWorldQuaternion(new THREE.Quaternion()).invert();
 const side=d=>{
  const [a,b,h]=['UpperArm','LowerArm','Hand'].map(k=>v.bones.get(d+k));
  const local=o=>o.getWorldPosition(new THREE.Vector3()).applyMatrix4(inv);
  return {p:local(h),e:local(b),c:h.quaternion.clone(),a:a.quaternion.clone(),b:b.quaternion.clone(),
   q:rot.clone().multiply(h.getWorldQuaternion(new THREE.Quaternion()))};
 };
 return {Left:side('Left'),Right:side('Right')};
}

function firearm820(v,mix,main,other){
 mix.stable820=true;mix.endClip820=v.clip;
 const chest=v.bones.get('UpperChest'),w=blend812(mix.u820);
 const from=mix.start820,to=mix.goal820;
 const q=chest.getWorldQuaternion(new THREE.Quaternion());
 const mid=hands=>hands.Left.p.clone().lerp(hands.Right.p,.5);
 const target=mid(from).lerp(mid(to),w);
 const pulse=4*w*(1-w);
 target.z+=.132*pulse;
 target.x-=.031*pulse;
 target.applyMatrix4(chest.matrixWorld);
 main.turn.copy(q).multiply(from.Right.q.clone().slerp(to.Right.q,w));
 {
  const yaw=new THREE.Vector3(0,1,0).applyQuaternion(q);
  main.turn.premultiply(new THREE.Quaternion().setFromAxisAngle(yaw,.32*pulse));
 }
 const local=new THREE.Vector3(),turn=new THREE.Quaternion();
 mix.socket814.decompose(local,turn,new THREE.Vector3());
 local.applyQuaternion(main.turn);
 main.target.copy(target).addScaledVector(local,-.5);
 other.target.copy(target).addScaledVector(local,.5);
 other.turn.copy(main.turn).multiply(turn);
 for(const [arm,side] of [[main,'Right'],[other,'Left']]){
  arm.pole819=from[side].e.clone().lerp(to[side].e,w).applyMatrix4(chest.matrixWorld).sub(arm.s);
  if(arm===other){
   // Pull the elbow away from the palm as the stock rotates across the chest.
   const bias=new THREE.Vector3(.045,-.070,-.065).applyQuaternion(q);
   bias.addScaledVector(new THREE.Vector3(0,1,0).applyQuaternion(arm.turn),-.13);
   arm.pole819.addScaledVector(bias,pulse);
  }
  arm.weight819=1;
 }
}

// Resolve pronation along the forearm instead of winding the wrist through
// a full turn. This axial rotation leaves the elbow, wrist and socket fixed.
function roll820(mix,b,c,turn){
 const side=c.name.startsWith('Left')?'Left':'Right';
 const q=mix.start820[side].c.clone().slerp(mix.goal820[side].c,blend812(mix.u820));
 const relative=b.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(turn).multiply(q.invert());
 const axis=c.position.clone().normalize();
 const d=axis.x*relative.x+axis.y*relative.y+axis.z*relative.z;
 const twist=new THREE.Quaternion(axis.x*d,axis.y*d,axis.z*d,relative.w).normalize();
 b.quaternion.multiply(twist);
 b.updateWorldMatrix(false,false);
}
