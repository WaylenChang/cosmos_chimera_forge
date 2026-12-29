// A tick is a pose sample, not a display callback. Integrators retain their
// own finer subdivisions. Keep debt in seconds and derive time from an integer.
function clock96(){
 const hz=30;
 let base=0,index=0,debt=0;
 return {
  reset(t){base=t;index=0;debt=0},
  add(seconds){
   if(!Number.isFinite(seconds)||seconds<0)throw Error('Invalid playback interval');
   debt+=seconds;
  },
  due(){return debt*hz>=1-1e-8},
  get debt(){return debt},
  get time(){return base+index/hz},
  next(){
   if(!this.due())throw Error('No pending tick');
   debt-=1/hz;
   return base+(++index)/hz;
  }
 };
}
(()=>{
 const original=draw,sim=clock96();
 const stats={steps:0,paints:0,initial:0};
 let current,clip,signature,invalid=true,changed=false,paused=false,terminal=null;
 // Keep the original transport for unrelated rigs, surface bakes and gear trials.
 function supported(v){
  return renderer&&views.length===1&&asset?.model.userData.rainProfile==='amemori_sumiha'
    &&currentKey?.endsWith(':astra_fit')&&v?.scene&&v.clip&&!v.pending&&!v.surface&&!asset.cycles;
 }
 function sample(v,t){
  clock=t;
  const action=v.mixer.existingAction(v.clip);
  action.paused=false;action.enabled=true;
  v.mixer.setTime(clipTime(v,t));
  v.clone.updateMatrixWorld(true);
  const rect=v.tile.getBoundingClientRect();
  frameCamera(v,rect.width/rect.height);
  if(v.transition&&!alignedCamera){
   const previous=1-smoothMotion(t/switchSeconds);
   v.camera.position.lerp(v.transition.eye,previous);
   v.camera.quaternion.slerp(v.transition.facing,previous);
  }
  v.drawn=true;
  v.defer96=true;
  try{window.fitFrame(v,t)}finally{v.defer96=false}
  changed=true;
 }
 function present(v){
  const {width,height,left,bottom}=stage.getBoundingClientRect(),rect=v.tile.getBoundingClientRect();
  if(Math.min(width,height,rect.width,rect.height)<2)return;
  if(v.draw96){v.draw96.draw();v.draw96=null}
  if(!changed)frameCamera(v,rect.width/rect.height);
  const size=renderer.getSize(new THREE.Vector2());
  if(size.x!==Math.floor(width)||size.y!==Math.floor(height))renderer.setSize(Math.floor(width),Math.floor(height),false);
  renderer.setScissorTest(false);renderer.clear();renderer.setScissorTest(true);
  renderer.setViewport(rect.left-left,bottom-rect.bottom,rect.width,rect.height);
  renderer.setScissor(rect.left-left,bottom-rect.bottom,rect.width,rect.height);
  const mouth=asset.limitMouth&&prepareMouthDraw(v),restore=[];
  try{
   for(const entry of v.meshes){
    const undo=prepareMorphDraw(entry);
    if(undo)restore.push(undo);
   }
   v.clone.traverseVisible(m=>CharacterStyle05.apply(m,selectedSubject));
   renderer.render(v.scene,v.camera);
   stats.paints++;
  }finally{
   for(const undo of restore)undo();
   if(mouth)mouth();
  }
  invalid=changed=false;
 }
 function tick(){
  sample(current,sim.next());
  stats.steps++;
 }
 function advance(now){
  const v=views[0];
  const elapsed=previousFrame?Math.max(0,now-previousFrame)/1000:0;
  previousFrame=now;
  const outfit=JSON.stringify([state.layer,...asset.outfit]);
  if(v!==current||clip!==v.clip||signature!==outfit||clock!==sim.time||replay){
   replay=false;
   current=v;clip=v.clip;signature=outfit;
   sim.reset(clock);terminal=null;paused=!!window.freeze;
   sample(v,clock);stats.initial++;
   return;
  }
  if(window.freeze&&terminal===null){
   if(!paused)sim.reset(clock);
   paused=true;
   return;
  }
  paused=false;
  if(terminal===null){
   // Ask the normal speed and loop controls about the requested timeline,
   // then restore the last completed physical time before evaluating a pose.
   const saved=clock;
   let delta;
   try{clock+=sim.debt;delta=advancePlayback(elapsed)}
   finally{clock=saved}
   sim.add(delta);
   if(window.freeze)terminal=clock+sim.debt;
  }
  // Yield between expensive steps. Never integrate a display-sized delta or
  // discard a tick on a slow machine.
  if(sim.due())tick();
  if(!sim.due()&&terminal!==null){
   // Hold the last whole tick before the periodic sampler wraps.
   sim.reset(clock);terminal=null;paused=true;
  }
 }
 let replay=false;
 for(const type of ['click','input','change','pointermove','wheel','keydown','resize']){
  window.addEventListener(type,e=>{
   if(type==='pointermove'&&!e.buttons)return;
   invalid=true;
   if(type==='click'&&['replay','again'].includes(e.target.closest?.('button')?.id))replay=true;
  },true);
 }
 document.addEventListener('visibilitychange',()=>{previousFrame=0;invalid=true});
 // A separate task owns simulation. The display only consumes completed
 // poses. Slow frames leave queued work; the next task advances just one tick.
 let timer=null;
 function stop(){
  if(timer!==null)clearTimeout(timer);
  timer=null;
 }
 function pump(now){
  if(!supported(views[0])||focus==='reference'||document.hidden||!stage.clientWidth||!stage.clientHeight){
   previousFrame=0;
   return;
  }
  advance(now);
 }
 function schedule(){
  timer=null;
  if(!supported(views[0]))return;
  const now=performance.now();
  pump(now);
  if(document.hidden||window.freeze&&terminal===null||focus==='reference')return;
  const rate=Number($('playRate')?.value)||1;
  const wait=Math.max(0,1000*(1/30-sim.debt)/rate-(performance.now()-now));
  timer=setTimeout(schedule,Math.min(34,wait));
 }
 draw=function(now){
  const v=views[0];
  if(!supported(v)){
   stop();current=null;
   return original(now);
  }
  frame=requestAnimationFrame(draw);
  if(focus==='reference'||document.hidden||!stage.clientWidth||!stage.clientHeight){previousFrame=0;return}
  if(timer===null||current!==v||clip!==v.clip||replay||clock!==sim.time){
   stop();schedule();
  }
  updatePlayback?.();
  if(changed||invalid)present(v);
 };
 window.playback96={stats,stop,pump,due:()=>sim.due(),get debt(){return sim.debt},
  render(){if(changed||invalid)present(current)}};
})();
