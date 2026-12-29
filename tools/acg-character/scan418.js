(async()=>{
 cancelAnimationFrame(frame);
 const fixed=window.playback96;
 fixed.stop();window.freeze=false;
 const spec=CATALOG,filter=FILTER;
 const keys=new Map([...asset.actualClips].map(([key,c])=>[c.name,key]));
 const extra=[...keys.keys()].filter(k=>!spec[k]),missing=Object.keys(spec).filter(k=>!keys.has(k));
 const names=[...Object.keys(spec).filter(k=>keys.has(k)),...extra].filter(k=>!filter.length||filter.includes(k.slice(4)));
 if(filter.some(id=>!names.includes('chr_'+id)))throw Error('Unknown clip filter');
 const joints=['Hips','Head','UpperChest',...['Left','Right'].flatMap(s=>['UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','Toes'].map(k=>s+k))];
 let now=1000,ticks=0;
 const clips={},full=[],images=[],sheet=document.createElement('canvas'),ctx=sheet.getContext('2d');
 const W=315,H=285;
 const V=THREE.Vector3;
 const detail=document.createElement('canvas'),detailCtx=detail.getContext('2d');
 detail.width=W*5;detail.height=H*4;
 const fingers=new WeakMap();
 let details=0;
 function skinScreen(v,gear){
  const mesh=v.knees.mesh;
  if(!fingers.has(mesh)){
   const bySide={Right:[],Left:[]},si=mesh.geometry.attributes.skinIndex,sw=mesh.geometry.attributes.skinWeight;
   for(let i=0;i<si.count;i++){
    let best=0;
    for(let j=1;j<4;j++)if(sw.array[4*i+j]>sw.array[4*i+best])best=j;
    const m=mesh.skeleton.bones[si.array[4*i+best]].name.match(/^(Right|Left)(Hand|Index|Middle|Ring|Little|Thumb)/);
    if(m)bySide[m[1]].push([i,m[2]]);
   }
   fingers.set(mesh,bySide);
  }
  return gear.contacts.map(({obj,side,station,gun,target,diameter})=>{
   const binding=obj.children.find(m=>m.name==='binding'&&
    (gun?Math.abs(m.position.z-station)<1e-5:Math.abs(m.position.y-station)<m.geometry.parameters.height/2));
   if(!binding)throw Error('Missing binding '+obj.name);
   binding.updateWorldMatrix(true,false);
   const inv=binding.matrixWorld.clone().invert(),local=inv.clone().multiply(mesh.matrixWorld),p=new V();
   const groups={},r=binding.geometry.parameters.radiusTop*1000;
   const length=binding.geometry.parameters.height*500;
   if(Math.abs(2*r-diameter)>.001)throw Error('Grip diameter '+obj.name);
   for(const [i,key] of fingers.get(mesh)[side]){
    mesh.boneTransform(i,p).applyMatrix4(local).multiplyScalar(1000);
    const a=Math.abs(Math.atan2(p.x,p.z))%(Math.PI/12)-Math.PI/24;
    const d=Math.max(Math.hypot(p.x,p.z)*Math.cos(a)-r*Math.cos(Math.PI/24),Math.abs(p.y)-length);
    if(!groups[key])groups[key]=[1000,0,0];
    groups[key][0]=Math.min(groups[key][0],d);groups[key][1]+=d<0?1:0;groups[key][2]++;
   }
   if(Object.keys(groups).length!==6)throw Error('Missing digit '+side);
   for(const record of Object.values(groups))record[0]=+record[0].toFixed(3);
   return [obj.name,side,groups];
  });
 }
 function closeup(v,contact,key){
  const {obj,side,target}=contact;
  const cam=v.camera.clone(),sgn=side==='Right'?-1:1;
  const q=v.bones.get(side+'Hand').getWorldQuaternion(new THREE.Quaternion());
  const angle=new V(-sgn*.19,.47,-1).applyQuaternion(q).normalize().multiplyScalar(.317);
  if(obj.name==='Shield')angle.set(.25,-.04,-.174);
  cam.position.copy(target).add(angle);
  cam.near=.214;cam.fov=42;cam.zoom=1;cam.updateProjectionMatrix();cam.lookAt(target);
  // Keep sleeves, body and other tools from hiding the inspected finger pads.
  // Camera layers only, after the dressed draw. Never change the solver inputs.
  const hidden=[];
  function mask(m){hidden.push([m,m.layers.mask]);m.layers.mask=0}
  for(const {mesh} of v.meshes){
   if(mesh!==v.knees.mesh&&mesh.userData.wardrobeSlot!=='hands'&&!/glove|Knuckle|gusset/i.test(mesh.name))mask(mesh);
  }
  for(const m of v.gear417?.items||[])if(m!==obj)m.traverse(mask);
  try{renderer.render(v.scene,cam)}finally{for(const [m,bits] of hidden)m.layers.mask=bits}
  const a=renderer.domElement,x=details%5*W,y=Math.floor(details%20/5)*H;
  const s=Math.min(W/a.width,(H-20)/a.height);
  detailCtx.fillStyle='#182433';detailCtx.fillRect(x,y,W,H);
  detailCtx.drawImage(a,x+(W-a.width*s)/2,y,a.width*s,a.height*s);
  detailCtx.fillStyle='white';detailCtx.font='13px monospace';
  detailCtx.fillText(key.slice(4)+' '+side+' '+obj.name,x+4,y+H-6,W-8);
  details++;if(details%20===0){images.push(detail.toDataURL('image/jpeg',.92));detailCtx.clearRect(0,0,detail.width,detail.height)}
 }
 sheet.width=W*5;sheet.height=H*6;
 for(const [idx,k] of names.entries()){
  selectMotion(keys.get(k));
  const v=views[0],c=v.clip;
  if(c.name!==k)throw Error(k);
  v.transition=null; yaw=.28;zoom=/sweep|scythe/.test(k)?.49:/staff|fish|spear|2h|banner|ranged|scythe|axe/.test(k)?.59:.88;
  const n=Math.round(c.duration*30),ev=spec[k]?.[2]?.[0]?.frame??Math.floor(n/2),shot=Math.min(n-1,ev);
  const entry=clips[k]={n,ev,rows:[],gear:[]};
  for(let j=0;j<n;j++){
   fixed.pump(now);while(fixed.due())fixed.pump(now);
   if(Math.abs(clock-j/30)>1e-6)throw Error(k+' clock '+clock+' '+j);
   if(!j){
    if(v.gear417)await new Promise(r=>setTimeout(r,12));
    for(let i=0;i<100&&v.studioPropId&&!v.studioProp;i++)await new Promise(r=>setTimeout(r,20));
    if(v.studioPropId&&!v.studioProp)throw Error('Missing '+v.studioPropId);
   }
   const vec=b=>new THREE.Vector3().setFromMatrixPosition(b.matrixWorld).toArray().map(x=>Math.round(x*1000));
   const row=joints.map(key=>v.bones.get(key)?vec(v.bones.get(key)):null);
   if(!row.flat().every(x=>x===null||Number.isFinite(x)))throw Error(k+' '+j);
   entry.rows.push(row);
   if(v.gear417){
    const gear=v.gear417;
    entry.error=Math.max(entry.error||0,...gear.gaps);
    (entry.props??=[]).push(gear.items.map(o=>{
      o.updateWorldMatrix(true,true);
      return [o.children.length,...vec(o),...o.quaternion.toArray().map(x=>Math.round(10000*x))];
    }));
   }
   if(v.studioFlight?.place){
    v.studioProp.updateWorldMatrix(true,true);
    const box=new THREE.Box3().setFromObject(v.studioProp);
    (entry.placement??=[]).push([j,v.studioProp.parent===v.scene,box.min.y,box.getCenter(new THREE.Vector3()).z]);
   }
   if(v.aux418){
    if(!j)await new Promise(r=>setTimeout(r,90));
    entry.accessories=v.aux418.children.filter(a=>['DivingMask','DivingRebreather','OverloadBracer','ClimbingRopeCoil','MountSaddle','WeaponScabbard','GliderWing'].includes(a.name)).map(o=>{
     if(!o.children.length)throw Error('Unloaded '+o.name);
     return o.name;
    });
    const held=v.aux418.children.filter(m=>m.name==='Right'||m.name==='Left');
    if(held.length){
     const contacts=held.map(obj=>({obj,side:obj.name,station:0,gun:false,target:obj.position,diameter:obj.children[0].geometry.parameters.radiusTop*2000}));
     (entry.skin??=[]).push(skinScreen(v,{contacts}));
     if(j===shot)entry.reinContacts=contacts;
    }
   }
   if(v.gear417){
    (entry.skin??=[]).push(skinScreen(v,v.gear417));
    for(const item of v.gear417.items)if(!item.getObjectByName('Drive')?.children.length)throw Error('Unloaded '+item.name);
   }
   if(j===shot){
    if(k==='chr_glide')zoom=.59;
    fixed.render();
    entry.prop=v.studioProp?.name;entry.gear=v.gear417?.items.map(i=>i.name)||[];
    const a=renderer.domElement,x=idx%5*W,y=Math.floor(idx%30/5)*H;
    ctx.fillStyle='#182433';ctx.fillRect(x,y,W,H);
    const s=Math.min(W/a.width,(H-21)/a.height);
    ctx.drawImage(a,x+(W-a.width*s)/2,y,a.width*s,a.height*s);
    ctx.fillStyle='white';ctx.font='13px monospace';ctx.fillText(k.slice(4)+' '+j,x+4,y+H-6,W-8);
    if(idx%30===29||idx===names.length-1){full.push(sheet.toDataURL('image/jpeg',.91));ctx.clearRect(0,0,sheet.width,sheet.height)}
   }
   if(j===shot&&v.gear417){
    entry.gloves=v.meshes.filter(e=>/^(Knuckle|Thumb_?gusset)/.test(e.mesh.name)&&e.mesh.visible).map(e=>[e.mesh.name,e.mesh.userData.studyPart]);
    entry.renderSkin=skinScreen(v,v.gear417);
   }
   if(j===shot&&v.gear417)for(const contact of v.gear417.contacts){
    (entry.details??=[]).push(details);closeup(v,contact,k);
   }
   if(j===shot&&entry.reinContacts){
    for(const contact of entry.reinContacts){
     (entry.details??=[]).push(details);closeup(v,contact,k)
    }
    delete entry.reinContacts;
   }
   ticks++;now+=1000/30;
  }
  console.log('audit417', [idx+1,names.length,k,ticks].join(' '));
  now+=100;
 }
 if(details%20)images.push(detail.toDataURL('image/jpeg',.92));
 return {full,details,summary:{missing,extra,ticks,count:names.length,joints},clips,images};
})()
