// Authored time is never stretched. A repeat has its own return interval.
// Keep the 30 Hz clock separate from float32 clip endpoints.
const plans828=new WeakMap();
const extras828=/^chr_(?:atk_|wpn_|def_|hit_|adv_|bow_|reload_|block|perfect_block|guard_break|shield_break|crouch_block|stagger|knockdown|defeated|dodge_miss|roll_dodge|throw_|sup_|weapon_|moveset_|revive_|command_|summon$|recall$|trap_place|field_deploy)/;
function plan828(c){
 if(!window.armed803.menu[c.name]&&!extras828.test(c.name))return;
 if(plans828.has(c))return plans828.get(c);
 const ticks=Math.round(c.duration*30);
 if(!ticks||Math.abs(ticks-c.duration*30)>.001)throw Error('Combat clock '+c.name);
 let angle=0;
 const delta=new THREE.Vector3(),root=new THREE.Vector3();
 for(const track of c.tracks){
  const a=track.values,n=a.length;
  if(track.name==='Hips.position'){
   delta.fromArray(a).sub(new THREE.Vector3().fromArray(a,n-3));
  }else if(track.name==='Root.position'){
   root.fromArray(a).sub(new THREE.Vector3().fromArray(a,n-3));
  }else if(track.name.endsWith('.quaternion')){
   const q=new THREE.Quaternion().fromArray(a).normalize();
   angle=Math.max(angle,q.angleTo(new THREE.Quaternion().fromArray(a,n-4).normalize()));
  }
 }
 const owner=Math.hypot(root.x,root.z)>.25?'Root':'Hips';
 if(owner==='Root')delta.copy(root);
 const travel=Math.hypot(delta.x,delta.z);
 // The wheel loop is already moving through the cut, as are walk and run.
 const rolling=/_(?:flurry|whirlwind)_loop(?:_|$)/.test(c.name);
 const stride=/^chr_adv_.*_(?:walk|run|sneak)(?:_short)?$/.test(c.name);
 const closed=angle<.025&&delta.length()<.002;
 let tail=rolling||stride||closed?0:Math.ceil(Math.max(4,angle*5,Math.abs(delta.y)*36,Math.sqrt(travel)*11));
 if(/^chr_throw_/.test(c.name))tail=Math.max(tail,9);
 if(c.name.includes('boomerang'))tail=Math.max(tail,12);
 const plan={ticks,tail,delta,travel,angle,owner};
 // A standalone wheel take needs the matching airborne half. Recenter
 // on the ground only. Keep explicit start/loop/finish queues untouched.
 const wheel=/^chr_atk_dual_flurry_(start|finish)(_short)?$/.exec(c.name);
 if(wheel){
  const landing=wheel[1]==='start';
  const peer=c.name.replace(wheel[1],landing?'finish':'start');
  const mate=[...asset.actualClips.values()].find(x=>x.name===peer);
  const hip=mate.tracks.find(x=>x.name==='Hips.position').values;
  const pos=new THREE.Vector3().fromArray(hip,landing?hip.length-3:0);
  const own=c.tracks.find(x=>x.name==='Hips.position').values;
  delta.fromArray(own,landing?0:own.length-3).sub(pos);
  if(!landing)delta.negate();
  plan.travel=Math.hypot(delta.x,delta.z);
  plan.air=Math.round(mate.duration*30);plan.landing=landing;
  plan.tail=plan.air+11;
  Object.defineProperty(plan,'mate',{value:mate});
 }
 plan.period=(ticks+plan.tail)/30;
 plans828.set(c,plan);
 return plan;
}

function relative828(parent,object){
 parent.updateWorldMatrix(true,false);
 object.updateWorldMatrix(true,false);
 const m=parent.matrixWorld.clone().invert().multiply(object.matrixWorld);
 const p=new THREE.Vector3(),q=new THREE.Quaternion(),s=new THREE.Vector3();
 m.decompose(p,q,s);
 return {p,q,s};
}
function blend828(a,b,w){
 return new THREE.Matrix4().compose(a.p.clone().lerp(b.p,w),a.q.clone().slerp(b.q,w),a.s.clone().lerp(b.s,w));
}

// Read both endpoints through the active mixer and the fitted kit. Arm
// variants, the other hand and world-keyed equipment share one phase.
function endpoints828(v,action){
 const c=v.clip,menu=window.armed803.menu[c.name];
 const left=menu?.camera===446||c.name.includes('bow_');
 const hand=v.bones.get(left?'LeftHand':'RightHand');
 const support=v.bones.get(left?'RightHand':'LeftHand');
 const dual=menu?.family==='heavy'||[609,619].includes(menu?.camera);
 const channels=[];
 for(const track of c.tracks){
  const split=track.name.lastIndexOf('.');
  const bone=v.bones.get(track.name.slice(0,split)),field=track.name.slice(split+1);
  if(bone&&['quaternion','position','scale'].includes(field))channels.push({name:track.name,value:bone[field]});
 }
 function read(t,slot){
  action.paused=false;action.enabled=true;
  v.mixer.setTime(t);
  v.clone.updateMatrixWorld(true);
  for(const ch of channels)ch[slot]=ch.value.clone();
  if(v.studioProp||menu?.camera)window.armed803.place828(v,t+(v.sequenceStart??0));
  const prop=v.studioProp;
  const fixed=prop?.parent===v.clone&&prop.matrixAutoUpdate;
  const shaft=fixed&&menu?.family==='heavy';
  return {prop,grip:fixed?relative828(hand,prop):null,
   main:shaft?relative828(prop,hand):null,assist:shaft?relative828(prop,support):null,
   other:dual?relative828(hand,support):null,
   edge:v.kit613?.left?.quaternion.clone()};
 }
 const end=read(c.duration-1e-8,'end'),start=read(0,'start');
 const plan=plan828(c);
 if(plan.mate){
  const tracks=new Map(plan.mate.tracks.map(t=>[t.name,t.createInterpolant()]));
  for(const ch of channels){
   ch.raw=ch.start.clone();
   ch.peer=tracks.get(ch.name);
   const pose=ch.peer.evaluate(plan.landing?plan.mate.duration:0);
   ch[plan.landing?'end':'start'].fromArray(pose);
  }
  const edge=plan.landing?'end':'start';
  if(start.edge&&end.edge){
   const blade=v.kit613.left;
   const mount=blade.quaternion.clone();
   action.time=plan.landing?0:c.duration-1e-8;
   window.armed803.place828(v,action.time+(v.sequenceStart??0));
   (plan.landing?end:start).edge=blade.quaternion.clone();
   blade.quaternion.copy(mount);blade.updateMatrix();
  }
 }
 return {channels,hand,start,end,action};
}
// Keep both wrists on the outside of a round handle when the grip turns.
// A straight chord between two contact points would run through the shaft.
function handle828(from,to,w){
 const a=from.p,b=to.p;
 const p=a.clone().lerp(b,w);
 const angle=Math.atan2(a.x*b.z-a.z*b.x,a.x*b.x+a.z*b.z);
 const theta=Math.atan2(a.z,a.x)+angle*w;
 const r=(1-w)*Math.hypot(a.x,a.z)+w*Math.hypot(b.x,b.z);
 p.x=r*Math.cos(theta);p.z=r*Math.sin(theta);
 return new THREE.Matrix4().compose(p,from.q.clone().slerp(to.q,w),from.s.clone().lerp(to.s,w));
}
function restore828(v){
 const state=v.repeat828;
 if(!state)return;
 restore813(v);
 // Three's property mixer skips writes when the next key equals the last.
 for(const ch of state.pair.channels)ch.value.copy(ch.raw??ch.start);
 if(state.respawn)state.respawn.obj.scale.copy(state.respawn.size);
 delete v.repeat828;
}
function return828(v,action,w,air,entry){
 let pair=v.pair828;
 if(entry||!pair||pair.action!==action||pair.start.prop!==v.studioProp)
  pair=v.pair828=endpoints828(v,action);
 const {hand,start,end,channels}=pair;
 if(air!==null){
  for(const ch of channels)ch.value.fromArray(ch.peer.evaluate(air/30));
 }else for(const {value,start,end} of channels){
  value.copy(end);
  if(value.isQuaternion)value.slerp(start,w);
  else value.lerp(start,w);
 }
 v.clone.updateMatrixWorld(true);
 let grip=start.grip&&end.grip?blend828(end.grip,start.grip,w):null;
 if(start.other){
  let socket814;
  if(start.main&&end.main){
   grip=handle828(end.main,start.main,w).invert();
   socket814=grip.clone().multiply(handle828(end.assist,start.assist,w));
  }else socket814=blend828(end.other,start.other,w);
  grasp814(v,{hand,socket814});
 }
 // Keep the authored end sample for release effects until the next attack.
 const respawn=v.kit606&&w>=.5;
 action.time=respawn?0:v.clip.duration-1e-8;
 v.repeat828={pair,w,place(){
  const obj=v.studioProp;
  if(v.kit606&&obj){
   v.repeat828.respawn={obj,size:obj.scale.clone()};
   obj.scale.multiplyScalar(Math.max(.001,Math.abs(2*w-1)));
   obj.updateMatrix();obj.updateWorldMatrix(true,false);
  }
  if(start.grip&&end.grip&&obj===start.prop&&obj.parent===v.clone){
   hand.updateWorldMatrix(true,false);
   const m=v.clone.matrixWorld.clone().invert().multiply(hand.matrixWorld)
    .multiply(grip);
   m.decompose(obj.position,obj.quaternion,obj.scale);
   obj.updateWorldMatrix(true,false);
  }
  const blade=v.kit613?.left;
  if(blade&&start.edge&&end.edge){
   blade.quaternion.copy(end.edge).slerp(start.edge,w);
   if(air!==null){
    const u=THREE.MathUtils.clamp(plan828(v.clip).landing?(air-1)/15:(air-2)/16,0,1);
    blade.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),
     Math.PI*(plan828(v.clip).landing?1-smoothMotion(u):smoothMotion(u))));
   }
   blade.updateMatrix();blade.updateWorldMatrix(true,false);
  }
 }};
}
function sample828(v,t,action){
 const plan=window.playback96.cycle828?.(v);
 if(!plan){delete v.phase828;return false}
 const {period,ticks,tail,travel,delta}=plan;
 const elapsed=t-(v.sequenceStart??0);
 const cycle=Math.floor((elapsed+1e-7)/period);
 const phase=Math.max(0,(elapsed-cycle*period)*30);
 const progress=phase-ticks;
 const ground=plan.landing?progress-plan.air:progress;
 const w=tail?smoothMotion(THREE.MathUtils.clamp(ground/(plan.mate?11:tail),0,1)):0;
 const air=plan.mate&&(plan.landing?progress<plan.air:progress>=11)?
  Math.max(0,plan.landing?progress:progress-11):null;
 const last=v.phase828;
 // Rebase solver history by the parent-transformed change in origin once.
 // This also covers the last fraction of the return on the first new tick.
 if(travel>.25&&last?.clip===v.clip&&Math.abs(t-last.t-1/30)<1e-5){
  const dw=w-last.w+Number(phase+1e-5<last.phase);
  if(dw>0&&last.phase>=ticks-1.001){
   const parent=v.bones.get(plan.owner).parent;
   v.rebase808=new THREE.Vector3(delta.x,0,delta.z).multiplyScalar(dw)
     .applyMatrix3(new THREE.Matrix3().setFromMatrix4(parent.matrixWorld));
  }
 }
 v.phase828={clip:v.clip,t,phase,w};
 if(tail&&phase>=ticks-1e-5)return828(v,action,w,air,progress<1e-5);
 else v.mixer.setTime(clipTime(v,Math.min(phase/30,v.clip.duration-1e-8)));
 return true;
}
