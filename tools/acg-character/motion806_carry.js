// One reusable fitted kit per distinct source clip. The rig and materials are
// the original viewer's. Only the active instance of a weapon is attached.
const vec806=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const rot806=(x=0,y=0,z=0)=>new THREE.Quaternion().setFromEuler(new THREE.Euler(x,y,z,'YXZ'));
const pose806=(p,q)=>new THREE.Matrix4().compose(p,q,vec806(1,1,1));
const point806=m=>vec806().setFromMatrixPosition(m);
const turn806=m=>new THREE.Quaternion().setFromRotationMatrix(m);
const ease806=(a,b,t)=>{const x=Math.max(0,Math.min(1,(t-a)/(b-a)));return x*x*(3-2*x)};
function attach806(o,parent,m){
 if(o.parent!==parent)parent.add(o);
 o.matrix.copy(m);m.decompose(o.position,o.quaternion,o.scale);
 o.updateWorldMatrix(false,true);
}
function makeKit806(v,clip,tool){
 const right=new THREE.Group(),left=new THREE.Group(),root=new THREE.Group();
 const temp={clip,clone:root,bones:new Map([['RightHand',right],['LeftHand',left]]),
  mixer:{existingAction:()=>({time:0})}};
 placeStudio806(temp,asset.model.userData,0);
 temp.mixer=v.mixer;
 const items=[];
 for(const parent of [root,right,left])for(const o of [...parent.children]){
  if(!o.userData.prop431)continue;
  const socket=parent===right?'Right':parent===left?'Left':null;
  const shield=/shield/i.test(o.name)||o===temp.gear433?.Left;
  const main=o===temp.studioProp||socket||/spool/i.test(o.name);
  const side=socket||(tool.id==='bow'||/spool|weight|chain/i.test(o.name)?'Left':'Right');
  o.updateWorldMatrix(true,true);
  const part={o,side,shield,main:!!main,socket,local:o.matrix.clone(),visible:o.visible};
  items.push(part);parent.remove(o);
 }
 if(!items.length||!temp.studioProp)throw Error('Missing fitted kit '+clip.name);
 return {temp,tool,items,primary:temp.studioProp};
}
function fittings806(v,rack,kit,part){
 const tool=kit.tool,shield=part.shield,bow=tool.id==='bow';
 const high=shield||bow||tool.right==='back'||tool.right==='sling';
 const gun=tool.right==='sling'||/ranged|revolver/.test(tool.id);
 let side=part.side;
 // A second long gun can be picked up by the supporting forearm.
 if(high&&!shield&&!bow&&tool.right==='sling'&&rack.count.BackRight&&!rack.count.BackLeft&&
    !/blowgun|reload/.test(tool.id))side='Left';
 const key=(high?'Back':'Hip')+side;
 const lane=rack.count[key]||0;rack.count[key]=lane+1;
 const sign=side==='Right'?-1:1;
 const bone=v.bones.get(high?'UpperChest':'Hips');
 const pack=asset.outfit.get('pack')==='original';
 let p,q;
 if(shield){
  p=vec806(.305+lane*.15,-.069,-.151);
  q=rot806(0,Math.PI/2);
 }else if(bow){
  p=vec806(.261+lane*.11,.017,-.215);
  q=rot806(0,-Math.PI/2,.11);
 }else if(high){
  p=vec806(sign*((gun ? .38:.266)+lane*.104),gun ? .052:.09,gun?-.171:pack?-.217:-.157);
  q=gun?rot806(1.73,-sign*1.57):rot806(Math.PI+.21,0,-sign*.092);
 }else{
  p=vec806(sign*(.256+lane*.065),.152,-.078);
  q=gun?rot806(1.94,0):rot806(Math.PI+.39,0,-sign*.14);
 }
 const slot={side,sign,high,shield,bow,gun,bone,local:pose806(p,q)};
 // A leather keeper bridges the gap from the pack side or belt to the grip.
 const anchor=high?vec806(sign*(pack ? .147:.106),p.y-.043,pack?-.191:-.067):vec806(sign*.128,.105,-.065);
 const end=p.clone();end.y-=shield||bow?0:.047;
 const axis=end.clone().sub(anchor);
 const bracket=new THREE.Mesh(new THREE.BoxGeometry(axis.length,.033,.043),rack.leather);
 bracket.position.copy(anchor).lerp(end,.5);
 bracket.quaternion.setFromUnitVectors(vec806(1),axis.normalize());
 const cap=new THREE.Mesh(new THREE.BoxGeometry(.021,.045,.053),rack.brass);
 cap.position.copy(end);cap.quaternion.copy(bracket.quaternion);
 for(const m of [bracket,cap]){
  m.name='Keeper806';m.userData.prop431=true;bone.add(m);rack.keepers.push(m);
 }
 return slot;
}
function park806(kit){
 for(const p of kit.items){
  const {o,slot}=p;
  if(!slot){o.parent?.remove(o);continue}
  o.visible=p.visible;
  if(o===kit.temp.bow446?.rig)kit.temp.bow446.arrow.visible=false;
  attach806(o,slot.bone,slot.local);
 }
}
function free806(v){
 const rack=v.rack806;
 if(!rack)return;
 if(v.studioProp===rack.active?.primary){
  v.studioProp=null;v.studioPropId=undefined;v.gripClip=undefined;
 }
 for(const kit of rack.kits.values()){
  for(const {o} of kit.items)o.parent?.remove(o);
  clearGrip(kit.temp);
 }
 for(const m of rack.keepers){m.parent?.remove(m);m.geometry.dispose()}
 rack.leather.dispose();rack.brass.dispose();delete v.rack806;
}
function build806(v,queue){
 v.undo806=restore806;
 const rack=v.rack806={queue,kits:new Map(),slots:new Map(),count:{},keepers:[],
  leather:new THREE.MeshStandardMaterial({color:0x543331,roughness:.87}),
  brass:new THREE.MeshStandardMaterial({color:0xdaa951,metalness:.42,roughness:.46})};
 const table=window.playback96.equipment805;
 const candidates=new Set(queue.map(c=>table[c.name]?.id));
 for(const clip of queue){
  const tool=table[clip.name];
  if(!tool||rack.kits.has(clip.name)||candidates.size<2)continue;
  const kit=makeKit806(v,clip,tool);
  rack.kits.set(clip.name,kit);
  let slots=rack.slots.get(tool.id);
  if(!slots)rack.slots.set(tool.id,slots=new Map());
  for(const part of kit.items){
   if(!part.main||!part.visible)continue;
   const id=part.shield?'shield':part.side;
   if(!slots.has(id))slots.set(id,fittings806(v,rack,kit,part));
   part.slot=slots.get(id);
  }
  if(!slots.current){slots.current=kit;park806(kit)}
 }
 return rack;
}
function manage806(v,meta,time){
 const api=window.playback96;
 const queue=api?.queued806;
 if(!queue||v!==views[0]||!api.canSequence(v)||prop.value==='off'||!['body','dressed'].includes(state.layer)){
  free806(v);return false;
 }
 if(v.rack806?.queue!==queue){free806(v);clearGrip(v)}
 const rack=v.rack806||build806(v,queue);
 const kit=rack.kits.get(v.clip.name);
 if(kit!==rack.active){
  const prev=rack.active;
  if(prev){
   park806(prev);
   v.studioProp=null;v.studioPropId=undefined;v.gripClip=undefined;
  }
  rack.active=kit;
  if(kit){
   if(!prev){
    clearGrip(v);
    v.studioProp?.parent?.remove(v.studioProp);
   }
   const slots=rack.slots.get(kit.tool.id);
   if(slots.current!==kit)for(const {o} of slots.current.items)o.parent?.remove(o);
   slots.current=kit;
   for(const {o,local,socket,visible} of kit.items){
    o.visible=visible;
    attach806(o,socket?v.bones.get(socket+'Hand'):v.clone,local);
   }
   v.studioProp=kit.primary;v.studioPropId=kit.temp.studioPropId;
   v.gripClip=v.clip.name;
   if(combat794[v.clip.name])message.textContent=combat794[v.clip.name].label;
  }
 }
 if(!kit)return false;
 placeStudio806(kit.temp,meta,time);
 return true;
}
// Re-evaluate the fitted pose on every physical tick. The mixer owns these
// bones outside the reach, including after seek, replay or interruption.
function restore806(v){
 const prev=v.pose806;
 if(!prev)return;
 for(const [bone,q] of prev.bones)bone.quaternion.copy(q);
 for(const [o,parent,m,visible] of prev.parts){
  o.visible=visible;attach806(o,parent,m);
 }
 delete v.pose806;
}
function aimBone806(bone,wp,child,target){
 const from=child.getWorldPosition(vec806()).sub(wp).normalize();
 const to=target.clone().sub(wp).normalize();
 const q=new THREE.Quaternion().setFromUnitVectors(from,to).multiply(bone.getWorldQuaternion(rot806()));
 bone.quaternion.copy(bone.parent.getWorldQuaternion(rot806()).invert().multiply(q));
 bone.updateWorldMatrix(false,false);
}
function solve806(v,side,goal,turn,weight){
 const upper=v.bones.get(side+'UpperArm'),fore=v.bones.get(side+'LowerArm'),hand=v.bones.get(side+'Hand');
 for(const b of [upper,fore,hand])v.pose806.bones.push([b,b.quaternion.clone()]);
 const s=upper.getWorldPosition(vec806()),elbow=fore.getWorldPosition(vec806()),w=hand.getWorldPosition(vec806());
 const a=s.distanceTo(elbow),b=elbow.distanceTo(w);
 const delta=goal.clone().sub(s),r=Math.min(a+b-.002,Math.max(.08,delta.length()));
 const dir=delta.normalize(),d=(a*a-b*b+r*r)/(2*r);
 goal.copy(s).addScaledVector(dir,r);
 const pole=vec806(side==='Right'?-1:1,-.57,.01).applyQuaternion(v.bones.get('UpperChest').getWorldQuaternion(rot806()));
 const bend=elbow.clone().sub(s).normalize().lerp(pole,weight);
 bend.addScaledVector(dir,-bend.dot(dir));
 if(bend.lengthSq()<1e-5)bend.crossVectors(dir,vec806(0,0,1));
 const next=s.clone().addScaledVector(dir,d).addScaledVector(bend.normalize(),Math.sqrt(Math.max(0,a*a-d*d)));
 aimBone806(upper,s,fore,next);
 aimBone806(fore,next,hand,goal);
 hand.quaternion.copy(fore.getWorldQuaternion(rot806()).invert().multiply(turn));
 hand.updateWorldMatrix(false,true);
}
// Use a short chain of spheres along the solid weapon axis. Turn around
// the wrist to clear the head, torso and pack without changing the grip.
function guide806(v,p,grip,goal,turn,amount){
 const {slot,o}=p;
 if(amount<=0||slot.shield)return;
 const pack=asset.outfit.get('pack')==='original';
 const chest=v.bones.get('UpperChest'),az=chest.getWorldQuaternion(rot806());
 const center=(bone,x=0,y=0,z=0)=>v.bones.get(bone).localToWorld(vec806(x,y,z)).sub(goal);
 const obstacles=[
  [center('Head',0,.07,.015),.139],
  [center('UpperChest',0,.01,-.006),.173],
  [center('Chest'),.158],[center('Spine'),.144],[center('Hips'),.145]
 ];
 if(pack)for(const h of [-.12,.052]){
  obstacles.push([center('UpperChest',0,h,-.223),.209]);
 }
 const points=p.axis806??=[];
 if(!points.length){
  const gun=slot.gun;
  if(slot.bow)for(let i=-6;i<=6;i++)points.push(vec806(0,.102*i,-.058));
  else if(o.geometry){
   if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
   const {min,max}=o.geometry.boundingBox;
   const axis=gun?'z':'y';
   const count=Math.max(4,Math.ceil((max[axis]-min[axis])/.067));
   for(let i=0;i<=count;i++){
    const a=vec806(0,gun ? .084:0,0);
    a[axis]=min[axis]+(max[axis]-min[axis])*i/count;
    points.push(a);
   }
  }
 }
 const margin=slot.gun ? .059:.028;
 const outward=vec806(slot.sign,0,.12).applyQuaternion(az);
 const a=vec806(),d=vec806(),axis=vec806(),best=vec806(),rotation=rot806();
 for(let k=0;k<5;k++){
  let worst=.0001;
  for(const sample of points){
   a.copy(sample).applyMatrix4(grip).applyQuaternion(turn);
   const length=a.length();
   if(length<.071)continue;
   for(const [origin,r] of obstacles){
    d.copy(a).sub(origin);
    const depth=r+margin-d.length();
    if(depth<=worst)continue;
    d.normalize().addScaledVector(outward,.21);
    axis.crossVectors(a,d);
    if(axis.lengthSq()<1e-7)continue;
    worst=depth;
    best.copy(axis).normalize().multiplyScalar(Math.min(.106,depth/length*.81));
   }
  }
  if(worst<=.0001)break;
  const angle=best.length()*amount;
  turn.premultiply(rotation.setFromAxisAngle(best.normalize(),angle));
 }
}
function drive806(v){
 const e=v.exchange805,kit=v.rack806?.active;
 if(!e||!kit)return;
 const u=e.carry,engage=ease806(.015,.293,u),lift=ease806(.345,.64,u),settle=ease806(.64,1,u);
 const lock=engage*(1-settle);
 const frozen=v.pose806={bones:[],parts:[]};
 const chest=v.bones.get('UpperChest');
 const active=new Map();
 for(const p of kit.items){
  const {o,slot}=p;
  if(!slot)continue;
  o.updateWorldMatrix(true,false);
  const initial=o.matrix.clone();
  frozen.parts.push([o,o.parent,initial,o.visible]);
  const side=slot.side,hand=v.bones.get(side+'Hand');
  const grips=e.grips806??=new Map();
  if(!grips.has(o))grips.set(o,p.socket?initial:e.inverse[side].clone().multiply(o.matrixWorld));
  const grip=grips.get(o);
  const dock=slot.bone.matrixWorld.clone().multiply(slot.local);
  const wrist=dock.clone().multiply(grip.clone().invert());
  const goal=point806(wrist),turn=turn806(wrist);
  const origin=hand.getWorldPosition(vec806()),base=hand.getWorldQuaternion(rot806());
  // Lead the blade away from the pack and sleeves before returning to the
  // authored grip. Use a continuous arc, with the same path in reverse.
  const offset=vec806(slot.sign*(slot.high ? .373:.322),slot.high?-.012:-.137,.186);
  const via=chest.localToWorld(offset);
  const swing=turn.clone();
  const rifle=slot.high&&slot.gun;
  if(rifle){
   // Keep the stock outboard through the corner. Blend to the actual
   // endpoint wrist rather than chasing a turning support arm.
   const authored=e.inverse[side].clone().invert();
   if(settle>0){
    origin.copy(point806(authored));base.copy(turn806(authored));
   }
   const out=chest.getWorldQuaternion(rot806()).multiply(rot806(.49,-slot.sign*.62));
   swing.copy(out).multiply(turn806(grip).invert());
  }else if(!slot.shield&&!slot.bow){
   const axis=vec806(0,slot.gun?0:1,slot.gun?1:0).applyQuaternion(turn806(dock));
   const out=vec806(slot.sign*.44,-.76,.54).normalize().applyQuaternion(chest.getWorldQuaternion(rot806()));
   swing.premultiply(new THREE.Quaternion().setFromUnitVectors(axis,out));
  }
  goal.lerp(via,lift);
  turn.slerp(swing,lift);
  goal.lerp(origin,1-lock);turn.slerp(base,1-lock);
  // Round the two corners outside the silhouette rather than cutting a
  // straight chord from a holster through the torso.
  const outside=Math.sin(Math.PI*lift),forward=Math.sin(Math.PI*settle)**2;
  goal.add(vec806(slot.sign*(.092*outside+(rifle ? .092:.056)*forward),.023*outside,(rifle ? .095:.12)*forward)
    .applyQuaternion(chest.getWorldQuaternion(rot806())));
  guide806(v,p,grip,goal,turn,(rifle ? .12:1)*ease806(.37,.55,u)*(1-ease806(.84,1,u)));
  if(lock>1e-6)solve806(v,side,goal,turn,lock);
  hand.updateWorldMatrix(true,false);
  const held=hand.matrixWorld.clone().multiply(grip);
  let world=u<.335?dock:held;
  if(u>=.335&&u<.42){
   const t=ease806(.335,.42,u);
   world=pose806(point806(dock).lerp(point806(held),t),turn806(dock).slerp(turn806(held),t));
  }
  p.error=point806(held).distanceTo(point806(world));
  p.reach=point806(wrist).distanceTo(hand.getWorldPosition(vec806()));
  attach806(o,v.clone,v.clone.matrixWorld.clone().invert().multiply(world));
  active.set(side,{world,grip});
  if(slot.bow){
   const arrow=kit.temp.bow446.arrow;
   frozen.parts.push([arrow,arrow.parent,arrow.matrix.clone(),arrow.visible]);
   arrow.visible=arrow.visible&&u>.63;
   const size=Math.max(.001,ease806(.63,.92,u));
   arrow.scale.setScalar(size);arrow.updateWorldMatrix(false,true);
  }
 }
 // Keep accessories with the relevant weapon, leaving fixed scene targets
 // in the scene. Flexible components are re-evaluated by their owner kit.
 for(const p of kit.items){
  const o=p.o;
  if(p.slot||!o.visible||o.name==='Kit633target')continue;
  const main=active.get(p.side);
  if(!main)continue;
  o.updateWorldMatrix(true,false);
  frozen.parts.push([o,o.parent,o.matrix.clone(),o.visible]);
  const original=e.inverse[p.side].clone().multiply(o.matrixWorld);
  const rel=main.grip.clone().invert().multiply(original);
  if(u<.36)o.visible=false;
  else attach806(o,v.clone,v.clone.matrixWorld.clone().invert().multiply(main.world).multiply(rel));
 }
}
