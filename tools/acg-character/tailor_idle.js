// Run the three contact scopes separately on the same rendered pose.
function intersections(v,body,scope){
 let tested=0;
 const wrist=scope==='hand',bottoms=scope==='outfit';
 const T=THREE,V=T.Vector3,ray=new T.Ray(),hit=new V(),hands=[],cloth=[];
 function edges(a,b){
  for(let i=0;i<3;i++){
   const x=a[i],y=a[(i+1)%3];
   ray.origin.copy(x);ray.direction.subVectors(y,x).normalize();
   if(ray.intersectTriangle(...b,false,hit)&&x.distanceToSquared(hit)<x.distanceToSquared(y))return true;
  }
 }
 function collect(m,hand,side=0){
  const g=m.geometry,p=g.attributes.position,ix=g.index.array;
  const points=[],box=new T.Box3(),faces=[],bounds=new T.Box3();
  function point(i){
   if(points[i])return points[i];
   const q=new V().fromBufferAttribute(p,i);
   if(m.isSkinnedMesh)m.boneTransform(i,q);
   q.applyMatrix4(m.matrixWorld);box.expandByPoint(q);
   return points[i]=q;
  }
  const end=Math.min(ix.length,g.drawRange.start+g.drawRange.count);
  for(let k=g.drawRange.start;k<end;k+=3){
   if(wrist&&m===body&&Math.max(...[0,1,2].map(j=>side*p.getX(ix[k+j])))<.475)continue;
   if(!hand&&!wrist){
    if(!/^Draped_silk|^Sleeve binding/.test(m.name))continue;
    if((!bottoms||!/^Sleeve binding/.test(m.name))&&Math.min(...[0,1,2].map(j=>Math.floor(ix[k+j]%2337/57)))<10)continue;
   }
   if(!hand)tested++;
   const a=point(ix[k]),b=point(ix[k+1]),c=point(ix[k+2]);
   if(!hand&&!hands.some(h=>h.box.intersectsBox(bounds.setFromPoints([a,b,c]))))continue;
   faces.push({a:[a,b,c],box:new T.Box3().setFromPoints([a,b,c])});
  }
  if(faces.length)(hand?hands:cloth).push({box,faces,name:m.name});
 }

 if(wrist)for(const side of [-1,1])collect(body,true,side);
 else if(!bottoms)collect(body,true);
 v.clone.traverseVisible(m=>{
  if(m.isSkinnedMesh&&m.userData.wardrobeSlot===(bottoms?'bottoms':'hands'))collect(m,true);
 });
 v.clone.traverseVisible(m=>{
  if(m.geometry&&(m.userData.drapeSide||/^Sleeve binding$/.test(m.name)))collect(m,false);
 });
 const results={};const detail={};
 for(const h of hands)for(const c of cloth){
  if(!h.box.intersectsBox(c.box))continue;
  const near=h.faces.filter(f=>f.box.intersectsBox(c.box)).sort((a,b)=>a.box.min.y-b.box.min.y);
  for(const f of c.faces){
   if(!h.box.intersectsBox(f.box))continue;
   for(const g of near){if(g.box.min.y>f.box.max.y)break;if(f.box.intersectsBox(g.box)&&(edges(f.a,g.a)||edges(g.a,f.a))){
    const key=h.name+'/'+c.name;results[key]=(results[key]||0)+1;
    if(!detail[key])detail[key]=['Left','Right'].map(side=>hit.clone().applyMatrix4(v.fabric26.streams.get(side).frame.clone().invert()).toArray().map(x=>Math.round(x*1000)));
   }
  }}
 }
 return {tested,results,detail,hands:hands.map(m=>m.name),cloth:cloth.map(m=>m.name)};
}
function measureSleeves(v){
 const V=THREE.Vector3;
 const measures=[];
 for(const side of ['Left','Right']){
  const pieces=v.fabric26.parts.filter(q=>q.key===side&&q.binding&&q.mesh.visible);
  if(pieces.length!==2)throw Error('Sleeve missing');
  const inv=v.fabric26.streams.get(side).frame.clone().invert();
  const at=(q,i)=>{
   const p=new V().fromBufferAttribute(q.geo.attributes.position,i);
   return q.mesh.boneTransform(i,p).applyMatrix4(q.mesh.matrixWorld).applyMatrix4(inv);
  };
  let lipAngle=0,seam=0,error=0,angle=0,min=Infinity;
  for(const start of [0,2280,2337,4617])for(let k=start;k<start+57;k++)seam=Math.max(seam,at(pieces[0],k).distanceTo(at(pieces[1],k)));
  for(let j=0;j<=40;j++){
   const i=j*57+56;
   const [a,b]=pieces.map(q=>at(q,i));
   for(const q of pieces){
    const lip=q.lip.geometry.attributes.position;
    const end=new V().fromBufferAttribute(lip,4674+j);
    q.lip.boneTransform(4674+j,end).applyMatrix4(q.lip.matrixWorld).applyMatrix4(inv);
    const tangent=q.lip.boneTransform(i,new V()).applyMatrix4(q.lip.matrixWorld).applyMatrix4(inv).sub(end).normalize();
    lipAngle=Math.max(lipAngle,Math.acos(Math.min(1,tangent.x*(side==='Left'?1:-1)))*180/Math.PI);
    const delta=at(q,i).sub(at(q,i-3)).normalize();
    angle=Math.max(angle,Math.acos(Math.min(1,delta.x*(side==='Left'?1:-1)))*180/Math.PI);
    error=Math.max(error,Math.abs(Math.abs(at(q,i).x)-.405));
   }
   if(j>0&&j<40)min=Math.min(min,a.distanceTo(b));
  }
  const frame=inv.clone().invert();
  const base=new V(side==='Left'?.405:-.405,1.323,0).applyMatrix4(frame);
  const relative=i=>at(pieces[0],i).add(at(pieces[1],i)).multiplyScalar(.5).applyMatrix4(frame).sub(base).multiplyScalar(1000).toArray();
  const hem=[24,32,40,48,56].map(i=>relative(2280+i));
  const axis=new V(side==='Left'?1:-1,0,0).transformDirection(frame).toArray();
  const lengths=[];
  for(const q of pieces)for(const layer of [0,2337])for(const col of Array.from({length:57},(_,i)=>i)){
   const rest=q.source.attributes.position;
   const ref=i=>new V().fromBufferAttribute(rest,i);
   let sewn=0,live=0,worst=0;
   for(let j=11;j<=40;j++){
    const i=layer+57*j+col;
    const l=ref(i).distanceTo(ref(i-57)),m=at(q,i).distanceTo(at(q,i-57));
    sewn+=l;live+=m;worst=Math.max(worst,Math.abs(m/l-1));
   }
   lengths.push([1000*sewn,1000*live,worst]);
  }
  const tape=[];
  for(const q of pieces)for(const layer of [0,41])for(let k=0;k<=4;k++){
   const pos=i=>q.lip.boneTransform(i,new V()).applyMatrix4(q.lip.matrixWorld).applyMatrix4(inv);
   let total=0,prev=pos(q.tapeIndex(layer+10,k,0));
   for(let j=10;j<40;j++)for(let h=1;h<=5;h++){
    const v=pos(q.tapeIndex(layer+j,k,h));
    total+=v.distanceTo(prev);prev=v;
   }
   const ref=lengths[(pieces.indexOf(q)*2+layer/41)*57+52+k][0];
   tape.push(1000*total-ref);
  }
  const crosses=[];
  for(const layer of [0,2337]){
   const loop=[];
   for(let i=0;i<40;i++)loop.push(at(pieces[0],layer+57*i+56));
   for(let i=40;i>0;i--)loop.push(at(pieces[1],layer+57*i+56));
   const orient=(a,b,c)=>(b.y-a.y)*(c.z-a.z)-(b.z-a.z)*(c.y-a.y);
   for(let i=0;i<80;i++)for(let j=i+2;j<80;j++){
    const a=loop[i],b=loop[(i+1)%80],c=loop[j],d=loop[(j+1)%80];
    if(orient(a,b,c)*orient(a,b,d)<0&&orient(c,d,a)*orient(c,d,b)<0)crosses.push([layer,i,j]);
   }
  }
  measures.push({full:pieces.map(q=>Array.from({length:57},(_,c)=>Array.from({length:41},(_,j)=>at(q,57*j+c).applyMatrix4(frame).sub(base).multiplyScalar(1000).toArray().map(Math.round)))),grid:pieces.map(q=>[0,24,40,56].map(col=>Array.from({length:41},(_,j)=>{
   const i=57*j+col;return [...new V().fromBufferAttribute(q.source.attributes.position,i).toArray(),...at(q,i).toArray()].map(n=>Math.round(n*10000)/10)}))),gravity:new V(0,-1,0).transformDirection(inv).toArray(),tape,lipAngle,crosses,lengths,hem,axis,tip:at(pieces[0],2336).toArray(),seam:seam*1000,error:error*1000,angle,min:min*1000});
 }
 return {measures};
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
  const [bone,point,angle]={
    three:['Chest',[.17,.97,-.075],[.97,-.12,-.93]],
    back:['Hips',[0,.88,0],[.43,.16,-3.54]],
    full:['Chest',[0,.87,0],[.32,.08,3.35]],
    sleeves:['Chest',[0,1.042,0],[0,-.22,1.56]],
    drape:['Chest',[.24,.94,-.06],[1.12,.01,-.31]],
    low:['Chest',[0,1.05,0],[.08,.1,-1.45]],
    mouth:['LeftLowerArm',[.405,1.294,-.057],[.56,0,0]],axis:['LeftLowerArm',[.405,1.294,-.057],[.56,0,0]],edge:['LeftLowerArm',[.404,1.33,-.135],[.48,.66,.06]]
  }[kind];
  const skin=body.skeleton,id=skin.bones.findIndex(b=>b.name===bone);
  const frame=new M().multiplyMatrices(skin.bones[id].matrixWorld,skin.boneInverses[id]);
  const cam=v.camera.clone(),center=new V(...point).applyMatrix4(frame);
  cam.position.copy(center).add(new V(...angle).applyMatrix3(new THREE.Matrix3().setFromMatrix4(frame)));
  cam.up.set(0,['axis','mouth'].includes(kind)?.46:1,['axis','mouth'].includes(kind)?.89:0).transformDirection(frame);
  cam.lookAt(center);cam.aspect=1;cam.fov=33;cam.near=['axis','mouth'].includes(kind)?.558:kind==="arm"?.18:.03;cam.zoom=1;cam.updateProjectionMatrix();
  const old=renderer.getViewport(new THREE.Vector4()),test=renderer.getScissorTest();
  const n=Math.min(760,...renderer.getSize(new THREE.Vector2()).toArray());
  renderer.setScissorTest(false);renderer.setViewport(0,0,n,n);const hidden=[];
  if(['axis','edge','mouth'].includes(kind)){
   for(const {mesh:m} of v.meshes)if(m.visible&&m.userData.drapeSide!=='L'){hidden.push(m);m.visible=false}
  }
  const saved=[];
  if(kind==='axis'){
   v.clone.traverseVisible(m=>{
    if(m.isMesh&&m.name!=='Sleeve binding'){
     saved.push([m,m.material]);m.material=[];
    }
   });
  }
  renderer.render(v.scene,cam);
  for(const [m,mat] of saved)m.material=mat;
  for(const m of hidden)m.visible=true;
  const canvas=document.createElement("canvas");canvas.width=canvas.height=760;
  const w=n*renderer.getPixelRatio(),dom=renderer.domElement;
  canvas.getContext("2d").drawImage(dom,0,dom.height-w,w,w,0,0,760,760);
  renderer.setViewport(old);renderer.setScissorTest(test);
  return canvas.toDataURL("image/jpeg",.95);
 }
 $('paintPreview').value='paint';
 const clips=[...asset.actualClips];
 window.catalog=clips.map(([id,c])=>[id,c.name,c.duration]);
 window.audit=async(style,index,fps)=>{
  for(const [slot] of asset.outfit)asset.outfit.set(slot,asset.defaultOutfit.get(slot)==='off'?'off':style);
  applyVisibility();
  const [id,c]=clips[index],D=c.duration;
  if(role!=='amemori_sumiha'||c.name!=='chr_idle'||fps!==30||!(D>0))throw Error('Expected Amemori idle at 30 Hz');
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  function pose(t){
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);
   window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  }
  const pack=[...asset.outfit].find(([k])=>k==='pack');
  if(!pack)throw Error('Missing pack slot');
  for(const mode of ['body','off','on']){
   selectLayer(mode==='body'?'body':'dressed');
   asset.outfit.set('pack',mode==='on'?style:'off');
   applyVisibility();pose(0);
  }

  for(let i=0;i<=22;i++)pose(i/30);
  const loaded=intersections(v,body,'body').results;const still=['axis','edge','full','low','sleeves','drape'].map(shot);
  asset.outfit.set('pack','off');applyVisibility();pose(22/30);
  return {outfit:intersections(v,body,'outfit'),loaded,contact:intersections(v,body,'body'),hand:intersections(v,body,'hand'),rims:measureSleeves(v).measures,tex:still.concat(['low','sleeves','drape','three','mouth'].map(shot)),clip:c.name,index,style,fps,role};
 };
})();
