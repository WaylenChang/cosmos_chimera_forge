(()=>{
 window.freeze=true;
 const v=views[0],V=THREE.Vector3,M=THREE.Matrix4,role=asset.model.userData.rainProfile;
 const body=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
  function shot(kind){
  const yeh=role==='yeh_chengxi',rain=role==='amemori_sumiha';
  const [bone,point,angle]={
    straight:['Hips',[0,1.323,0],[0,.02,.78]],
    angle:['Hips',[0,1.323,0],[.69,.08,.78]],
    left:['Hips',[0,1.323,0],[-0.72,.02,0]],
    profileR:['Hips',[0,1.323,0],[0.72,.02,0]],
    behind:['Hips',[0,1.323,0],[0,.04,-.73]],
    high:['Hips',[0,1.36,0],[.39,.52,-.46]],
    neck77:['UpperChest',[0,1.357,0],[.49,.14,.33]],
    nape77:['UpperChest',[0,1.357,0],[-.49,.12,-.35]],
    face:yeh?['Hips',[0,1.207,.04],[0,0,.96]]:['UpperChest',[0,1.392,.04],[0,.085,.64]],
    detail:yeh?['Hips',[0,1.197,.04],[.33,.07,.70]]:['UpperChest',[0,1.394,.035],[.09,.36,.34]],
    reverse:yeh?['Hips',[0,1.10,0],[0,.02,-.79]]:['UpperChest',[0,1.395,0],[.06,.46,-.36]],
    profile:['Hips',[0,.88,0],[-3.5,.26,.64]],
    back:['Hips',[0,.88,0],[.43,.16,-3.54]],
    shoulder:['UpperChest',[0,1.38,0],[.34,.6,.45]],hip:['Hips',[0,.875,0],[.37,-.12,1.03]],arm:['LeftLowerArm',[.33,1.24,0],[.88,-.24,.38]],shoe:['LeftFoot',[.1,.14,0],[.6,.08,.69]],under:['Chest',[0,.85,0],[.22,-.76,.81]],portrait:['Chest',[0,1.52,0],[-.18,.04,1.01]],
    full:['Chest',[0,.87,0],[.32,.08,3.35]],
    front:['Chest',[0,1.327,0],[.14,.13,.86]],
    side:['Chest',[0,1.35,0],[.84,.13,.26]],
    rear:['Chest',[0,1.37,-.04],[.19,.17,-.86]],
    top:['Chest',[0,1.39,0],[.53,.58,-.4]],
    lift:['Chest',[0,1.166,0],[.46,.04,2.28]],
    sleeves:['Chest',[0,1.042,0],[0,-.22,1.56]],
    drape:['Chest',[.19,.98,0],[.83,.04,-.37]],
    low:['Chest',[0,1.05,0],[.08,.1,-1.45]],
    axis:['LeftLowerArm',[.404,1.33,-.135],[.94,.01,.045]],edge:['LeftLowerArm',[.404,1.33,-.135],[.48,.66,.06]],right:['RightLowerArm',[-.47,1.32,0],[-.28,-.2,-.28]],wrist:['LeftLowerArm',[.399,1.308,0],[.24,.16,-.18]]
  }[kind]||['Hips',[0,1,0],[0,0,1]];
  const skin=body.skeleton,id=skin.bones.findIndex(b=>b.name===bone);
  const frame=new M().multiplyMatrices(skin.bones[id].matrixWorld,skin.boneInverses[id]);
  const cam=v.camera.clone(),center=new V(...point).applyMatrix4(frame);
  cam.position.copy(center).add(new V(...angle).applyMatrix3(new THREE.Matrix3().setFromMatrix4(frame)));
  cam.up.set(0,1,0).transformDirection(frame);
  cam.lookAt(center);cam.aspect=1;cam.fov=33;cam.near=kind==="axis"?.915:kind==="arm"?.18:.03;cam.zoom=1;cam.updateProjectionMatrix();
  const old=renderer.getViewport(new THREE.Vector4()),test=renderer.getScissorTest();
  const n=Math.min(320,...renderer.getSize(new THREE.Vector2()).toArray());
  renderer.setScissorTest(false);renderer.setViewport(0,0,n,n);const hidden=[];
  if(['axis','edge'].includes(kind)){
   for(const {mesh:m} of v.meshes)if(m.visible&&m.userData.drapeSide!=='L'){hidden.push(m);m.visible=false}
  }
  if(kind==='Right'||kind==='Left'){
   const pair=panels.filter(q=>q.key===kind);
   const [a,b]=pair.map(q=>probe(q).map(v=>new V(...v)));
   const top=a[0],end=a[40],across=a[5].clone().sub(b[5]);
   const center=top.clone().lerp(end,.48);
   const axis=new V().subVectors(end,top).cross(across).normalize();
   const arm=v.bones.get(kind+'LowerArm').getWorldPosition(new V());
   if(axis.dot(top.clone().sub(arm))<0)axis.negate();
   cam.position.copy(center).addScaledVector(axis,1.14);cam.up.set(0,1,0);cam.lookAt(center);
   for(const {mesh:m} of v.meshes)if(m.visible&&!pair.some(q=>q.mesh===m)){hidden.push(m);m.visible=false}
  }
  renderer.render(v.scene,cam);
  for(const m of hidden)m.visible=true;
  const canvas=document.createElement("canvas");canvas.width=canvas.height=320;
  const w=n*renderer.getPixelRatio(),dom=renderer.domElement;
  canvas.getContext("2d").drawImage(dom,0,dom.height-w,w,w,0,0,320,320);
  renderer.setViewport(old);renderer.setScissorTest(test);
  return canvas.toDataURL("image/jpeg",.95);
 }


 const results=[],pictures={};
 const panels=v.fabric26.parts.filter(q=>q.binding);
 if(panels.length!==4)throw Error('panel inventory');

 function probe(q,rest=false){
  const m=q.mesh,p=(rest?q.source:q.geo).attributes.position;
  return Array.from({length:41},(_,r)=>{
   const i=57*r+56,a=new V().fromBufferAttribute(p,i);
   return (rest?a:m.boneTransform(i,a).applyMatrix4(m.matrixWorld)).toArray();
  });
 }
 const bind=panels.map(q=>probe(q,true));
 const [id,c]=[...asset.actualClips].find(([,c])=>c.name==='chr_mine_pick');
 v.mixer.stopAllAction();v.clip=c;v.id=id;
 const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
 action.clampWhenFinished=true;action.reset().play();
 const n=Math.round(c.duration*30);
 for(let j=0;j<=n+45;j++){
  const t=Math.min(j,n-1)*c.duration/n;
  action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
  window.freeze=j>0;
  v.clone.updateMatrixWorld(true);window.fitFrame(v,j*c.duration/n);v.clone.updateMatrixWorld(true);
  window.freeze=true;
  const points=panels.map(q=>probe(q));
  results.push({j,points});
  if([0,8,15,18,20,24,28,34,45,60,80].includes(j))pictures[j]=['sleeves','Right','Left'].map(shot);
 }
 return {summary:n,bind,pictures,results};
})()
