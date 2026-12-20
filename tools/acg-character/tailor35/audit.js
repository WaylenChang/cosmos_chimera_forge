function scan35(){
 const role=asset.model.userData.rainProfile,v=views[0],T=THREE,V=T.Vector3,hit=new V(),ray=new T.Ray();
 const chest=v.fabric26.streams.get('hair').frame.clone().invert();
 const wear=[],garments=[],straps=[],results={},contact=[];
 if(role==='amemori_sumiha'){
  const widths=[],open=[];
  v.clone.traverseVisible(m=>{
   const p=m.geometry?.attributes?.position;
   if(m.name==='Sleeve gusset'){
    const a=new V().fromBufferAttribute(p,13*12),b=new V().fromBufferAttribute(p,13*12+12);
    widths.push(a.distanceTo(b)*1000);
   }
   if(m.name==='Sleeve return')open.push(new V().fromBufferAttribute(p,0).distanceTo(new V().fromBufferAttribute(p,24))*1000);
  });
  if(widths.length!==2||open.length!==2||![...widths,...open].every(Number.isFinite))throw Error('Missing sleeve surfaces');
  return {widths,open};
 }
 function read(m){
  const g=m.geometry,idx=g.index.array,p=g.attributes.position,ps=[];
  for(let i=0;i<p.count;i++){
   const pt=new V().fromBufferAttribute(p,i);m.boneTransform(i,pt).applyMatrix4(m.matrixWorld).applyMatrix4(chest);ps.push(pt)
  }
  const faces=[];
  for(let k=0;k<Math.min(idx.length,g.drawRange.count);k+=3){
   const pts=[ps[idx[k]],ps[idx[k+1]],ps[idx[k+2]]];
   const box=new T.Box3().setFromPoints(pts);
   faces.push({pts,box,k});
  }
  return {ps,faces,n:m.userData.name||m.name||'sailor'};
 }
 v.clone.traverseVisible(m=>{
  if(!m.isSkinnedMesh||!m.geometry.drawRange.count)return;
  const n=m.userData.name||m.name;
  if(/^(Windbreaker|Balloon sleeve|Jersey|Blouse|Puffed cotton|Underlayer)/.test(n))wear.push(read(m));
  if(/^(Shoulder harness|Shoulder strap|Shoulder pad|Harness pad)/.test(n))straps.push(read(m));
  if(/^Hood/.test(n)||/^Hood/.test(m.name)||m.parent?.userData?.name==='Sailor lapel')garments.push(read(m));
 });
 if(!garments.length||!straps.length)throw Error('Missing contact meshes '+[garments.length,straps.length]);
 function cuts(a,b){
  for(let i=0;i<3;i++){
   const x=a[i],y=a[(i+1)%3];ray.origin.copy(x);ray.direction.subVectors(y,x).normalize();
   if(ray.intersectTriangle(...b,false,hit)&&x.distanceToSquared(hit)<x.distanceToSquared(y))return true;
  }
 }
 for(const s of straps)for(const g of garments){
  let count=0;const ids=new Set();
  const box=new T.Box3().setFromPoints(g.ps);
  const sorted=g.faces.slice().sort((a,b)=>a.box.min.x-b.box.min.x);
  for(const a of s.faces){
   if(!box.intersectsBox(a.box))continue;
   for(const b of sorted){
    if(b.box.min.x>a.box.max.x)break;
    if(b.box.max.x<a.box.min.x)continue;
   if(a.box.intersectsBox(b.box)&&(cuts(a.pts,b.pts)||cuts(b.pts,a.pts))){
    count++;ids.add(Math.floor(a.k/(role==='roen'?72:120)));
   }
  }
  }
  if(count)results[s.n+'/'+g.n]=[count,[...ids]];
 }
 const tr=new T.Triangle(),cloth=[];
 const surfaces=garments.concat(wear);
 for(const s of straps.filter(s=>!s.n.includes('pad'))){
  const roen=role==='roen',w=roen?12:20;
  const spans=[],fitted=[];
  for(const j of (roen?[5,7,9,11,13]:[2,3,4,5,6])){
   let near=Infinity,nearest=Infinity;
   for(const a of s.ps.slice(j*w,(j+1)*w)){
    for(const g of surfaces)for(const f of g.faces){
     if(f.box.distanceToPoint(a)>=near)continue;
     tr.set(...f.pts);tr.closestPointToPoint(a,hit);
     if(!wear.includes(g))near=Math.min(near,hit.distanceTo(a));nearest=Math.min(nearest,hit.distanceTo(a));
    }
   }
   fitted.push(Math.round(nearest*10000)/10);spans.push(Math.round(near*10000)/10);
  }
  cloth.push(fitted);contact.push(spans);
 }
 if(contact.length!==2)throw Error('Missing strap sections');
 return {results,contact,cloth};
}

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
    face:['Hips',[0,.88,0],[.07,0,3.56]],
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
    wrist:['LeftLowerArm',[.399,1.308,0],[.24,.16,-.18]]
  }[kind];
  const skin=body.skeleton,id=skin.bones.findIndex(b=>b.name===bone);
  const frame=new M().multiplyMatrices(skin.bones[id].matrixWorld,skin.boneInverses[id]);
  const cam=v.camera.clone(),center=new V(...point).applyMatrix4(frame);
  cam.position.copy(center).add(new V(...angle).applyMatrix3(new THREE.Matrix3().setFromMatrix4(frame)));
  cam.up.set(0,1,0).transformDirection(frame);
  cam.lookAt(center);cam.aspect=1;cam.fov=33;cam.near=kind==="arm"?.18:.03;cam.zoom=1;cam.updateProjectionMatrix();
  const old=renderer.getViewport(new THREE.Vector4()),test=renderer.getScissorTest();
  const n=Math.min(320,...renderer.getSize(new THREE.Vector2()).toArray());
  renderer.setScissorTest(false);renderer.setViewport(0,0,n,n);renderer.render(v.scene,cam);
  const canvas=document.createElement("canvas");canvas.width=canvas.height=320;
  const w=n*renderer.getPixelRatio(),dom=renderer.domElement;
  canvas.getContext("2d").drawImage(dom,0,dom.height-w,w,w,0,0,320,320);
  renderer.setViewport(old);renderer.setScissorTest(test);
  return canvas.toDataURL("image/jpeg",.95);
 }
 $('paintPreview').value='paint';
 const clips=[...asset.actualClips];
 window.catalog=clips.map(([id,c])=>[id,c.name,c.duration]);
 window.audit=(style,index,fps)=>{
  for(const [slot] of asset.outfit)asset.outfit.set(slot,asset.defaultOutfit.get(slot)==='off'?'off':style);
  applyVisibility();
  const [id,c]=clips[index],D=c.duration;
  if(!(D>0))throw Error(c.name);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  function pose(t,held=false){
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);
   if(held)v.fabric26.time=t-1/fps;
   window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  }
  pose(0);
  const checks=[],tex=[],names=[],silk=role==='amemori_sumiha',tape=role==='roen';
  const watch=(m,n,ids)=>{
   const p=m.geometry.attributes.position;
   if(!m.visible||!p||!ids.length)throw Error('Missing '+n);
   names.push(n);checks.push(()=>ids.map(i=>{
    const a=new V().fromBufferAttribute(p,i);
    if(m.isSkinnedMesh)m.boneTransform(i,a);
    return a.applyMatrix4(m.matrixWorld);
   }));
  };
  if(tape){
   for(const q of v.fabric26.tailor.chains){
    const m=q.mesh.children.find(m=>m.geometry===q.grid);
    watch(m,q.key,[3,52,101]);
   }
  }else{
   for(const {mesh:m} of v.meshes){
    const n=m.userData.name||m.name;
    if(!m.visible||!m.isSkinnedMesh)continue;
    if(silk?!/^(Draped silk|Fringe\.00[23]|Ferrule\.00[23])/.test(n):! /^(Cord|Finial)(\.00[12])?$/.test(n))continue;
    let p=m.geometry.attributes.position,lo=0,hi=0;
    const attr=n.startsWith('Draped')?m.geometry.morphAttributes.position[0]:p;
    const value=i=>attr===p?-p.getY(i):attr.getX(i);
    for(let i=1;i<p.count;i++){if(value(i)>value(hi))hi=i;if(value(i)<value(lo))lo=i}
    let mid=0;
    for(let i=0;i<p.count;i++)if(Math.abs(value(i)-(value(hi)+value(lo))/2)<Math.abs(value(mid)-(value(hi)+value(lo))/2))mid=i;
    watch(m,n,[lo,mid,hi]);
   }
  }
  if(checks.length<6)throw Error(JSON.stringify(names));
  const read=()=>checks.flatMap(f=>f());
  const difference=(a,b)=>Math.max(...a.map((p,i)=>p.distanceTo(b[i])))*1000;
  const fit=[];
  const capture=()=>{
   const f=scan35();
   if(role==='yeh_chengxi'){
    const strips=v.meshes.filter(({mesh:m})=>m.userData.wardrobeSlot==='bottoms'&&/^(Inlay(\.00[12])?|Braid\.00[2-5])$/.test(m.userData.name||m.name));
    if(strips.length!==7||strips.some(({mesh:m})=>m.geometry.drawRange.count!==0))throw Error('Detached stripe enabled');
   }
   fit.push(f);for(const k of ['face','profile','back'])tex.push(shot(k))};
  const count30=Math.max(3,Math.ceil(D*30)),step=count30*fps/30,stop=Math.round(count30*.63)*fps/30;
  const joins=[];
  const named=n=>v.meshes.map(e=>e.mesh).find(m=>(m.userData.name||m.name)===n&&m.visible);
  const point=(m,i)=>{
   const a=new V().fromBufferAttribute(m.geometry.attributes.position,i);
   if(m.isSkinnedMesh)m.boneTransform(i,a);
   return a.applyMatrix4(m.matrixWorld);
  };
  const track=(n,f)=>joins.push({name:n,read:f,max:0,min:Infinity});
  if(tape){
   for(const q of v.fabric26.tailor.chains.filter(q=>q.key.endsWith('Tape'))){
    const m=q.mesh.children.find(m=>m.geometry===q.grid);
    const fold=v.fabric26.parts.find(k=>k.key===q.key&&k.mesh!==q.mesh).mesh;
    track(q.key,()=>{
     const p=fold.geometry.attributes.position;
     const center=new V();
     for(let i=0;i<p.count;i++)center.add(point(fold,i));
     return center.divideScalar(p.count).distanceTo(point(m,101))*1000;
    });
   }
  }else{
   const pairs=silk?[['Bedroll.002','Bedroll stay'],['Bedroll.002','Bedroll stay.001'],['Bedroll.004','Bedroll stay.002'],['Bedroll.004','Bedroll stay.003']]:[['Mug','Tie'],['Mug','Handle.001']];
   for(const [part,n] of pairs){
    const keeper=named(part).children.find(m=>m.name==='SewnKeeper'),mount=named(n);
    if(!keeper||!mount)throw Error(n);
    const meshPts=Array.from({length:mount.geometry.attributes.position.count},(_,i)=>point(mount,i));
    let best=Infinity,a,b,weights;
    const hit=new V(),tri=new THREE.Triangle(),indices=mount.geometry.index;
    for(let i=0;i<keeper.geometry.attributes.position.count;i+=2){
     const p=point(keeper,i);
     for(let j=0;j<indices.count;j+=3){
      const ix=[indices.getX(j),indices.getX(j+1),indices.getX(j+2)];
      tri.set(...ix.map(k=>meshPts[k]));
      tri.closestPointToPoint(p,hit);
      const dist=p.distanceToSquared(hit);
      if(dist<best){best=dist;a=i;b=ix;weights=tri.getBarycoord(hit,new V()).toArray()}
     }
    }
    track(n,()=>point(keeper,a).distanceTo(b.reduce((u,k,i)=>u.addScaledVector(point(mount,k),weights[i]),new V()))*1000);
   }
  }
  if(joins.length<2)throw Error('Missing anchors');
  function scan(){
   for(const j of joins){
    const d=j.read();if(!Number.isFinite(d))throw Error(j.name);
    j.min=Math.min(j.min,d);j.max=Math.max(j.max,d);
   }
  }
  function advance(last){
   for(let i=0;i<=last;i++){
    pose(D*i/step);scan();
    if((last===step||i===stop)&&[Math.floor(step*.22),stop,step].includes(i))capture();
   }
  }
  advance(step);
  advance(stop);
  const initial=read(),history=[],t=D*stop/step;
  let prev=initial;
  for(let i=1;i<=2*fps;i++){
   pose(t,true);scan();
   const a=read();history.push([difference(a,initial),difference(a,prev)]);prev=a;
   if(i===Math.round(fps*.2)||i===fps*2)capture();
  }
  const peak=Math.max(...history.map(a=>a[0])),tail=Math.max(...history.slice(-Math.ceil(fps*.25)).map(a=>a[1]));
  if(!Number.isFinite(peak+tail)||tex.length!==18||renderer.info.programs.some(p=>p.diagnostics?.runnable===false))throw Error('Invalid sample '+[peak,tail,tex.length]);
  return {tex,fit,joins,peak,tail,names,history,step,stop,t,D,clip:c.name,index,style,fps,role};
 };
})();
