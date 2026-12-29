// The transport owns the queue. Only the fixed clock may commit a boundary,
// after the previous worker tickets and before the next body sample.
function sequenceSample804(v,t){
 const local=t-(v.sequenceStart??0);
 const mix=v.sequenceMix;
 const incoming=v.mixer.existingAction(v.clip);
 incoming.enabled=true;incoming.paused=false;
 if(!mix){
  v.mixer.setTime(clipTime(v,local));
  return;
 }
 const u=local/mix.span;
 if(u>=1-1e-6||u<0){
  mix.old.stop();
  incoming.setEffectiveWeight(1);
  delete v.sequenceMix;
  v.mixer.setTime(clipTime(v,local));
  return;
 }
 const weight=smoothMotion(u);
 const oldClip=mix.old.getClip();
 incoming.time=clipTime(v,local);
 // World-keyed weapons must follow the evaluated hand during the blend.
 // Measure the authored hand once before mixing, without advancing physics.
 if(mix.hand){
  mix.old.setEffectiveWeight(0);
  incoming.setEffectiveWeight(1);
  v.mixer.update(0);
  mix.hand.updateWorldMatrix(true,false);
  mix.authored.copy(mix.hand.matrixWorld).invert();
 }
 if(mix.stride)mix.old.time=local%oldClip.duration;
 mix.old.setEffectiveWeight(1-weight);
 incoming.setEffectiveWeight(weight);
 v.mixer.update(0);
}

function sequenceProp804(v){
 const mix=v.sequenceMix,obj=v.studioProp;
 // Fixed hand sockets already inherit the blended skeleton.
 if(!mix?.hand||!obj||obj.parent!==v.clone||!obj.matrixAutoUpdate)return;
 const hand=mix.hand;
 obj.updateWorldMatrix(true,false);
 hand.updateWorldMatrix(true,false);
 const local=mix.authored.clone().multiply(obj.matrixWorld);
 if(mix.grip){
  const old=mix.grip;
  local.decompose(obj.position,obj.quaternion,obj.scale);
  const w=mix.old.getEffectiveWeight();
  obj.position.lerp(old.position,w);
  obj.quaternion.slerp(old.rotation,w);
  local.compose(obj.position,obj.quaternion,obj.scale);
 }
 const world=hand.matrixWorld.clone().multiply(local);
 obj.parent.matrixWorld.clone().invert().multiply(world).decompose(obj.position,obj.quaternion,obj.scale);
 obj.updateWorldMatrix(false,true);
}

function beginStep804(v,key,t){
 const next=asset.actualClips.get(key),prev=v.clip;
 if(!next?.duration||v.gait427)throw Error('Invalid sequence handoff');
 const old=v.mixer.existingAction(prev);
 const incoming=v.mixer.clipAction(next);
 const authored=/^(chr_atk_.+_(?:whirlwind|flurry))_(start|loop)(.*)$/.exec(prev.name);
 // Prepared start/loop/finish boundaries share the exact exported key.
 // Do not ease out of a spinning strike mid-swing.
 const joined=authored&&['loop','finish'].some(part=>next.name===authored[1]+'_'+part+authored[3]);
 if(v.sequenceMix){v.sequenceMix.old.stop();delete v.sequenceMix}
 if(next!==prev&&!joined){
  const sockets=[0,542,548,560,587,605,612,613,628];
  const hand=sockets.includes(window.armed803?.menu[next.name]?.camera)?null:
   v.bones.get(next.name.includes('bow_')?'LeftHand':'RightHand');
  const stride=/^chr_(?:adv_.*_)?(?:walk|run)(?:_short)?$/.test(prev.name);
  const span=Math.min(stride ? .27 : .20,next.duration*.35);
  const mix=v.sequenceMix={old,hand,authored:new THREE.Matrix4(),span,stride};
  const obj=v.studioProp;
  const stem=name=>window.armed803?.menu[name]?.stem;
  if(hand&&obj?.parent===v.clone&&((stem(prev.name)&&stem(prev.name)===stem(next.name))||
     (prev.name.includes('bow_')&&next.name.includes('bow_')))){
   const grip=mix.grip={position:new THREE.Vector3(),rotation:new THREE.Quaternion()};
   hand.matrixWorld.clone().invert().multiply(obj.matrixWorld).decompose(grip.position,grip.rotation,new THREE.Vector3());
  }
  old.paused=true;
  old.setEffectiveWeight(1);
 }else if(next!==prev)old.stop();
 incoming.reset().setLoop(THREE.LoopOnce,1).setEffectiveWeight(1).play();
 incoming.clampWhenFinished=true;
 v.sequenceProp=sequenceProp804;
 v.sequenceStart=t;
 v.clip=next;
 state.motion=v.id=v.tile.dataset.motion=key;
 const label=v.tile.querySelector('figcaption');
 label.textContent=motionDisplayName(next);label.title=next.name;
 window.playback96.sequenceSelected(prev,next,key);
}
