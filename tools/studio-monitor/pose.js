/* This preview opens only the verified batch GLB. Source studio renders stay independent. */
(()=>{
  const modal=$('modelReview'),viewport=$('poseViewport'),select=$('poseClip'),notice=$('poseNote');
  let session=null,rt=null;
  function release(model){
    if(!model)return;
    const assets=new Set();
    model.traverse(o=>{
      if(o.geometry)assets.add(o.geometry);
      for(const m of o.material?[].concat(o.material):[]){
        assets.add(m);for(const v of Object.values(m))if(v?.isTexture)assets.add(v)
      }
      if(o.skeleton?.boneTexture)assets.add(o.skeleton.boneTexture)
    });
    assets.forEach(o=>o.dispose())
  }
  function stop(){
    const a=session;
    if(!a)return;
    session=null;
    a.request.abort();cancelAnimationFrame(a.frame);a.observer?.disconnect();
    a.mixer?.stopAllAction();if(a.model)a.mixer?.uncacheRoot(a.model);
    a.orbit?.dispose();release(a.scene);
    rt?.renderLists.dispose();rt?.clear();
    select.replaceChildren();
    $('poseTools').disabled=true
  }
  function play(a,on){
    a.playing=on;a.prev=performance.now();
    $('posePlay').innerHTML=icon(on?'pause':'play');label('posePlay',on?'暫停':'播放')
  }
  function change(a,i){
    a.mixer.stopAllAction();
    a.action=a.mixer.clipAction(a.clips[i]).reset().play();
    a.mixer.update(0);a.dirty=true;
    $('poseSeek').max=a.clips[i].duration;$('poseSeek').value='0';
    select.value=String(i)
  }
  function fit(a,angle){
    const {camera,orbit,center,extent}=a;
    const d=3*extent.y;
    camera.zoom=1;
    camera.position.copy(center).add(new THREE.Vector3(Math.sin(angle)*d,0,Math.cos(angle)*d));
    orbit.target.copy(center);orbit.update();camera.updateProjectionMatrix();
    a.dirty=true;
    for(const b of document.querySelectorAll('[data-vantage]'))b.setAttribute('aria-pressed',String(+b.dataset.vantage===angle))
  }
  function draw(a,t){
    if(a!==session)return;
    if(a.playing&&!document.hidden){
      a.mixer.update(Math.min((t-a.prev)*.001,.12));a.dirty=true;
    }
    a.prev=t;
    if(a.dirty){
      $('poseSeek').value=a.action.time;
      txt('poseTime',a.action.time.toFixed(2)+' / '+a.action.getClip().duration.toFixed(2)+' s');
      rt.render(a.scene,a.camera);a.dirty=false
    }
    a.frame=requestAnimationFrame(t=>draw(a,t))
  }
  function begin(a,gl){
    if(a!==session){release(gl.scene);return}
    a.scene=new THREE.Scene();a.model=gl.scene;a.scene.add(a.model);
    a.clips=gl.animations;
    let skeleton;
    a.model.traverse(o=>{
      if(o.isSkinnedMesh){skeleton=o.skeleton;o.frustumCulled=false}
    });
    if(!skeleton||!a.clips.length)throw Error('無法讀取骨架或動作');
    if(!rt){
      rt=new THREE.WebGLRenderer({antialias:true,alpha:true});
      rt.setPixelRatio(Math.min(devicePixelRatio,1.5));
      rt.outputEncoding=THREE.sRGBEncoding;
      rt.domElement.setAttribute('aria-label','可用滑鼠旋轉及縮放的換骨預覽');
      viewport.prepend(rt.domElement);
    }
    a.model.updateMatrixWorld(true);
    const box=new THREE.Box3().setFromObject(a.model);
    a.center=box.getCenter(new THREE.Vector3());a.extent=box.getSize(new THREE.Vector3());
    if(!isFinite(a.extent.y)||a.extent.y<.1)throw Error('無效的模型範圍');
    const camera=a.camera=new THREE.OrthographicCamera(-1,1,1,-1,.001,a.extent.y*20);
    a.orbit=new THREE.OrbitControls(camera,rt.domElement);
    a.orbit.minZoom=.35;a.orbit.maxZoom=10;
    a.orbit.addEventListener('change',()=>a.dirty=true);
    a.orbit.addEventListener('start',()=>document.querySelectorAll('[data-vantage]').forEach(b=>b.setAttribute('aria-pressed','false')));
    a.scene.add(new THREE.HemisphereLight(0xfff9ef,0xbbbfd7,.68));
    const sun=new THREE.DirectionalLight(0xfff1e8,.68);
    sun.position.set(-2,3,4);a.scene.add(sun);
    const edge=new THREE.DirectionalLight(0xc3dcff,.68);
    edge.position.set(2,2,-4);a.scene.add(edge);
    a.lines=new THREE.SkeletonHelper(a.model);
    a.lines.frustumCulled=false;a.lines.visible=false;
    a.lines.material.vertexColors=false;a.lines.material.color.setHex(0x40ffde);
    a.lines.material.depthTest=false;a.lines.material.depthWrite=false;
    a.lines.material.transparent=true;a.lines.material.opacity=.95;
    a.lines.renderOrder=100;a.scene.add(a.lines);toggle('poseBones',false);
    a.mixer=new THREE.AnimationMixer(a.model);
    a.clips.forEach((c,i)=>select.add(new Option(c.name,String(i))));
    change(a,Math.max(0,a.clips.findIndex(c=>/idle|stand|待機/i.test(c.name))));
    fit(a,0);
    function size(){
      const w=viewport.clientWidth,h=viewport.clientHeight;
      if(!w||!h)return;
      const ratio=w/h,dy=Math.max(a.extent.y*1.12,a.extent.x*1.06/ratio)/2;
      Object.assign(camera,{left:-dy*ratio,right:dy*ratio,top:dy,bottom:-dy});
      camera.updateProjectionMatrix();rt.setSize(w,h,false);a.dirty=true
    }
    a.observer=new ResizeObserver(size);a.observer.observe(viewport);size();
    play(a,false);
    txt('poseDetail','雨森 428   ·   '+skeleton.bones.length+' 骨   ·   '+a.clips.length+' 段動作');
    $('poseTools').disabled=false;notice.hidden=true;
    draw(a,performance.now())
  }
  async function open(){
    stop();
    const row=currentRow();
    if(row?.rig?.status!=='ready')return;
    const a=session={request:new AbortController()};
    txt('modelName',roleTitle(row.role));txt('poseDetail','雨森 428');
    notice.hidden=false;notice.textContent='正在從 G 槽載入已驗證的 GLB…';
    modal.showModal();
    try{
      const resp=await fetch('/api/model/'+encodeURIComponent(row.role),{cache:'no-store',signal:a.request.signal});
      if(!resp.ok)throw Error('讀取版本失敗（'+resp.status+'）');
      const buf=await resp.arrayBuffer();
      if(a!==session)return;
      notice.textContent='正在建立材質和骨架…';
      const gl=await new Promise((resolve,reject)=>new THREE.GLTFLoader().parse(buf,'',resolve,reject));
      begin(a,gl)
    }catch(e){
      if(a!==session)return;
      stop();notice.hidden=false;notice.textContent='無法開啟 3D 預覽 · '+String(e.message).slice(0,160)
    }
  }
  $('inspectModel').onclick=open;
  $('closeModel').onclick=()=>modal.close();
  modal.onclose=stop;
  select.onchange=()=>change(session,+select.value);
  $('posePlay').onclick=()=>play(session,!session.playing);
  $('poseSeek').oninput=e=>{
    let a=session;play(a,false);
    a.action.time=Math.min(a.action.getClip().duration-.000001,Number(e.target.value));
    a.mixer.update(0);a.dirty=true
  };
  $('poseBones').onclick=()=>{
    let a=session;a.lines.visible=!a.lines.visible;
    toggle('poseBones',a.lines.visible);a.dirty=true
  };
  document.querySelectorAll('[data-vantage]').forEach(b=>b.onclick=()=>fit(session,Number(b.dataset.vantage)));
  modal.addEventListener('keydown',e=>{
    if(e.code==='Space'&&!['INPUT','BUTTON','SELECT'].includes(e.target.tagName)&&session?.action){
      e.preventDefault();play(session,!session.playing)
    }
  })
})();