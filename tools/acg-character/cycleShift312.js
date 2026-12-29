 // Rebase the last physical state at a root-motion loop. Do not subtract
 // normal motion within the tick or reinterpret a seek as a loop.
 function cycleShift312(view,prior,time,dt){
  const clip=view.clip,root=view.root;
  if(!root?.parent||!(dt>0&&dt<=.16)||!(clip?.duration>0))return null;
  const d=clip.duration;
  if(Math.floor(time/d)===Math.floor(prior/d)&&time>=prior)return null;
  const track=clip.tracks.find(t=>t.name===root.name+'.position');
  if(!track||track.getValueSize()!==3)return null;
  const x=track.values;
  const shift=new THREE.Vector3().fromArray(x,0).sub(new THREE.Vector3().fromArray(x,x.length-3));
  shift.applyMatrix3(new THREE.Matrix3().setFromMatrix4(root.parent.matrixWorld));
  // Use the same discontinuity distance as the material supports.
  return shift.lengthSq()>.35*.35?shift:null;
 }
