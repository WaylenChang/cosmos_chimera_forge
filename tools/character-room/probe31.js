(()=>{
 window.freeze=true;
 $('studioProp').value='off';
 $('wardrobeTools').querySelectorAll('button')[1].click();
 selectLayer('dressed');
 const v=views[0],V=THREE.Vector3,M=THREE.Matrix4;
 const role=asset.model.userData.rainProfile;
 const body=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 function shot(kind){
  const yeh=role==='yeh_chengxi',rain=role==='amemori_sumiha';
  const [bone,point,angle]={
    leg:['LeftUpperLeg',[.10,yeh?.75:rain?.82:.61,-.012],[.23,-.42,.19]],
    arm:['LeftLowerArm',[rain?.395:yeh?.344:.396,yeh?1.317:1.347,yeh?.025:0],[.20,.15,-.16]],
    back:['Chest',[0,1.02,-.21],[.18,-.12,-.78]]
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
 window.sample31=(style,clip)=>{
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

  const shots={},curves={},attachments=[];
  pose(0);
  const visible=v.meshes.map(e=>e.mesh).filter(m=>m.visible);
  const loose=visible.filter(m=>m.userData.wardrobeSlot==='pack'&&/^(Fringe|Cord)([.]|$)/.test(m.userData.name||m.name));
  for(const m of loose)attachments.push(m.geometry.attributes.position.clone());
  for(let i=0;i<=24;i++){
   pose(i/30);
   for(const q of v.fabric26.tailor.chains){
    if(!q.grid||!/^(Tie|Webbing)/.test(q.key))continue;
    const p=q.grid.attributes.position,at=j=>new V().fromBufferAttribute(p,j*7+3);
    const a=at(0),b=at(14),dir=b.clone().sub(a).normalize();
    let bend=0;
    for(let j=1;j<14;j++)bend=Math.max(bend,at(j).sub(a).cross(dir).length()*1000);
    (curves[q.key]??=[]).push(+bend.toFixed(2));
   }
   if(i===0||i===11){
    for(const kind of ['back','leg','arm'])shots[kind+i]=shot(kind);
   }
  }
  const offsets=loose.map((m,i)=>{
   const a=attachments[i],b=m.geometry.attributes.position;
   let peak=0;
   for(let j=0;j<a.count;j++)peak=Math.max(peak,new V().fromBufferAttribute(a,j).distanceTo(new V().fromBufferAttribute(b,j)));
   return peak*1000;
  });
  if(role==='roen'){
   if(Object.keys(curves).length!==4||Object.values(curves).some(a=>!(Math.max(...a)-Math.min(...a)>1)))throw Error('Missing bend');
  }else if(offsets.length!==(role==='yeh_chengxi'?3:2)||offsets.some(x=>!(x>.1)))throw Error('Missing cord motion '+offsets);
  asset.outfit.set('pack','off');applyVisibility();pose(0);
  shots.bareBack=shot('back');
  selectLayer('body');pose(0);
  shots.bodyArm=shot('arm');shots.bodyLeg=shot('leg');
  selectLayer('dressed');
  return {role,style,clip,curves,offsets,shots,meshes:visible.map(m=>m.name)};
 };
})()
