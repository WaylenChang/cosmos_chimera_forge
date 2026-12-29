// Open the support grip, leave the shaft, and recover before bearing load.
// Restore the unmodified finger channels on the next mixer evaluation.
function openBanner820(v,mix,weight){
 if(!mix.bannerDigits820){
  const skin=v.skeletons.values().next().value;
  const fingers=[];
  for(const [i,bone] of skin.bones.entries()){
   if(!/^Left(Thumb|Index|Middle|Ring|Little)(Proximal|Intermediate|Distal)$/.test(bone.name))continue;
   const parent=skin.bones.indexOf(bone.parent);
   const bind=skin.boneInverses[parent].clone().multiply(skin.boneInverses[i].clone().invert());
   const q=new THREE.Quaternion();
   bind.decompose(new THREE.Vector3(),q,new THREE.Vector3());
   fingers.push([bone,q,bone.name.startsWith('LeftThumb') ? .33 : .61]);
  }
  if(fingers.length!==15)throw Error('Incomplete support hand');
  mix.bannerDigits820=fingers;
 }
 const stored=v.legs813??=[];
 for(const [bone,bind,fraction] of mix.bannerDigits820){
  stored.push([bone,bone.quaternion.clone()]);
  bone.quaternion.slerp(bind,weight*fraction);
 }
}

// Move the grip pair as one when the support hand slides up the axe.
// The banner changes sides, so the support hand has to clear the primary.
function shaft820(v,mix,main,other){
 const name=v.clip.name,banner=name.includes('banner_2h');
 if(!banner&&!name.includes('axe_'))return;
 const t=mix.relay819.phase, arc=16*t*t*(1-t)*(1-t);
 if(banner){
  const frame=main.turn.clone().multiply(mix.grip.rotation);
  const delta=other.w.clone().sub(other.target).multiplyScalar(.5*arc);
  other.target.add(delta);
  other.target.addScaledVector(new THREE.Vector3(.093,.171,-.049).applyQuaternion(frame),arc);
  main.target.addScaledVector(delta,.40);
  const reach=new THREE.Vector3(.039,0,.055).applyQuaternion(v.bones.get('UpperChest').getWorldQuaternion(new THREE.Quaternion()));
  other.target.addScaledVector(reach,arc);
  main.target.addScaledVector(reach,arc);
  const slide=blend812(THREE.MathUtils.clamp((t-.50)/.18,0,1));
  main.target.addScaledVector(new THREE.Vector3(0,0,.095).applyQuaternion(frame),slide*arc);
  // Tip the pennant away from the forehead as it passes upright.
  const roll=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0).applyQuaternion(frame),.17*arc);
  main.turn.premultiply(roll);
  const loose=1-(1-arc)**3;
  other.turn.slerp(other.c.getWorldQuaternion(new THREE.Quaternion()),loose);
  openBanner820(v,mix,1-(1-arc)**5);
 }else{
  const delta=other.w.clone().sub(other.target).multiplyScalar(.55*arc);
  other.target.add(delta);
  main.target.add(delta);
 }
}
