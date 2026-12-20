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
 function capture(){
  const frame=v.fabric26.streams.get('hair').frame.clone().invert();
  function collect(items){
   const data=[],ids=[],groups=[];
   for(const {mesh:m} of items){
    const start=ids.length/3;
    const g=m.geometry,p=g.attributes.position;
    const {skinIndex:si,skinWeight:sw}=g.attributes;
    const bones=m.skeleton.bones.map((b,i)=>frame.clone().multiply(b.matrixWorld).multiply(m.skeleton.boneInverses[i]).multiply(m.bindMatrix));
    const index=g.index;
    const map=new Int32Array(p.count).fill(-1),q=new V(),a=new V(),b=new V();
    for(let j=0;j<index.count;j+=3){
     const i=index.getX(j),k=index.getX(j+1),l=index.getX(j+2);
     if(Math.max(p.getY(i),p.getY(k),p.getY(l))<1.21)continue;
     for(const h of [i,k,l]){
      if(map[h]<0){
       q.fromBufferAttribute(p,h);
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
  const visible=v.meshes.filter(({mesh:m})=>m.visible&&m.isSkinnedMesh);
  const pick=re=>collect(visible.filter(({mesh:m})=>re.test(m.name)));
  const hair=collect(visible.filter(({mesh:m})=>m.userData.reviewLayer==='hair'||m.parent.userData.reviewLayer==='hair'));
  return {hair,hood:pick(/^Hood/),phones:pick(/^(Monitor|Headband)/)};
 }
 function shot(kind){
  const yeh=role==='yeh_chengxi',rain=role==='amemori_sumiha';
  const [bone,point,angle]={
    front:['Chest',[0,1.327,0],[.14,.13,.86]],
    side:['Chest',[0,1.35,0],[.84,.13,.26]],
    rear:['Chest',[0,1.37,-.04],[.19,.17,-.86]],
    top:['Chest',[0,1.39,0],[.53,.58,-.4]],
    sleeves:['Chest',[0,1.042,0],[0,-.22,1.56]],
    drape:['Chest',[.19,.98,0],[.83,.04,-.37]],
    low:['Chest',[0,1.05,0],[.08,.1,-1.45]],
    wrist:['LeftLowerArm',[.399,1.308,0],[.24,.16,-.18]]
  }[kind];
  const skin=body.skeleton,id=skin.bones.findIndex(b=>b.name===bone);
  const frame=new M().multiplyMatrices(skin.bones[id].matrixWorld,skin.boneInverses[id]);
  const cam=v.camera.clone(),center=new V(...point).applyMatrix4(frame);
  cam.position.copy(center).add(new V(...angle).applyMatrix3(new THREE.Matrix3().setFromMatrix4(frame)));
  cam.up.set(0,1,0).transformDirection(frame);
  cam.lookAt(center);cam.aspect=1;cam.fov=33;cam.near=kind==="arm"?.18:.03;cam.zoom=1;cam.updateProjectionMatrix();
  const old=renderer.getViewport(new THREE.Vector4()),test=renderer.getScissorTest();
  const n=Math.min(480,...renderer.getSize(new THREE.Vector2()).toArray());
  renderer.setScissorTest(false);renderer.setViewport(0,0,n,n);renderer.render(v.scene,cam);
  const canvas=document.createElement("canvas");canvas.width=canvas.height=420;
  const w=n*renderer.getPixelRatio(),dom=renderer.domElement;
  canvas.getContext("2d").drawImage(dom,0,dom.height-w,w,w,0,0,420,420);
  renderer.setViewport(old);renderer.setScissorTest(test);
  return canvas.toDataURL("image/jpeg",.95);
 }
 window.sample32=(style,clip)=>{
  for(const [slot,val] of asset.outfit)asset.outfit.set(slot,asset.defaultOutfit.get(slot)==='off'?'off':style);
  applyVisibility();
  const [id,c]=[...asset.actualClips].find(([id,c])=>c.name==='chr_'+clip);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  function pose(t){
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  }


  const shots={},ledger=[],samples=[];
  for(const pack of [style,'off']){
   asset.outfit.set('pack',pack);applyVisibility();
   for(let i=0;i<=6;i++)pose(i/30);
   if(role==='roen'&&pack==='off')samples.push(capture());
   const keys=pack==='off'?['rear','top','side','front']:['front','side','rear'];
   if(role==='amemori_sumiha')keys.push('sleeves','wrist','drape','low');
   for(const k of keys)shots[pack+'-'+k]=shot(k);
   const bounds=[];
   if(role==='amemori_sumiha'){

    for(const q of v.fabric26.parts.filter(q=>q.key==='Left'&&/^(Draped silk|Cuff|Sleeve fold|Crest arch)/.test(q.mesh.userData.name))){
     if(!q.upper||!q.geo.drawRange.count)continue;
     const skin=q.mesh.skeleton,id=skin.bones.findIndex(b=>b.name==='Chest');
     const toChest=new M().multiplyMatrices(skin.bones[id].matrixWorld,skin.boneInverses[id]).invert().multiply(q.upper());
     const p=q.geo.attributes.position,d=q.source.morphAttributes.position[0];
     for(const level of [0,.1,.22,.35]){
      const box=new THREE.Box3();
      for(let i=0;i<p.count;i++)if(Math.abs(d.getX(i)-level)<.018)box.expandByPoint(new V().fromBufferAttribute(p,i).applyMatrix4(toChest));
      if(!box.isEmpty())bounds.push([q.mesh.name,level,...[...box.min.toArray(),...box.max.toArray()].map(x=>Math.round(x*1000))]);
     }
    }
   }
   ledger.push({bounds,pack,meshes:v.meshes.filter(e=>e.mesh.visible).map(e=>e.mesh.name)});
  }
  if(role==='roen'&&style==='original'){
   for(let i=7;i<=Math.min(27,Math.floor(c.duration*30));i++){
    pose(i/30);
    if(i%7===0)samples.push(capture());
   }
  }
  return {samples,shots,clip,style,ledger,defaults:[...asset.defaultOutfit]};
 };
})()





