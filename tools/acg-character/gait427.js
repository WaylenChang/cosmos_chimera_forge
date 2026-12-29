 // In-place gait handoff. Keep time, solver tickets and debt on the existing view.
 // The upper-leg quaternion cycles put the run about 10/64 of a stride
 // behind the walk on this pair of clips. Carry the normalized stride
 // through reversals instead of restarting either action.
 const choose427=selectMotion;
 const gait427=c=>c?.name==='chr_run'||c?.name==='chr_walk';
 const run427=c=>+(c.name==='chr_run');
 const cycle427=p=>p-Math.floor(p);
 const offset427=c=>-run427(c)*10/64;
 selectMotion=function(id){
  const v=views[0],next=asset?.clips[id]||asset?.actualClips.get(id);
  if(v!==current||!supported(v)||!v.drawn||window.freeze||!gait427(v.clip)||!gait427(next))
   return choose427(id);
  if(!window.choosingGear)window.leaveGear?.();
  if(next!==v.clip){
   const old=v.mixer.existingAction(v.clip);
   const g=v.gait427??={
    stride:cycle427(old.time/v.clip.duration-offset427(v.clip)),
    weight:run427(v.clip),last:clock,actions:[old]
   };
   const incoming=v.mixer.clipAction(next);
   if(!g.actions.includes(incoming)){
    incoming.setLoop(THREE.LoopOnce,1);
    incoming.clampWhenFinished=true;
    incoming.setEffectiveWeight(0).play();
    g.actions.push(incoming);
   }
   g.start=clock;g.from=g.weight;g.to=run427(next);
   v.clip=clip=next;
  }
  state.motion=v.id=v.tile.dataset.motion=id;
  const label=v.tile.querySelector('figcaption');
  label.textContent=motions[id]?.[0]||motionDisplayName(next);
  label.title=next.name;
  updateControls();rememberView();invalid=true;
 };
 function sampleStride427(v,t){
  const g=v.gait427;
  if(!g)return false;
  const dt=t-g.last;
  if(dt<0||dt>.16){
   for(const a of g.actions)if(a.getClip()!==v.clip)a.stop();
   v.mixer.existingAction(v.clip).setEffectiveWeight(1);
   delete v.gait427;
   return false;
  }
  const w=g.from+(g.to-g.from)*smoothMotion(Math.min(1,(t-g.start)/.30));
  const mid=(g.weight+w)*.5;
  for(const a of g.actions){
   const c=a.getClip();
   g.stride+=dt*(run427(c)?mid:1-mid)/c.duration;
  }
  g.stride=cycle427(g.stride);
  for(const a of g.actions){
   const c=a.getClip();
   a.enabled=true;a.paused=false;
   a.time=cycle427(g.stride+offset427(c))*c.duration;
   a.setEffectiveWeight(run427(c)?w:1-w);
  }
  g.last=t;g.weight=w;
  v.mixer.update(0);
  return true;
 }
