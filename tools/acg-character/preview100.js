 // Optional finite preview. A replay frame is never a new physics step.
 let preview=null;
 const button=document.createElement('button');
 button.id='preview100';
 button.textContent='預算並播放 4 秒';
 button.style.cssText='position:fixed;right:16px;bottom:12px;z-index:1500;padding:7px 12px;background:#203443;color:white;border-radius:6px';
 button.hidden=true;
 document.body.append(button);
 function finishPreview(){
  const p=preview;
  if(!p)return;
  if(p.playing)p.restore(p.frames.at(-1));
  preview=null;
  previousFrame=0;invalid=true;changed=true;
  button.textContent='預算並播放 4 秒';
 }
 function startPreview(audit=false){
  if(preview||!supported(current)||!current||window.freeze||document.hidden||!current.clip||
     Number($('playRate')?.value||1)!==1||current!==views[0])throw Error('Expected active single-view 1x playback');
  stop();
  const v=current,frames=[],marks=[],nodes=[],attributes=new Set(),buffers=new Map();
  const started=performance.now(),initial=clock,firstStep=stats.steps;
  const checkFrames=new Map(),shots=[];
  let bytes=0;
  function register(node){
   nodes.push(node);
   const g=node.geometry;
   if(g)for(const a of [g.attributes.position,g.attributes.normal])if(a)attributes.add(a);
  }
  v.scene.traverse(register);
  if(!nodes.includes(v.camera))register(v.camera);
  function snapshot(){
   const transforms=new Float64Array(nodes.length*11),morphs=[],updates=[];
   let j=0;
   for(const m of nodes){
    m.position.toArray(transforms,j);m.quaternion.toArray(transforms,j+3);m.scale.toArray(transforms,j+7);
    transforms[j+10]=+m.visible;j+=11;
    if(m.morphTargetInfluences?.length)morphs.push([m,m.morphTargetInfluences.slice()]);
   }
   for(const a of attributes){
    let cached=buffers.get(a);
    if(!cached||cached.version!==a.version){
     cached={version:a.version,data:a.array.slice()};
     buffers.set(a,cached);
     bytes+=a.array.byteLength;
    }
    updates.push(cached.data);
   }
   bytes+=transforms.byteLength;
   const manual=nodes.filter(m=>!m.matrixAutoUpdate).map(m=>[m,m.matrix.clone()]);
   const projection=v.camera.projectionMatrix.clone();
   return {transforms,morphs,updates,time:clock,manual,projection};
  }
  const applied=new Map();
  function restore(state){
   clock=state.time;
   let j=0;
   for(const m of nodes){
    m.position.fromArray(state.transforms,j);m.quaternion.fromArray(state.transforms,j+3);
    m.scale.fromArray(state.transforms,j+7);m.visible=!!state.transforms[j+10];j+=11;
   }
   for(const [m,values] of state.morphs)for(let i=0;i<values.length;i++)m.morphTargetInfluences[i]=values[i];
   j=0;
   for(const a of attributes){
    const data=state.updates[j++];
    if(applied.get(a)!==data){a.array.set(data);a.needsUpdate=true;applied.set(a,data)}
   }
   for(const [m,matrix] of state.manual){m.matrix.copy(matrix);m.matrixWorldNeedsUpdate=true}
   v.camera.projectionMatrix.copy(state.projection);
   v.camera.projectionMatrixInverse.copy(state.projection).invert();
   v.scene.updateMatrixWorld(true);
   changed=true;
  }
  function screenshot(){
   return renderer.domElement.toDataURL('image/png');
  }
  // Start a new wall-clock interval without changing the integrator's state.
  // Preserve any accumulated debt across the explicit preview.
  const p=preview={v,frames,restore,playing:false,step};
  function step(){
   if(document.hidden||v!==views[0]||v.clip!==clip){finishPreview();return}
   if(!p.playing){
    if(frames.length){
     sim.add(1/30);tick();
    }
    if(v.draw96){v.draw96.draw();v.draw96=null}
    const i=frames.length;
    frames.push(snapshot());
    if(audit&&[0,1,30,60,90,120].includes(i)){
     changed=true;present(v);checkFrames.set(i,screenshot());
    }
    if(bytes>900*1024*1024)throw Error('Preview memory limit');
    button.textContent='停止預算 '+i+' / 120';
    if(i===120){
     p.playing=true;p.index=0;
     p.prepared=performance.now()-started;
     button.textContent='結束預算播放';
    }
    return;
   }
   if(p.index<=120){
    const now=performance.now();
    if(p.index&&now-p.start+3<p.index*1000/30)return;
    restore(frames[p.index]);
    present(v);
    const end=performance.now();
    if(!p.index)p.start=now;
    marks.push({now:end,time:clock,paints:stats.paints,steps:stats.steps});
    p.index++;
    return;
   }
   // Audit separately so PNG readback does not contaminate the live interval.
   for(const [i,expected] of checkFrames){
    restore(frames[i]);present(v);
    shots.push({i,equal:screenshot()===expected});
   }
   const duration=(marks.at(-1).now-marks[0].now)/1000;
   const report={prepared:p.prepared,bytes,initial,steps:stats.steps-firstStep,marks,shots,
    fps:120/duration,speed:(marks.at(-1).time-initial)/duration,draws:{...renderer.info.render}};
   finishPreview();
   window.preview100.result=report;
  }
 }
 button.addEventListener('click',()=>{
  if(preview)finishPreview();
  else startPreview();
 });
 for(const event of ['pointerdown','wheel','keydown','input','change','resize','visibilitychange']){
  window.addEventListener(event,e=>{if(preview&&e.target!==button)finishPreview()},true);
 }
 window.preview100={start:startPreview,cancel:finishPreview};
