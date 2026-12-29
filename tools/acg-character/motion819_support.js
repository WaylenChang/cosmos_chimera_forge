// During heavy guard changes the support hand travels in weapon space.
// The grip is the same right-hand transform used by sequenceProp804.
function relay819(v,mix,action,u,w){
 const {pose,old,enter,sword}=mix.relay819;
 const x=THREE.MathUtils.clamp(action.time/action.getClip().duration,0,1)*(pose.length-1);
 const a=pose[Math.floor(x)],b=pose[Math.ceil(x)],f=x-Math.floor(x);
 const p=new THREE.Vector3().fromArray(a).lerp(new THREE.Vector3().fromArray(b),f);
 const r=new THREE.Quaternion().fromArray(a,3).slerp(new THREE.Quaternion().fromArray(b,3),f);
 const one=new THREE.Vector3(1,1,1);
 const weapon=v.clone.matrixWorld.clone().multiply(new THREE.Matrix4().compose(p,r,one));
 const next=weapon.clone().invert().multiply(mix.support814.matrixWorld);
 const held=mix.authored.clone().multiply(weapon);
 held.decompose(p,r,one);
 p.lerp(mix.grip.position,1-w);
 r.slerp(mix.grip.rotation,1-w);
 held.compose(p,r,one);

 const first=new THREE.Vector3(),last=new THREE.Vector3();
 const q0=new THREE.Quaternion(),q1=new THREE.Quaternion();
 (enter?old:next).decompose(first,q0,one);
 (enter?next:old).decompose(last,q1,one);
 const t=enter?u:1-u,k=blend812(t);
 const ease=(lo,hi)=>blend812(THREE.MathUtils.clamp((t-lo)/(hi-lo),0,1));
 const start=Math.atan2(first.z,first.x),end=Math.atan2(last.z,last.x);
 const sweep=end-start;
 const shortest=Math.atan2(Math.sin(sweep),Math.cos(sweep));
 // Clear the crossguard before advancing up the near, unsharpened face.
 // On shafts keep the wrist at its grip radius except for a hand exchange.
 const az=start+(sword?sweep*ease(0,.61):shortest*k);
 const arc=16*t*t*(1-t)*(1-t);
 const lift=sword ? .093 : (v.clip.name.includes('banner_2h') ? .086 : 0);
 mix.relay819.phase=t;
 const radius=THREE.MathUtils.lerp(Math.hypot(first.x,first.z),Math.hypot(last.x,last.z),k)+lift*arc;
 const y=THREE.MathUtils.lerp(first.y,last.y,sword?ease(.27,.96):k);
 first.set(radius*Math.cos(az),y,radius*Math.sin(az));
 q0.slerp(q1,sword?ease(.04,.78):k);
 mix.socket814.copy(held).multiply(new THREE.Matrix4().compose(first,q0,one));
}

// Raise the hilt clear of the knee, then open the elbows to clear the ribs.
// Use the moving chest frame, even when the entry stride is turned sideways.
function lift819(v,mix,main,other){
 const {phase:t}=mix.relay819;
 const ease=(lo,hi)=>blend812(THREE.MathUtils.clamp((t-lo)/(hi-lo),0,1));
 const strength=ease(.11,.32)*(1-ease(.66,.86));
 const point=name=>v.bones.get(name).getWorldPosition(new THREE.Vector3());
 const chest=point('Chest').lerp(point('Neck'),.6);
 const orient=v.bones.get('UpperChest').getWorldQuaternion(new THREE.Quaternion());
 const mid=main.target.clone().lerp(other.target,.5);
 const goal=new THREE.Vector3(-.048,-.060,.265).applyQuaternion(orient).add(chest);
 // Clear the rising knee with the pommel on the way back to a sprint.
 if(v.clip.name==='chr_adv_sword_2h_run'){
  const rise=ease(.36,.56)*(1-ease(.65,.81));
  goal.addScaledVector(new THREE.Vector3(.105,.097,.039).applyQuaternion(orient),rise);
 }
 const delta=goal.sub(mid).multiplyScalar(strength);
 for(const arm of [main,other]){
  arm.target.add(delta);
  arm.pole819=new THREE.Vector3(arm===main?-1.12:1.15,-1,-.35).applyQuaternion(orient);
  arm.weight819=strength;
 }
}
