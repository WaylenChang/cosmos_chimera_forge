function lift819(v,mix,main,other){
 const {phase:t}=mix.relay819;
 const ease=(lo,hi)=>blend812(THREE.MathUtils.clamp((t-lo)/(hi-lo),0,1));
 const strength=ease(.015,.37)*(1-ease(.59,.98));
 const point=name=>v.bones.get(name).getWorldPosition(new THREE.Vector3());
 const chest=point('Chest').lerp(point('Neck'),.6);
 const orient=v.bones.get('UpperChest').getWorldQuaternion(new THREE.Quaternion());
 const mid=main.target.clone().lerp(other.target,.5);
 const goal=new THREE.Vector3(-.048,-.060,.265).applyQuaternion(orient).add(chest);
 // Clear the rising knee with the pommel on the way back to a sprint.
 if([v.clip.name,mix.old.getClip().name].some(k=>/_(run|sneak)$/.test(k))){
  const rise=ease(.18,.56)*(1-ease(.61,.94));
  goal.addScaledVector(new THREE.Vector3(.008,.043,.045).applyQuaternion(orient),rise);
 }
 const delta=goal.sub(mid).multiplyScalar(strength);
 for(const arm of [main,other]){
  arm.target.add(delta);
  arm.pole819=new THREE.Vector3(arm===main?-1.12:1.15,-1,-.35).applyQuaternion(orient);
  arm.weight819=strength;
 }
}
