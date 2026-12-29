// The bow's long hand separation amplifies a local quaternion branch change.
// Blend the hand frame and its string socket as one rigid assembly.
function other820(v,mix,main,other){
 const before=window.armed803.menu[mix.old.getClip().name],after=window.armed803.menu[v.clip.name];
 if(after?.camera!==446||before?.stem!==after.stem)return;
 const defensive=r=>['guard','block','parry'].includes(r.mode);
 if(defensive(before)===defensive(after))return;
 const k=1-mix.old.getEffectiveWeight();
 mix.stable820=true;mix.endClip820=v.clip;
 const first=mix.bow820??={p:main.w.clone(),q:main.turn.clone()};
 const unit=new THREE.Vector3(1,1,1);
 mix.authored.clone().invert().decompose(main.target,main.turn,unit);
 main.target.lerp(first.p,1-k);
 main.turn.slerp(first.q,1-k);
 // Roll around the line of both hands to carry the lower limb past the
 // advancing thigh. Move both hands together so the draw never changes.
 const arc=4*k*(1-k);
 const axis=new THREE.Vector3().setFromMatrixPosition(mix.socket814).applyQuaternion(main.turn).normalize();
 main.turn.premultiply(new THREE.Quaternion().setFromAxisAngle(axis,.70*arc));
 main.turn.premultiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(-.22*arc,-.10*arc,0)));
 main.target.x-=.03*arc;
 main.target.z+=.06*arc;
 const world=new THREE.Matrix4().compose(main.target,main.turn,unit).multiply(mix.socket814);
 world.decompose(other.target,other.turn,unit);
 for(const arm of [main,other]){
  const forward=new THREE.Vector3(0,1,0).applyQuaternion(arm.turn);
  const side=arm===main?1:-1;
  arm.pole819=new THREE.Vector3(.65*side,-.95,-.40).addScaledVector(forward,-1.9);
  arm.weight819=blend812(Math.min(1,Math.min(k,1-k)*5));
 }
}

// A rotating destination can cross the quaternion hemisphere during a
// fade. Use the arrival sample to choose a single continuous IK seed.
function seed820(mix,a,b){
 if(!mix.stable820)return;
 const side=a.name.startsWith('Left')?'Left':'Right';
 const k=1-mix.old.getEffectiveWeight();

 const goals=mix.seed820??={};
 for(const [bone,key] of [[a,'a'],[b,'b']]){
  const start=mix.start820[side][key];
  if(!goals[bone.name]){
   const track=mix.endClip820?.tracks.find(t=>t.name.endsWith(bone.name+'.quaternion'));
   if(track)goals[bone.name]=new THREE.Quaternion().fromArray(track.createInterpolant().evaluate(mix.span));
  }
  bone.quaternion.copy(start).slerp(goals[bone.name]??mix.end820[side][key],k);
  bone.updateWorldMatrix(false,true);
 }
}
