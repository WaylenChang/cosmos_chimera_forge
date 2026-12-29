// The user queue contains only authored steps. A physical tick can also
// request an intermediate reach while the owner clip holds its grip sample.
const exchanges805=GESTURES805;
const data805=EQUIPMENT805;
const equipment805=Object.fromEntries(Object.entries(data805.clips).map(([name,stem])=>[name,data805.profiles[stem]]));
const ease805=(from,to,x)=>smoothMotion(Math.max(0,Math.min(1,(x-from)/(to-from))));
const manual805=new Set(['chr_weapon_draw','chr_weapon_sheathe','chr_moveset_switch','chr_moveset_forced_switch']);
function route805(view,target){
 const prev=view.clip.name,from=equipment805[prev],to=equipment805[target];
 if(view.exchange805?.kind==='draw')return 'resume';
 if(view.exchange805?.kind==='sheathe')return to?'draw':null;
 if(manual805.has(prev)||manual805.has(target)||from?.id===to?.id)return null;
 return from?'sheathe':'draw';
}
function gesture805(v,kind,tool){
 // Reuse the original steps, spine, head and both shoulders. Only the
 // forearm paths, grip and release need to vary by load and occupied hand.
 const library=v.exchangeClips805??=new Map();
 const cacheKey=[kind,tool.right,tool.left].join('/');
 let cached=library.get(cacheKey);
 if(!cached){
  const source=[...asset.actualClips.values()].find(c=>c.name==='chr_weapon_'+kind);
  const curves=exchanges805[kind],grips=[];
  let arms=0;
  const tracks=source.tracks.map(track=>{
   const match=/^(Right|Left)(UpperArm|LowerArm|Hand|(?:Index|Middle|Ring|Little|Thumb).+)\.quaternion$/.exec(track.name);
   if(!match)return track;
   const side=match[1],part=match[2],bone=side+part;
   const reach=side==='Right'?tool.right:tool.left;
   const path=track.clone(),keys=curves[reach][bone];
   if(keys){
    if(keys.length!==path.values.length)throw Error('Unmatched arm timestamps '+bone);
    const a=new THREE.Quaternion(),b=new THREE.Quaternion();
    for(let j=0;j<track.times.length;j++){
     const at=track.times[j]/source.duration,u=kind==='draw'?at:1-at;
     a.fromArray(track.values,4*j).slerp(b.fromArray(keys,4*j),ease805(0,.30,u)).normalize().toArray(path.values,4*j);
    }
    arms++;
   }else grips.push({track,path,bone,reach,hand:part==='Hand'});
   return path;
  });
  if(arms!==4||grips.length!==32)throw Error('Unexpected 623 hand channels '+arms+'/'+grips.length);
  const clip=new THREE.AnimationClip('transfer_'+cacheKey,source.duration,tracks);
  cached={clip,grips};library.set(cacheKey,cached);
 }
 // Each action owns its interpolants. The immutable GLB stays untouched.
 const q=new THREE.Quaternion(),unit=new THREE.Quaternion();
 for(const {track,path,bone,reach,hand} of cached.grips){
  const wrist=v.bones.get(bone).quaternion;
  for(let j=0;j<track.times.length;j++){
   const at=track.times[j]/cached.clip.duration,u=kind==='draw'?at:1-at;
   q.fromArray(track.values,4*j);
   if(hand)q.slerp(unit,ease805(0,.29,u)).slerp(wrist,ease805(.42,.87,u));
   else q.slerp(wrist,ease805(reach==='assist' ? .52 : .18,reach==='assist' ? .87 : .42,u));
   q.normalize().toArray(path.values,4*j);
  }
 }
 return cached.clip;
}

function finish805(v,keepNeutral=false){
 const e=v.exchange805;
 if(!e)return;
 for(const [material,state] of e.materials)Object.assign(material,state);
 for(const [object,state] of e.world){
  state.local.decompose(object.position,object.quaternion,object.scale);
  object.updateWorldMatrix(true,true);
 }
 e.bare?.stop();
 if(keepNeutral){
  // Retain the neutral end of the actual stow as the outgoing mixer action.
  e.owner.stop();
  e.reach.setEffectiveWeight(1);e.reach.paused=true;
  v.beforeStow805=v.clip;
  v.clip=e.reach.getClip();
 }else{
  e.reach.stop();
  e.owner.paused=false;e.owner.enabled=true;e.owner.setEffectiveWeight(1);
 }
 delete v.exchange805;
 v.sequenceProp=sequenceProp804;
 const caption=v.tile.querySelector("figcaption");
 caption.textContent=motionDisplayName(e.owner.getClip());caption.title=e.owner.getClip().name;
}

function transfer805(v,request,t){
 const {kind,key}=request;
 const hadStow=v.exchange805?.kind==='sheathe';
 const prev=v.clip;
 finish805(v,hadStow);
 if(kind==='resume'){v.sequenceStart=t;return}
 const drawing=kind==='draw';
 const old=v.mixer.existingAction(v.clip);
 const clip=drawing?asset.actualClips.get(key):prev;
 const tool=equipment805[clip.name];
 if(!tool||v.sequenceMix||v.gait427)throw Error('Invalid equipment boundary '+clip.name);
 let bare=null;
 const fitted=[];
 if(drawing){
  // Unarmed fitting may have separated the hands after mixer evaluation.
  // Carry just that correction out with the previous action.
  for(const [bone,[q,p]] of v.restore40b||[]){
   fitted.push({bone,turn:q.clone().invert().multiply(bone.quaternion),shift:bone.position.clone().sub(p)});
  }
  bare=old;old.paused=true;old.setEffectiveWeight(0);
  delete v.beforeStow805;
  v.clip=clip;
  state.motion=v.id=v.tile.dataset.motion=key;
  window.playback96.sequenceSelected(prev,clip,key);
 }
 const owner=v.mixer.clipAction(clip);
 if(drawing)owner.reset().setLoop(THREE.LoopOnce,1).play();
 owner.clampWhenFinished=true;
 owner.enabled=true;owner.paused=true;owner.setEffectiveWeight(1);
 v.mixer.update(0);
 const inverse={};
 for(const side of ['Right','Left']){
  const hand=v.bones.get(side+'Hand');
  hand.updateWorldMatrix(true,false);
  inverse[side]=hand.matrixWorld.clone().invert();
 }
 const pose=gesture805(v,kind,tool);
 const reach=v.mixer.clipAction(pose).reset().setLoop(THREE.LoopOnce,1).play();
 reach.paused=true;reach.clampWhenFinished=true;
 const label=(drawing?'拔武':'收武')+' · '+tool.title;
 const caption=v.tile.querySelector('figcaption');
 caption.textContent=label;caption.title='chr_weapon_'+kind;
 v.exchange805={kind,label,tool,owner,bare,reach,inverse,fitted,hadStow,duration:tool.frames/30,
  materials:new Map(),world:new Map(),opacity:0};
 v.sequenceStart=t;v.sequenceProp=transferProps805;
}
function sampleTransfer805(v,t){
 const e=v.exchange805,phase=Math.min(1,Math.max(0,(t-v.sequenceStart)/e.duration));
 const u=e.kind==='draw'?phase:1-phase;
 const ready=ease805(.47,1,u);
 const bare=e.bare?1-ease805(0,e.hadStow ? .20 : .40,u):0;
 e.opacity=ease805(.29,.59,u);
 e.owner.paused=true;e.owner.setEffectiveWeight(ready);
 e.bare?.setEffectiveWeight(bare);
 e.reach.setEffectiveWeight(1-ready-bare);
 e.reach.time=e.reach.getClip().duration*phase;
 v.mixer.update(0);
 if(bare&&e.fitted.length){
  const delta=new THREE.Quaternion();
  for(const {bone,turn,shift} of e.fitted){
   v.restore40b.set(bone,[bone.quaternion.clone(),bone.position.clone()]);
   bone.quaternion.multiply(delta.identity().slerp(turn,bare));
   bone.position.addScaledVector(shift,bare);
  }
 }
}
function enterBare805(v){
 // Fade in the unarmed pose correction with the incoming mixer weight.
 const old=v.sequenceMix?.old;
 if(!old||!v.restore40b?.size)return;
 const w=old.getEffectiveWeight();
 for(const [bone,[q,p]] of v.restore40b){
  bone.quaternion.slerp(q,w);
  bone.position.lerp(p,w);
 }
 v.clone.updateMatrixWorld(true);
}
function transferProps805(v){
 const e=v.exchange805;
 if(!e)return;
 // Only equipment tagged by the mounted player participates. Keep both
 // grips and all subparts together. Socket children already follow the hand.
 const root=v.clone;
 if(e.primary!==v.studioProp||!e.bound){
  e.bound=true;e.primary=v.studioProp;
  const objects=new Set();
  for(const node of [root,v.bones.get('RightHand'),v.bones.get('LeftHand')]){
   for(const child of node.children)if(child.userData.prop431&&child!==v.forward794)objects.add(child);
  }
  if(v.studioProp)objects.add(v.studioProp);
  for(const object of objects){
   object.traverse(o=>{
    if(!o.material)return;
    for(const m of Array.isArray(o.material)?o.material:[o.material]){
     if(!e.materials.has(m))e.materials.set(m,{opacity:m.opacity,transparent:m.transparent,depthWrite:m.depthWrite,visible:m.visible});
    }
   });
   if(object.parent!==root||object.name==='Kit633target')continue;
   const side=e.tool.id==='bow'||/spool|weight|chain/i.test(object.name)?'Left':'Right';
   object.updateWorldMatrix(true,false);
   e.world.set(object,{side,local:object.matrix.clone(),grip:e.inverse[side].clone().multiply(object.matrixWorld)});
  }
 }
 for(const [material,state] of e.materials){
  material.visible=state.visible&&e.opacity>0;
  material.transparent=state.transparent||e.opacity<1;
  material.depthWrite=state.depthWrite&&e.opacity>=1;
  material.opacity=state.opacity*e.opacity;
 }
 if(!e.world.size)return;
 const parentInverse=root.matrixWorld.clone().invert();
 for(const [obj,{side,grip}] of e.world){
  const hand=v.bones.get(side+'Hand');
  hand.updateWorldMatrix(true,false);
  parentInverse.clone().multiply(hand.matrixWorld).multiply(grip).decompose(obj.position,obj.quaternion,obj.scale);
  obj.updateWorldMatrix(false,true);
 }
}
