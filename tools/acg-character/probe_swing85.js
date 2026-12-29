(()=>{
 window.freeze=true;
 const v=views[0],clips=[...asset.actualClips],rows=[];
 const buttons=[...document.querySelectorAll('button')],initial=JSON.stringify([...asset.outfit]);
 const pictures={},max={},motion={},samples=[];
 let worst=0;
 for(const name of ['chr_idle','chr_walk','chr_run','chr_mine_pick']){
  const [id,c]=clips.find(([,clip])=>clip.name===name);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  function pose(t){
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
   return v.fabric26.swing85;
  }
  const s=pose(0);const drift=v.fabric26.parts.filter(p=>p.mesh.geometry!==p.mounted).map(p=>p.mesh.name);if(drift.length)throw Error('Drift '+drift);
  function snapshot(){
   return [...s.pieces.map(p=>p.p),...v.fabric26.parts.filter(p=>p.shaped).map(p=>p.geo.attributes.position)].map(p=>p.array.slice());
  }
  function compare(a,b){
   let peak=0;
   a.forEach((arr,i)=>{for(let j=0;j<arr.length;j++)peak=Math.max(peak,Math.abs(arr[j]-b[i][j]))});
   if(!Number.isFinite(peak))throw Error('Invalid geometry');
   return peak;
  }
  const n=Math.ceil(c.duration*24),dt=c.duration/n;
  for(let k=1;k<=n+2;k++){
   const t=k%n*dt;
   if(k===n)window.freeze=false;
   if(pose(t)!==s)throw Error('History lost');
   window.freeze=true;
   const row={name,t};
   for(const a of [...s.groups.values(),...s.hairNodes.map((h,i)=>({...h,key:'hair'+i}))]){
    const x=a.bob.x.length()*1000;
    if(!Number.isFinite(x))throw Error(a.key);
    row[a.key]=x;max[a.key]=Math.max(max[a.key]||0,x);
   }
   rows.push(row);
   if(k===Math.floor(n/2)){
    if(name==='chr_run'){
     const body=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
     const V=THREE.Vector3,M=THREE.Matrix4,role='amemori_sumiha';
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
  }[kind];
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
  renderer.render(v.scene,cam);
  for(const m of hidden)m.visible=true;
  const canvas=document.createElement("canvas");canvas.width=canvas.height=320;
  const w=n*renderer.getPixelRatio(),dom=renderer.domElement;
  canvas.getContext("2d").drawImage(dom,0,dom.height-w,w,w,0,0,320,320);
  renderer.setViewport(old);renderer.setScissorTest(test);
  return canvas.toDataURL("image/jpeg",.95);
 }

     pictures.run=['full','back','portrait','hip'].map(shot);
    }
    const before=snapshot();pose(t);const repeated=snapshot();worst=Math.max(worst,compare(before,repeated));
    if(worst>1e-5)throw Error(name+' '+JSON.stringify(before.map((arr,i)=>[s.pieces[i]?.m.name,compare([arr],[repeated[i]])]).filter(x=>x[1]>1e-5)));
    const saved=s.hairNodes.map(h=>h.local.clone());
    const joints=[...s.groups.values()].flatMap(a=>a.tail?[a,a.tail]:[a]);const rotations=joints.map(a=>a.q.clone());
    s.hairNodes.forEach(h=>h.local.setScalar(0));
    for(const a of joints)a.q.identity();
    const advance=s.advance;s.advance=()=>{};pose(t);
    const off=snapshot(),count=s.pieces.length;
    motion[name]=[compare(before.slice(0,count),off.slice(0,count)),compare(before.slice(count),off.slice(count))];
    s.advance=advance;s.hairNodes.forEach((h,i)=>h.local.copy(saved[i]));
    joints.forEach((a,i)=>a.q.copy(rotations[i]));pose(t);
   }
  }
  pose(.35*c.duration);pose(.02*c.duration);
  const a=snapshot();pose(.38*c.duration);pose(.02*c.duration);
  samples.push(compare(a,snapshot()));
 }
 buttons.find(b=>b.textContent==='全卸下').click();buttons.find(b=>b.textContent==='還原套裝').click();
 if(initial!==JSON.stringify([...asset.outfit]))throw Error('Remount failed');
 if(worst>1e-5||samples.some(x=>x>1e-5)||Object.values(motion).flat().some(x=>!(x>0)))throw Error(JSON.stringify({worst,samples,motion}));
 return {pictures,summary:{frames:rows.length,max,motion,worst,samples},rows};
})()
