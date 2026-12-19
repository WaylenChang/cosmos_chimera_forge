(()=>{
 window.freeze=true;
 $('studioProp').value='off';
 $('wardrobeTools').querySelectorAll('button')[1].click();
 selectLayer('dressed');
 const v=views[0],V=THREE.Vector3,M=THREE.Matrix4;
 const role=asset.model.userData.rainProfile;
 const body=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 function encode(a){
  const bytes=new Uint8Array(new Float32Array(a).buffer);
  let raw='';
  for(let i=0;i<bytes.length;i+=16000)raw+=String.fromCharCode(...bytes.subarray(i,i+16000));
  return btoa(raw);
 }
 function capture(parts){
  const frame=v.fabric26.streams.get('hair').frame.clone().invert();
  function collect(items,rest=false){
   const data=[],ids=[],groups=[];
   for(const {mesh:m,weights,shaped} of items){
    const start=ids.length/3;
    const g=m.geometry,p=rest?shaped:g.attributes.position;
    const {skinIndex:si,skinWeight:sw}=g.attributes;
    const bones=m.skeleton.bones.map((b,i)=>frame.clone().multiply(b.matrixWorld).multiply(m.skeleton.boneInverses[i]).multiply(m.bindMatrix));
    const index=(m===body?(g.fittingSource||g).kneeSource?.index:null)||g.index;
    const map=new Int32Array(p.count).fill(-1),q=new V(),a=new V(),b=new V();
    for(let j=0;j<index.count;j+=3){
     const i=index.getX(j),k=index.getX(j+1),l=index.getX(j+2);
     if(weights&&Math.max(weights[i],weights[k],weights[l])<.04)continue;
     if(!weights&&Math.max(p.getY(i),p.getY(k),p.getY(l))<1.21)continue;
     for(const h of [i,k,l]){
      if(map[h]<0){
       q.fromBufferAttribute(p,h);
       if(rest)window.finish30(q,role,asset.outfit.get('hat'));
       for(const [z,w] of (m.morphTargetInfluences||[]).entries()){
        if(!w)continue;
        a.fromBufferAttribute(g.morphAttributes.position[z],h);
        if(!g.morphTargetsRelative)a.sub(q);
        q.addScaledVector(a,w);
       }
       b.set(0,0,0);
       for(let c=4*h;c<4*h+4;c++)if(sw.array[c])b.addScaledVector(a.copy(q).applyMatrix4(bones[si.array[c]]),sw.array[c]);
       map[h]=data.length/3;data.push(b.x,b.y,b.z);
      }
      ids.push(map[h]);
     }
    }
    if(ids.length>3*start)groups.push([start,ids.length/3,m.name,m.userData.wardrobeSlot]);
   }
   return [encode(data),encode(ids),groups];
  }
  const gear=v.meshes.filter(({mesh:m})=>m.visible&&m.isSkinnedMesh&&m.userData.wardrobeSlot);
  const full=v.meshes.filter(({mesh:m})=>m.visible&&m.isSkinnedMesh&&(m.userData.reviewLayer==='hair'||m.parent.userData.reviewLayer==='hair'));
  const cap=full.find(({mesh:m})=>['Crown','Chignon base'].includes(m.userData.name)).mesh;
  const top=cap.children.find(c=>c.isGroup).children[0].geometry;
  const hair=collect(full);
  const capData={hair,still:[encode(top.attributes.position.array),encode(top.index.array),[]],skin:null,clothes:collect(gear.filter(({mesh:m})=>/^(Studio_hat|Cap_band|Soft_crown)/.test(m.name)))};
  return {capData,hair:collect(parts),still:collect(parts,true),skin:collect([{mesh:body}]),clothes:collect(gear)};
 }
 function shot(v){
  const frame=v.fabric26.streams.get("hair").frame;
  const cam=v.camera.clone(),center=new V(0,1.51,0).applyMatrix4(frame);
  cam.position.copy(center).addScaledVector(new V(-.92,-.14,.65).transformDirection(frame),1.12);
  cam.up.set(0,1,0).transformDirection(frame);
  cam.lookAt(center);cam.aspect=1;cam.fov=33;cam.near=.03;cam.zoom=1;cam.updateProjectionMatrix();
  const old=renderer.getViewport(new THREE.Vector4()),test=renderer.getScissorTest();
  const n=Math.min(480,...renderer.getSize(new THREE.Vector2()).toArray());
  renderer.setScissorTest(false);renderer.setViewport(0,0,n,n);renderer.render(v.scene,cam);
  const canvas=document.createElement("canvas");canvas.width=canvas.height=420;
  const w=n*renderer.getPixelRatio(),dom=renderer.domElement;
  canvas.getContext("2d").drawImage(dom,0,dom.height-w,w,w,0,0,420,420);
  renderer.setViewport(old);renderer.setScissorTest(test);
  return canvas.toDataURL("image/jpeg",.95);
 }
 window.sample29=(style,clip)=>{
  for(const [slot,val] of asset.outfit)asset.outfit.set(slot,style);
  applyVisibility();
  const [id,c]=[...asset.actualClips].find(([id,c])=>c.name==='chr_'+clip);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  function pose(t){
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  }
  const frames=Math.min(60,Math.floor(c.duration*30));
  let peak=-1,at,parts,travel=0;
  for(let j=0;j<=frames;j++){
   pose(j/30);
   const len=v.fabric26.streams.get('hair').local.length();
   if(len>peak){peak=len;at=j}
  }
  pose(0);
  for(let j=1;j<=at;j++)pose(j/30);
  parts=v.fabric26.parts.filter(p=>p.key==='hair'&&p.mesh.visible);
  for(const p of parts){
   const a=p.geo.attributes.position,b=p.shaped;
   const q=new V();
   for(let i=0;i<a.count;i++){
    window.finish30(q.fromBufferAttribute(b,i),role,asset.outfit.get('hat'));
    travel=Math.max(travel,Math.hypot(a.getX(i)-q.x,a.getY(i)-q.y,a.getZ(i)-q.z));
   }
  }
  window.motionShot=null;if(clip==="run"||clip==="getup")window.motionShot=shot(v);
  const data=capture(parts),last=v.fabric26.streams.get('hair').local.clone();
  pose(at/30);
  const drift=last.distanceTo(v.fabric26.streams.get('hair').local);
  pose(0);
  const reset=v.fabric26.streams.get('hair').local.length();
  if(!travel||drift>1e-6||reset>1e-6)throw Error([travel,drift,reset]);
  return {style,clip,frames:frames+1,at,travel:travel*1000,parts:parts.length,drift,reset,jpg:window.motionShot,...data};
 };
})()


