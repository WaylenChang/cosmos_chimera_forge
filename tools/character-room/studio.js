"use strict";
(()=>{
 // Keep the sealed anatomy and all vertex attributes intact. Only the draw
 // index changes when a garment covers part of the continuous fitting skin.
 // Preserve the existing bend while sampling it closer to the bind stations.
 function relax(rows){
  const q=rows.map(m=>new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().extractRotation(m)).normalize());
  const p=rows.map(m=>new THREE.Vector3().setFromMatrixPosition(m));
  const arc=[0];
  for(let i=1;i<5;i++)arc.push(arc[i-1]+p[i].distanceTo(p[i-1]));
  return [0,19,42,69,101.1].map((station,i)=>{
   const dst=THREE.MathUtils.lerp(arc[i],arc[4]*station/101.1,.72);
   let j=0;
   while(j<3&&arc[j+1]<dst)j++;
   const t=(dst-arc[j])/Math.max(1e-8,arc[j+1]-arc[j]);
   return new THREE.Matrix4().compose(p[j].clone().lerp(p[j+1],t),q[j].clone().slerp(q[j+1],t),new THREE.Vector3(1,1,1));
  });
 }
 // Motion 40b stride and shoulder relaxation for the fitted Amemori rig.
 // Restore before the mixer evaluates even when it skips unchanged tracks.
 function apply40b(v,t,role){
  if(!v.mixer||!v.bones.has('LeftShoulderSection264'))return;
  if(!v.restore40b){
   const update=v.mixer.update;
   v.restore40b=new Map();
   v.mixer.update=function(dt){
    for(const [b,[q,p]] of v.restore40b){b.quaternion.copy(q);b.position.copy(p)}
    v.restore40b.clear();
    return update.call(this,dt);
   };
  }
  if(v.restore40b.size)return;
  const save=b=>{if(!v.restore40b.has(b))v.restore40b.set(b,[b.quaternion.clone(),b.position.clone()])};
  const V=THREE.Vector3,Q=THREE.Quaternion;
  const wp=b=>b.getWorldPosition(new V()),wq=b=>b.getWorldQuaternion(new Q());
  if(v.clip?.name==='chr_run'&&role!=='roen'&&!v.hold){
  const chest=v.bones.get('UpperChest');
  if(!chest)return;
  v.clone.updateMatrixWorld(true);
  const c=wq(chest);
  for(const side of ['Left','Right']){
   const upper=v.bones.get(side+'UpperArm'),lower=v.bones.get(side+'LowerArm');
   const dir=wp(lower).sub(wp(upper)).normalize().applyQuaternion(c.clone().invert());
   // Ease the backswing relative to the rib cage. Keep the elbow and wrist articulation.
   const back=Math.atan2(-dir.z,-dir.y);
   const excess=Math.max(0,back-.50);
   const turn=-(excess-.40*Math.tanh(excess/.40))*smoothMotion(Math.min(1,t/.2));
   if(!turn)continue;
   const axis=new V(1,0,0).applyQuaternion(c);
   const pivot=wp(upper);
   function rotate(b,f){
    if(!b)return;
    save(b);
    const q=new Q().setFromAxisAngle(axis,turn*f);
    const pos=wp(b).sub(pivot).applyQuaternion(q).add(pivot);
    b.position.copy(b.parent.worldToLocal(pos));
    b.quaternion.copy(wq(b.parent).invert().multiply(q).multiply(wq(b))).normalize();
    b.updateMatrixWorld(true);
   }
   rotate(upper,1);
   for(const start of side==='Left'?[264,272]:[260,268])
    for(let i=1;i<4;i++)rotate(v.bones.get(side+'ShoulderSection'+(start+i)),i/4);
  }
  }
  const chest=v.bones.get('UpperChest'),skin=[...v.skeletons.values()][0];
  v.clone.updateMatrixWorld(true);
  const inverse=chest.matrixWorld.clone().invert();
  for(const [side,start,arm] of [['Left',264,149],['Right',260,206]]){
   const rings=Array.from({length:4},(_,i)=>v.bones.get(side+'ShoulderSection'+(start+i)));
   const upper=v.bones.get(side+'ArmSection'+arm);
   const last=inverse.clone().multiply(upper.matrixWorld).multiply(skin.boneInverses[skin.bones.indexOf(upper)]);
   last.setPosition(new THREE.Vector3().setFromMatrixPosition(inverse.clone().multiply(upper.matrixWorld)));
   const next=relax([...rings.map(b=>b.matrix),last]);
   for(const offset of [0,8])for(let i=1;i<4;i++){
    const b=v.bones.get(side+'ShoulderSection'+(start+offset+i));
    save(b);
    const delta=new THREE.Vector3().setFromMatrixPosition(next[i]).sub(new THREE.Vector3().setFromMatrixPosition(rings[i].matrix));
    const rotation=new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().extractRotation(rings[i].matrix)).normalize().invert().multiply(new THREE.Quaternion().setFromRotationMatrix(next[i]));
    b.position.add(delta);
    b.quaternion.multiply(rotation).normalize();
   }
  }
  v.clone.updateMatrixWorld(true);
 }
 const coverage=new WeakMap();
 window.fitCoverage=(mesh,partial,joined)=>{
  const g=mesh.geometry.fittingSource||mesh.geometry, role=asset.model.userData.rainProfile;
  const on=key=>asset.outfit.get(key)!=='off';
  const inner=on('inner'),middle=on('middle'),outer=on('outer');
  const lower=joined||on('bottoms'),shoes=on('footwear'),hands=on('hands');
  const key=partial?[inner,middle,outer,lower,shoes,hands,asset.outfit.get('inner')].join('/'):'full';
  let saved=coverage.get(g);
  if(!saved){
   saved={indices:g.index.array.slice(),key:'full'};
   coverage.set(g,saved);
  }
  if(saved.key===key)return;
  const all=saved.indices, dst=g.index.array;
  let count=0;
  if(!partial){dst.set(all);count=all.length}
  else{
   const roen=role==='roen',yeh=role==='yeh_chengxi';
   const neck=roen?1.393:1.346;
   const hem=inner?(roen?1.05:asset.outfit.get('inner')==='alternate'?1.108:1.03):
     middle?(roen?1.067:yeh?1.145:1.041):outer?(roen?1.06:yeh?1.19:1.19):Infinity;
   const p=g.attributes.position.array;
   for(let i=0;i<all.length;i+=3){
    const a=all[i]*3,b=all[i+1]*3,c=all[i+2]*3;
    const x=Math.abs((p[a]+p[b]+p[c])/3),y=(p[a+1]+p[b+1]+p[c+1])/3;
    if(shoes&&y<(roen?.3:yeh?.32:.365))continue;
    if(hands&&x>.51&&x<.564&&y>1.25)continue;
    if(lower&&y>(roen?.63:yeh?.87:.79)&&y<(roen?1.005:yeh?1.059:.998))continue;
    const openJacket=roen&&outer&&!inner&&!middle;
    if(!openJacket&&y>hem&&y<neck&&x<(roen ? .139 : .12))continue;
    if((roen||yeh?outer:middle)&&x>.105&&x<(roen?.348:yeh?.301:.29)&&y>1.23&&y<1.375)continue;
    dst[count++]=all[i];dst[count++]=all[i+1];dst[count++]=all[i+2];
   }
  }
  g.setDrawRange(0,count);g.index.needsUpdate=true;saved.key=key;
 };
 const panel=document.createElement('div');
 panel.style.cssText='display:grid;gap:5px;padding:6px';
 const prop=document.createElement('select');
 prop.id='studioProp';
 prop.setAttribute('aria-label','共用手持道具');
 prop.add(new Option('依動作切換道具','auto'));
 prop.add(new Option('收起道具','off'));
 const message=document.createElement('small');
 const models=new Map();
 let tools=[];
 const wardrobe=document.createElement('div');
 wardrobe.style.cssText='display:grid;grid-template-columns:1fr 1fr;gap:5px;width:100%';
 for(const [label,reset] of [['全卸下',false],['還原套裝',true]]){
  const button=document.createElement('button');
  button.textContent=label;
  button.style.cssText='width:100%;height:30px';
  button.onclick=()=>{
   for(const option of $('wardrobeSlot').options){
    const defaultsOff=asset.defaultOutfit.get(option.value)==='off';
    asset.outfit.set(option.value,reset&&!defaultsOff?'original':'off');
   }
   $('wardrobeStyle').value=asset.outfit.get($('wardrobeSlot').value);
   selectLayer('dressed');
  };
  wardrobe.append(button);
 }
 const title=document.createElement('strong');
 title.textContent='共用手持道具';
 const propsBox=document.createElement('div');
 propsBox.style.cssText='display:grid;gap:5px;width:100%;margin-top:6px';
 propsBox.append(title,prop,message);
 prop.onchange=()=>{message.textContent=''};
 async function loadProps(){
  const res=await fetch('/shared/tools.json');
  if(!res.ok)throw Error('共用道具目錄未載入');
  tools=(await res.json()).tools;
  for(const item of tools)prop.add(new Option(item.name_zh,item.tool_id));
 }
 // game_actions.md uses a 30 Hz event clock. The exported throws lead
 // with the right hand, while non-throw previews use the catalog socket.
 const releaseFrames={chr_throw_card:12,chr_throw_bead:15,chr_throw_cube:18};
 // Align the measured forward swing to the event without changing clip duration.
 const forwardFrames={chr_throw_card:6,chr_throw_bead:5.5,chr_throw_cube:14};
 function throwTime(clip,t){
  const cut=releaseFrames[clip.name]/30, source=forwardFrames[clip.name]/30;
  if(!cut)return t;
  const speed=clip.name==='chr_throw_bead'?1.28:1.34;
  if(t<=cut){
   const u=t/cut,k=(speed*cut/source-1)/3;
   return source*u*(1-k+k*u**3);
  }
  const span=clip.duration-cut,u=(t-cut)/span;
  const remaining=clip.duration-source;
  return source+remaining*u+(speed*span-remaining)*u*(1-u)**2;
 }
 const rawTime=clipTime;
 clipTime=(view,elapsed)=>{
  const t=rawTime(view,elapsed);
  return asset?.model.userData.rainProfile?throwTime(view.clip,t):t;
 };
 const profileHands={roen:[.506,1.344,0],yeh_chengxi:[.508,1.319,.024],amemori_sumiha:[.509,1.324,0]};
 const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
 function clearGrip(view){
  for(const entry of view.gripDraws||[]){
   if(entry.mesh.geometry===entry.draw)entry.mesh.geometry=entry.base;
   entry.draw.dispose();
  }
  view.gripDraws=null;
  view.studioFlight=null;
 }
 function preparePads(view,copy,side,origin,kind){
  const T=THREE,V=T.Vector3;
  const card=kind==='CaptureCard',cube=kind==='CaptureCube',ball=kind==='CaptureBead';
  const box=new T.Box3().setFromObject(copy),size=box.getSize(new V());
  const center=box.getCenter(new V());
  // Keep shared files unchanged. Fit a portable preview to the palm.
  const scale=card?.73:cube?.62:ball?.59:Math.min(1,.089/Math.max(size.x,size.z));
  copy.scale.setScalar(scale);
  if(card)copy.rotation.set(Math.PI/2,0,Math.PI/2);
  else if(!ball&&!cube)copy.rotation.x=Math.PI/2;
  const depth=card?.018:cube?.056:ball?.060:.023+size.z*scale*.5;
  const pivot=origin.clone().add(new V(side*(card?.144:.096),-depth,card?.012:0));
  copy.position.copy(pivot).sub(center.multiplyScalar(scale).applyQuaternion(copy.quaternion));
  copy.updateMatrixWorld(true);
  const ray=new T.Raycaster(),cache=new Map();
  function radius(angle,z){
   const key=Math.round(angle*35)*1000+Math.round(z*500);
   if(cache.has(key))return cache.get(key);
   const axis=new V(side*Math.sin(angle),Math.cos(angle),0);
   const start=pivot.clone().add(new V(0,0,z)).addScaledVector(axis,.4);
   ray.set(start,axis.negate());
   const hit=ray.intersectObject(copy,true)[0];
   const r=hit?.distance<.4?.4-hit.distance:0;
   cache.set(key,r);return r;
  }
  view.gripDraws=[];
  const full=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh.visible;
  for(const {mesh} of view.meshes){
   const body=mesh.userData.fittingOnlyLayer==='body';
   if(!mesh.visible||(!body&&!/^(Finger(?:[0-9]|$)|Exposed_?fingertip|Nail|Thumb(?:[0-9]|$)|Knuckle)/i.test(mesh.name)))continue;
   const base=mesh.geometry,p=base.attributes.position;
   const ids=[],target=[],open=[];
   for(let i=0;i<p.count;i++){
    const x=side*p.getX(i)-side*origin.x,y=p.getY(i)-origin.y,z=p.getZ(i)-origin.z;
    if(x<.026)continue;
    const thumb=body?(z>.034&&x<.090&&y<-.005):mesh.name.startsWith('Thumb');
    let u=x,v=y,w=z;
    if(thumb){
     const f=smooth((x-.026)/.059);
     // Oppose the pads from the thumb side, or under the thin card.
     const edge=card?.023:cube?.039:ball?.045:.04;
     w+=f*(edge-(full?.061:.057));
     v+=f*((card?-.031:-depth)+(full?.018:.020));
    }else{
     if(x<.065)continue;
     const f=smooth((x-.065)/.035);
     if(card){
      // Keep the remaining fingers clear of the card's trailing edge.
      v-=f*(z>-.006?.004:.002);
     }else{
      const a=Math.min(1.65,Math.max(0,(x-.096)/.048));
      const r=radius(a,z);
      const pad=r+(body?.007:.009);
      const reach=Math.max(.026,pad);
      u+=f*(.096+Math.sin(a)*(reach+y)-x)*smooth((x-.088)/.028);
      v+=f*(-depth+Math.cos(a)*(reach+y)-y);
     }
    }
    ids.push(i);target.push(origin.x+side*u,origin.y+v,origin.z+w);
    // Lead the opening with thumb opposition, then extend the pads.
    const tip=smooth((x-(thumb?.035:.068))/(thumb?.046:.057));
    open.push(0,tip*(thumb?(card?-.016:-.001):.013),thumb?tip*.014:0);
   }
   if(!ids.length)continue;
   // Correct the pad envelope against the actual colored GLB triangles.
   // Cast from outside so a hollow decorative inset cannot pull a pad inside.
   {
    const q=new V(),axis=new V(),outside=new V();
    const contacts=new Map();
    const clearance=.00028;
    for(let j=0;j<ids.length;j++){
     q.fromArray(target,j*3);
     const reach=side*(q.x-origin.x);
     if(reach<.052)continue;
     const thumb=body?(p.getZ(ids[j])-origin.z>.034&&reach<.09):mesh.name.startsWith('Thumb');
     if(card)axis.set(0,thumb?-1:1,0);
     else axis.subVectors(q,pivot).normalize();
     outside.copy(q).addScaledVector(axis,.18);
     ray.set(outside,axis.clone().negate());
     const hit=ray.intersectObject(copy,true)[0];
     if(!hit)continue;
     const gap=hit.distance-.18;
     if(gap>.009||gap<-.012)continue;
     const key=body?(thumb?'thumb':Math.round((p.getZ(ids[j])-origin.z+.027)/.018)):mesh.name;
     const list=contacts.get(key)||[];
     list.push({j,axis:axis.clone(),gap});
     contacts.set(key,list);
    }
    for(const list of contacts.values()){
     const closest=Math.min(...list.map(o=>o.gap));
     const pull=Math.min(.002,Math.max(0,closest-clearance));
     for(const {j,axis,gap} of list){
      const pressure=Math.max(0,clearance-gap);
      const correction=pressure>0?pressure:-pull*smooth((.009-gap)/.006);
      q.fromArray(target,j*3).addScaledVector(axis,correction).toArray(target,j*3);
     }
    }
   }
   // Clone only the changing stream. Retain skin, morph and coverage indices.
   const draw=new T.BufferGeometry();
   draw.fittingSource=base;draw.index=base.index;draw.attributes={...base.attributes,position:p.clone()};
   draw.morphAttributes=base.morphAttributes;draw.morphTargetsRelative=base.morphTargetsRelative;
   draw.drawRange=base.drawRange;draw.groups=base.groups;
   mesh.geometry=draw;
   view.gripDraws.push({mesh,base,draw,ids,target,open});
  }
 }
 function gripAmount(view,weight,spread=0){
  if(view.gripWeight===weight&&view.gripSpread===spread&&!view.padCorrection)return;
  view.padCorrection=false;
  view.gripSpread=spread;
  view.gripWeight=weight;
  for(const {base,draw,ids,target,open} of view.gripDraws||[]){
   const p=base.attributes.position.array,out=draw.attributes.position;
   for(let i=0;i<ids.length;i++)for(let j=0;j<3;j++){
    const k=ids[i]*3+j;
    out.array[k]=p[k]+weight*(target[i*3+j]-p[k])+spread*open[i*3+j];
   }
   out.needsUpdate=true;
  }
 }
 function separatePads(view,age){
  // Work in the moving prop frame. Resolve from the authored hand pose on
  // every seek, never integrate a previous correction into the next frame.
  const obj=view.studioProp,f=view.studioFlight;
  if(age>.14||!obj.name.startsWith('Capture'))return;
  if(age<-.048&&obj.name!=='CaptureBead')return;
  const T=THREE,point=new T.Vector3(),hand=f.socket.parent;
  hand.updateWorldMatrix(true,false);
  obj.updateWorldMatrix(true,false);
  const toProp=obj.matrixWorld.clone().invert().multiply(hand.matrixWorld).multiply(f.handInverse);
  const toBind=toProp.clone().invert();
  const ball=obj.name==='CaptureBead',card=obj.name==='CaptureCard';
  const box=card?[.05,.095,.010]:[.056,.056,.056];
  for(const {draw,ids} of view.gripDraws){
   const pos=draw.attributes.position;
   for(const i of ids){
    point.fromBufferAttribute(pos,i).applyMatrix4(toProp);
    if(ball){
     if(point.lengthSq()>.0703**2)continue;
     point.setLength(.0703);
    }else{
     const dx=box[0]-Math.abs(point.x),dy=box[1]-Math.abs(point.y),dz=box[2]-Math.abs(point.z);
     if(Math.min(dx,dy,dz)<0)continue;
     const axis=dx<dy&&dx<dz?'x':dy<dz?'y':'z';
     point[axis]+=Math.sign(point[axis])*(Math.min(dx,dy,dz)+.0003);
    }
    point.applyMatrix4(toBind);
    pos.setXYZ(i,point.x,point.y,point.z);
   }
   pos.needsUpdate=true;
  }
  view.padCorrection=true;
 }
 function bindProp(view,copy,item,socket){
  const T=THREE,skin=view.meshes.find(e=>e.mesh.isSkinnedMesh).mesh.skeleton;
  const inverse=skin.boneInverses[skin.bones.indexOf(socket)];
  const side=socket.name.includes('HandL')?1:-1;
  const [x,y,z]=profileHands[asset.model.userData.rainProfile];
  const body=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh.visible;
  preparePads(view,copy,side,new T.Vector3(side*x,body?y-.003:y,body?0:z),item.tool_id);
  copy.applyMatrix4(inverse);
  socket.add(copy);copy.updateMatrix();
  view.gripWeight=null;
  view.studioFlight={socket,handInverse:skin.boneInverses[skin.bones.indexOf(socket.parent)],local:copy.matrix.clone(),release:item.tool_id.startsWith('Capture')?releaseFrames[view.clip?.name]/30:NaN};
 }
 // The pad solver describes a full grip in the hand bind frame. Blend
 // the active digits into that frame only during contact, then give them
 // back to the clip. The opposite hand always follows the animation.
 function contactDigits(view,time){
  const f=view.studioFlight;
  if(!f||!asset.model.userData.articulatedDigits||!view.restore40b)return;
  const age=view.clip?rawTime(view,time)-f.release:NaN;
  const weight=Number.isFinite(age)?1-smooth((age-.08)/.105):1;
  if(!weight)return;
  if(!f.digits){
   const skin=[...view.skeletons.values()][0],side=f.socket.name.includes('HandL')?'Left':'Right';
   f.digits=[];
   for(const [i,b] of skin.bones.entries()){
    if(!b.name.startsWith(side)||!/(Index|Middle|Ring|Little|Thumb)(Proximal|Intermediate|Distal)$/.test(b.name))continue;
    const parent=skin.bones.indexOf(b.parent);
    const bind=skin.boneInverses[parent].clone().multiply(skin.boneInverses[i].clone().invert());
    const q=new THREE.Quaternion(),p=new THREE.Vector3();
    bind.decompose(p,q,new THREE.Vector3());
    f.digits.push([b,q,p]);
   }
   if(f.digits.length!==15)throw Error('Incomplete contact hand');
  }
  for(const [b,q,p] of f.digits){
   if(!view.restore40b.has(b))view.restore40b.set(b,[b.quaternion.clone(),b.position.clone()]);
   const [rawQ,rawP]=view.restore40b.get(b);
   b.quaternion.copy(rawQ).slerp(q,weight);
   b.position.copy(rawP).lerp(p,weight);
  }
  view.clone.updateMatrixWorld(true);
 }
 function poseProp(view,time){
  const f=view.studioFlight,obj=view.studioProp;
  if(!f||!obj)return;
  const t=view.clip?rawTime(view,time):0;
  if(!Number.isFinite(f.release)){gripAmount(view,1);separatePads(view,-1);return}
  const age=t-f.release;
  const spread=smooth((age+.048)/.049)*(1-smooth((age-.075)/.11));
  gripAmount(view,1-smooth((age+.028)/.104),spread);
  if(age<0){
   if(obj.parent!==f.socket)f.socket.add(obj);
   f.local.decompose(obj.position,obj.quaternion,obj.scale);
   obj.visible=true;
   separatePads(view,age);
   return;
  }
  if(!f.start){
   // Sample the original mixer around the authored event, even on a seek.
   const pose=at=>{
    const action=view.mixer.existingAction(view.clip);
    action.paused=false;action.enabled=true;
    view.mixer.setTime(throwTime(view.clip,at));view.clone.updateMatrixWorld(true);
    return f.socket.matrixWorld.clone().multiply(f.local);
   };
   const dt=1/240,V=THREE.Vector3;
   const before=new V().setFromMatrixPosition(pose(f.release-dt));
   const after=new V().setFromMatrixPosition(pose(f.release+dt));
   f.start=pose(f.release);
   f.velocity=after.sub(before).multiplyScalar(.5/dt);
   pose(t);
  }
  if(obj.parent!==view.scene)view.scene.add(obj);
  f.start.decompose(obj.position,obj.quaternion,obj.scale);
  obj.position.addScaledVector(f.velocity,age);
  obj.position.y-=4.905*age*age;
  obj.rotateZ(age*(obj.name==='CaptureCard'?14:obj.name==='CaptureCube'?5:3));
  obj.visible=obj.position.y>0;
  separatePads(view,age);
 }
 function mountProp(view){
  const clip=view.clip?.name;
  const item=prop.value==='auto'?tools.find(t=>t.mapped_clips.includes(clip)):
    tools.find(t=>t.tool_id===prop.value);
  const active=state.layer==='dressed'&&item;
  const body=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body')?.mesh.visible;
  if(view.studioPropId===active?.tool_id&&view.gripBody===body&&
     !view.gripDraws?.some(e=>e.mesh.geometry!==e.draw)){
   if(view===views[0]&&!active)message.textContent='';
   return;
  }
  clearGrip(view);
  view.gripBody=body;
  if(view.studioProp?.parent)view.studioProp.parent.remove(view.studioProp);
  view.studioProp=null;
  view.studioPropId=active?.tool_id;
  if(view===views[0])message.textContent='';
  if(!active)return;
  const socket=view.bones.get(releaseFrames[clip]&&item.tool_id.startsWith('Capture')?'Socket_HandR_Prop':item.socket);
  if(!socket){message.textContent='缺少道具掛點 '+item.socket;return}
  if(!models.has(item.tool_id)){
   models.set(item.tool_id,new THREE.GLTFLoader().loadAsync('/shared/'+item.glb).then(g=>g.scene));
  }
  models.get(item.tool_id).then(model=>{
   if(!views.includes(view)||view.studioPropId!==item.tool_id||view.studioProp)return;
   const copy=model.clone(true);
   copy.name=item.tool_id;
   bindProp(view,copy,item,socket);
   view.studioProp=copy;
   if(view===views[0]&&prop.value==='auto')message.textContent=item.name_zh;
  }).catch(error=>{message.textContent='道具載入失敗 '+item.name_zh;console.error(error)});
 }
 const values=new Map();
 const controls=[];
 const render=()=>{
  const settings=values.get(currentKey)||[0,0,0];
  for(const view of views)for(const {mesh} of view.meshes||[]){
   for(const [i,{key}] of controls.entries()){
    const index=mesh.morphTargetDictionary?.[key];
    if(index!==undefined)mesh.morphTargetInfluences[index]=settings[i]/100;
   }
  }
 };
 for(const [key,title] of [['JawWidth','下顎寬度'],['EyeSpacing','眼距'],['EyeHeight','眼型高度']]){
  const label=document.createElement('label');
  const input=document.createElement('input');
  input.type='range';input.min=-100;input.max=100;input.value=0;
  input.style.cssText='width:56%;vertical-align:middle';
  input.id='studio'+key;
  label.append(title+' ',input);
  input.oninput=()=>{values.set(currentKey,controls.map(c=>Number(c.input.value)));render()};
  controls.push({key,input});
  panel.append(label);
 }
 const reset=document.createElement('button');
 reset.textContent='還原臉型';
 reset.style.cssText='width:100%;height:auto;padding:5px';
 const heading=document.createElement('strong');
 heading.textContent='捏臉 · 試作';
 const source=document.createElement('small');
 source.style.color='#acd5d7';
 panel.prepend(source,heading);
 reset.onclick=()=>{values.delete(currentKey);sync()};
 panel.append(reset);
 function sync(){
  panel.hidden=!asset||!currentKey?.endsWith(':astra_fit');
  panel.style.display=panel.hidden?'none':'grid';
  wardrobe.hidden=propsBox.hidden=panel.hidden;
  if(panel.hidden)return;
  controls.forEach(({input},i)=>input.value=values.get(currentKey)?.[i]||0);
  render();
 }
 const disposeViews=clearViews;
 clearViews=function(){for(const v of views)clearGrip(v);disposeViews()};
 const update=updateControls;
 updateControls=function(...args){update(...args);sync()};
 document.addEventListener('DOMContentLoaded',()=>{
  $('details39').prepend(panel);
  $('wardrobeTools').append(wardrobe,propsBox);
  loadProps().catch(e=>message.textContent=e.message);
  sync();
  const fit=window.fitFrame;
  window.fitFrame=(view,time)=>{
   fit(view,time);
   const meta=asset?.model?.userData;
   if(meta?.rigRevision==='40b')apply40b(view,time,meta.rainProfile);
   if(meta?.rainProfile){mountProp(view);poseProp(view,time);contactDigits(view,time)}
   if(view===views[0]&&meta?.rainProfile){
    const id=view.clip?.name;
    const label=!id?'靜態':meta.maleClips.includes(id)?'男性動捕重映射':'雨森原動作';
    const text=(meta.rigRevision==='40b'?'雨森 40b 骨架 · ':'雨森骨架 · ')+label;
    if(source.textContent!==text)source.textContent=text;
   }
   const panels=view.studioSleeves??=view.meshes.filter(({mesh})=>mesh.userData.drapeSide);
   if(!panels.length)return;
   const skin=panels[0].mesh.skeleton;
   for(const side of ['L','R']){
    const i=skin.bones.findIndex(b=>b.name===(side==='L'?'LeftUpperArm':'RightUpperArm'));
    if(i<0)continue;
    const basis=new THREE.Matrix4().multiplyMatrices(skin.bones[i].matrixWorld,skin.boneInverses[i]);
    const sign=side==='L'?1:-1;
    const drop=Math.max(0,-sign*basis.elements[1]);
    const dir=new THREE.Vector3(sign*.16*drop,-1,-.38*drop).transformDirection(basis.invert());
    for(const {mesh} of panels)if(mesh.userData.drapeSide===side){
     const w=mesh.morphTargetInfluences;
     w[0]=dir.x;w[1]=1+dir.y;w[2]=dir.z;
    }
   }
  };
  character.addEventListener('change',()=>{
   const mode=currentKey?.split(':').pop();
   if(!['astra_fit','astra_art'].includes(mode))return;
   const key='local:'+character.value+':'+mode;
   if(options.has(key))requestedVersion=key;
  },true);
  const prev=updateVersions;
  updateVersions=()=>{
   prev();
   for(const o of $('version').options){
    if(o.value.endsWith(':astra_fit'))o.textContent='Astra · 試裝實驗';
    if(o.value.endsWith(':astra_art'))o.textContent='Astra · 靜態原作';
   }
  };
 });
})();
