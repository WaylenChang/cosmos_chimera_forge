"""Start the live clock only when a fresh actor is ready. Keep the 809C solver."""

from motion809_stage import once


def optimize(js):
    # Opening a queue is the same actor, not a new outfit. Do not perform
    # another UI pass while the model, physical time and controls are unchanged.
    js = once(
        js,
        "  updatePlayback?.();\n  const delivered",
        """  if(invalid||changed||uiTime810!==clock||uiView810!==v){
   updatePlayback?.();uiTime810=clock;uiView810=v;
  }
  const delivered""",
    )
    js = once(
        js,
        " let replay=false;",
        """ let replay=false,uiTime810,uiView810;
 // Exercise the actual JIT and graphics pipelines on a disposable view. No
 // sampled pose, garment state, frame or time is consumed by real playback.
 const boot=window.boot810={phase:'waiting',samples:[],started:performance.now()};
 async function prepare810(v){
  boot.phase='preparing';boot.begin=performance.now();
  const note=document.createElement('div');
  note.setAttribute('role','status');
  Object.assign(note.style,{position:'fixed',inset:'0',zIndex:10000,background:'#141b26',
   color:'#eff6fc',display:'grid',placeContent:'center',textAlign:'center',font:'16px system-ui'});
  const label=document.createElement('div'),line=document.createElement('progress');
  line.max=48;line.value=0;line.style.cssText='margin:16px auto;width:240px;accent-color:#7dcbbf';
  label.textContent='雨森　準備服裝物理與材質';
  note.append(label,line);document.body.append(note);
  const prior=document.activeElement;
  const lock=[...document.body.children].filter(k=>k!==note&&!k.inert);
  try{
   for(const k of lock)k.inert=true;
   for(let i=0;i<line.max;i++){
    if(i%4===0||!globalThis.scheduler?.yield)await new Promise(done=>requestAnimationFrame(done));
    else await scheduler.yield();
    if(v!==views[0]||!supported(v))break;
    const start=performance.now();
    scheduled799=true;
    try{sample(v,i/30)}finally{scheduled799=false}
    if(mail806.size&&Atomics.waitAsync)await ready806();
    present(v);
    boot.samples.push(performance.now()-start);
    line.value=i+1;
   }
   if(views[0]===v)buildViews();
   boot.prepared=performance.now();
   // Real zero pose includes new bindings and fresh worker tickets.
   if(supported(views[0])){
    advance(performance.now());
    present(views[0]);
   }
   previousFrame=0;
   boot.ready=performance.now();boot.phase='ready';
  }catch(e){boot.phase='failed';throw e}
  finally{
   note.remove();
   for(const k of lock)k.inert=false;
   prior?.focus?.({preventScroll:true});
   frame=requestAnimationFrame(draw);
  }
 }""",
    )
    js = once(
        js,
        "  frame=requestAnimationFrame(draw);\n  if(focus==='reference'",
        """  if(boot.phase==='waiting'&&!document.hidden&&focus!=='reference'&&stage.clientWidth&&stage.clientHeight){
   if(!asset.actualClips.has('clip:study:chr_sleeve_cycle')){
    frame=requestAnimationFrame(draw);return;
   }
   if(!window.freeze){stop();prepare810(v);return}
   boot.phase='paused';
  }
  frame=requestAnimationFrame(draw);
  if(focus==='reference'""",
    )
    # Wait for any asynchronous garment, including locomotion, on a real tick.
    js = once(
        js,
        "if(scheduled799&&id>1&&dt>0&&view.defer96&&window.armed803?.menu[view.clip?.name])",
        "if(scheduled799&&id>1&&dt>0&&view.defer96)",
    )
    # Start a queue just like an internal handoff, at a real step. Retain
    # pending work, cloth inertia and elapsed debt through the selection.
    js = once(
        js,
        "const key=window.playback96.nextSequenceKey?.(current,t);",
        """const queued=current.launch810;
  delete current.launch810;
  const key=queued??window.playback96.nextSequenceKey?.(current,t);""",
    )
    js = once(
        js,
        "  queued806:null,",
        """  queued806:null,
  launch810(key){
   const v=views[0],target=asset?.actualClips.get(key);
   if(!v||current!==v||!v.drawn||!supported(v)||v.gait427||v.exchange805||
      !window.armed803?.menu[v.clip.name]||!window.armed803.menu[target?.name]||
      window.freeze||paused||terminal!==null||replay||clock!==sim.time||!target.duration)return false;
   // A cross-weapon queue still uses its normal draw and stow path.
   // This fast path is only for an already equipped item.
   if(route805(v,target.name)!==null)return false;
   v.launch810=key;
   return true;
  },""",
    )
    # The worker may be done well before the next RAF. Handle a ready
    # ticket immediately even if it completed during synchronous main work.
    js = once(
        js,
        "  if(changed&&pending799&&mail806.size&&Atomics.waitAsync)arm808(current);",
        """  if(changed&&pending799&&mail806.size&&Atomics.waitAsync&&!arm808(current)&&!presentedBetween806){
   paint806(current);presentedBetween806=true;
  }""",
    )
    # A pending selection cannot outlive a stop, scrub or superseding queue.
    js = once(js, "  cancel805(v){", "  cancel805(v){\n   if(v)delete v.launch810;")
    return js


def controls(code):
    return once(
        code,
        "   setPaused(true);selectMotion(entry.key);\n   clock=0;setPaused(false);",
        """   if(!fixed?.launch810?.(entry.key)){
    setPaused(true);selectMotion(entry.key);
    clock=0;setPaused(false);
   }""",
    )


def switch_player(js):
    """Route the first selected step through the same stow and draw as the queue."""
    a = js.index("  const queued=current.launch810;")
    b = js.index("  if(key){", a)
    js = (
        js[:a]
        + """  let key;
  if(current.launch810){
   // Wait for the previous blend to release its owner. The next action
   // starts at the first free tick, without halting the body or cloth clock.
   const pending=current.launch810;
   const active=current.exchange805;
   if(!current.sequenceMix&&(!active||t-current.sequenceStart>=active.duration-1e-6)){
    const kind=route805(current,asset.actualClips.get(pending).name);
    if(kind!=='sheathe')delete current.launch810;
    key=kind?{kind,key:pending}:pending;
   }
  }else key=window.playback96.nextSequenceKey?.(current,t);
"""
        + js[b:]
    )
    a = js.index(
        "      window.freeze||paused||terminal!==null||replay||clock!==sim.time||!target.duration"
    )
    b = js.index("   v.launch810=key;", a)
    js = (
        js[:a]
        + """      terminal!==null||replay||clock!==sim.time||!target.duration)return false;
"""
        + js[b:]
    )
    return js


def switch_controls(code):
    return once(
        code,
        """   if(!fixed?.launch810?.(entry.key)){
    setPaused(true);selectMotion(entry.key);
    clock=0;setPaused(false);
   }""",
        """   if(fixed?.launch810?.(entry.key)){
    sharedAction={type:'clip',value:queue[i]};
    if(window.freeze)setPaused(false);
   }else{
    setPaused(true);selectMotion(entry.key);
    clock=0;setPaused(false);
   }""",
    )


def cadence(js):
    # A hand closing on the back socket used to cross the shoulder line
    # while the IK bend pole was also moving. Solve the actual dock first,
    # then release locally while the sword is already attached to the pack.
    js = once(
        js,
        "  if(lock>1e-6)solve806(v,side,goal,turn,lock);",
        """  if(lock>1e-6){
   if(u<.293&&e.tool.id==='sword_2h'&&side==='Right'){
    const before=frozen.bones.length;
    solve806(v,side,point806(wrist),turn806(wrist),1);
    for(let i=before;i<frozen.bones.length;i++){
     const [joint,saved]=frozen.bones[i];
     joint.quaternion.slerp(saved,1-lock);
    }
   }else solve806(v,side,goal,turn,lock);
  }""",
    )
    # Nested timers can lose a whole scheduling quantum at the end of a
    # frame. Post the next wake with its actual remaining delay. A stopped
    # player invalidates the token even if the callback is already queued.
    js = once(
        js,
        "  else timer=setTimeout(schedule,Math.min(34,wait));",
        """  else if(globalThis.scheduler?.postTask){
   const run=++token104;timer=-1;
   scheduler.postTask(()=>{
    if(token104===run&&timer===-1)schedule();
   },{priority:'user-blocking',delay:Math.min(34,wait)});
  }else timer=setTimeout(schedule,Math.min(34,wait));""",
    )
    js = once(
        js,
        "   v.launch810=key;",
        """   v.launch810=key;
   if(!previousFrame)previousFrame=performance.now();""",
    )
    js = once(
        js,
        "   boot.ready=performance.now();boot.phase='ready';",
        "   boot.ready=performance.now();boot.phase='ready';previousFrame=boot.ready;",
    )
    js = once(
        js,
        "  if(changed||invalid)present(v);",
        "  if(changed||(invalid&&!v.launch810))present(v);",
    )
    # Keep an actual submission receipt for a new observer attaching between
    # renders, including the physical zero pose before the first timed step.
    return once(
        js,
        "stamp:performance.now()};",
        """stamp:performance.now(),done810:Object.values(window.live415||{}).map(w=>w.done)};""",
    )


def cadence_controls(code):
    return once(
        code,
        "    if(window.freeze)setPaused(false);",
        "    if(window.freeze){setPaused(false);previousFrame=performance.now()}",
    )


def pacing(js):
    # Use a regular timer for longer waits. Reserve a high-resolution task
    # for the short remainder affected by the nested timer clamp.
    js = once(
        js,
        "else if(globalThis.scheduler?.postTask){",
        "else if(wait<4.5&&globalThis.scheduler?.postTask){",
    )
    js = once(js, "priority:'user-blocking'", "priority:'user-visible'")
    js = once(
        js,
        "   prior?.focus?.({preventScroll:true});",
        """   prior?.focus?.({preventScroll:true});
   if(boot.phase==='ready'&&timer===null)schedule();""",
    )
    # A cross-weapon launch needs the outgoing socket even when the new
    # queue only names the incoming weapon. Keep the queue order intact.
    js = once(
        js,
        " const candidates=new Set(queue.map(c=>table[c.name]?.id));\n for(const clip of queue){",
        """ const outgoing=v.exchange805?.kind==='sheathe'&&!queue.includes(v.clip);
 const tools=outgoing?[v.clip,...queue]:queue;
 const candidates=new Set(tools.map(c=>table[c.name]?.id));
 for(const clip of tools){""",
    )
    # Preserve phase boundaries with the submission for diagnosing outliers.
    js = once(
        js,
        "  const t=sim.next();",
        "  stats.due810=performance.now();\n  const t=sim.next();",
    )
    js = once(
        js,
        "  sample(current,t);\n  stats.steps++;",
        """  sample(current,t);
  stats.sample810=performance.now();
  stats.steps++;""",
    )
    js = once(
        js,
        " function present(v){\n  commit799();",
        """ function present(v){
  stats.enter810=performance.now();
  commit799();
  stats.commit810=performance.now();""",
    )
    return once(
        js,
        "stamp:performance.now(),done810:",
        "stamp:performance.now(),timing810:[stats.due810,stats.sample810,stats.enter810,stats.commit810],done810:",
    )


def equipment(js):
    # Avoid discarding the mounted prop on a single-weapon combo. There is
    # no rack to build unless the previous clip needs a stow or this queue
    # includes an equipment change. Releases still free a real rack.
    js = once(
        js,
        " if(v.rack806?.queue!==queue){free806(v);clearGrip(v)}",
        """ if(v.rack806?.queue!==queue){
  free806(v);
  const table=api.equipment805;
  if(!v.exchange805&&queue.every(clip=>table[clip.name]?.id===table[v.clip.name]?.id))return false;
  clearGrip(v);
 }""",
    )
    js = once(
        js,
        "function makeKit806(v,clip,tool){",
        "window.makeStagedKit810=makeKit806;\nfunction makeKit806(v,clip,tool){",
    )
    # Allocate detachable, unposed weapon meshes before starting the clock.
    # Each record can be claimed only once. Never cache an active clip,
    # a solved pose, a render, a socket transform or a physical step.
    js = once(
        js,
        "  const kit=makeKit806(v,clip,tool);",
        """  const pending=v.readyKits810;
  const kit=pending?.get(clip)??makeKit806(v,clip,tool);
  pending?.delete(clip);""",
    )
    js = once(
        js,
        "   boot.prepared=performance.now();",
        """   boot.prepared=performance.now();
   // Each disposable build has finished before binding the new actor.
   const actor=views[0];
   if(supported(actor)&&window.armed803?.menu[actor.clip.name]){
    const pending=actor.readyKits810=new Map();
    const table=window.playback96.equipment805;
    for(const clip of asset.actualClips.values()){
     const tool=table[clip.name];
     if(!tool||!window.armed803.menu[clip.name]||
       !/^chr_(adv|def|atk)_(sword_2h|axe_hammer_2h|axe_2h|spear_2h)_(walk|run|front|sweep|block)$/.test(clip.name))continue;
     pending.set(clip,window.makeStagedKit810(actor,clip,tool));
    }
    boot.kits=pending.size;
   }""",
    )
    # Keep the first active prop in the newly staged scene. A single
    # weapon uses placeStudio806 directly just like ordinary playback.
    return js
