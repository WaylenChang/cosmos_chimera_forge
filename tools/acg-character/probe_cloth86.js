(()=>{
 window.freeze=true;
 const v=views[0],V=THREE.Vector3,M=THREE.Matrix4,role=asset.model.userData.rainProfile;
 const body=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 // CAMERA
 const clips=[...asset.actualClips],rows=[],pictures={},peaks={},controls=[];
 const groups={};
 for(const {mesh:m} of v.meshes){
  const name=(m.userData.name||m.name).split('.')[0];
  if(!['Draped silk','Knife pleat','Hem piping','Shoulder strap','Strap pad','Strap leather','Piping','Slider','Sternum belt'].includes(name))continue;
  if(!m.visible||!m.isSkinnedMesh)continue;
  (groups[name]??=[]).push(m);
 }
 const panels=groups['Draped silk'];
 if(panels.length!==4||groups['Shoulder strap'].length!==2||groups['Knife pleat'].length!==42)throw Error(JSON.stringify(Object.keys(groups)));
 const snap=()=>Object.fromEntries(Object.entries(groups).map(([key,ms])=>[key,ms.map(m=>m.geometry.attributes.position.array.slice())]));
 function delta(before,after){
  const out={};
  for(const key in before){
   let d=0;
   before[key].forEach((a,i)=>{const b=after[key][i];for(let j=0;j<a.length;j++)d=Math.max(d,Math.abs(a[j]-b[j]))});
   if(!Number.isFinite(d))throw Error(key);
   out[key]=d*1000;
  }
  return out;
 }
 function surface(m){
  const g=m.geometry,p=g.attributes.position;
  return Array.from({length:p.count},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld));
 }
 function stats(m){
  const points=surface(m),ids=m.geometry.index.array,edges=[],u=new V(),w=new V();
  let area=0;
  for(let j=0;j<ids.length;j+=3){
   const a=points[ids[j]],b=points[ids[j+1]],c=points[ids[j+2]];
   area+=u.subVectors(a,b).cross(w.subVectors(a,c)).length()/2;
   edges.push(a.distanceTo(b),b.distanceTo(c),c.distanceTo(a));
  }
  const rail=(col)=>{let L=0;for(let i=col;i<40*57;i+=57)L+=points[i].distanceTo(points[i+57]);return L};
  return {area,edges,lip:rail(56),hem:points[40*57].distanceTo(points[41*57-1])};
 }
 function rails(){
  const b=body.skeleton,i=b.bones.findIndex(j=>j.name==='UpperChest');
  const inv=new M().multiplyMatrices(b.bones[i].matrixWorld,b.boneInverses[i]).invert();
  return groups['Shoulder strap'].flatMap(m=>{
   const p=surface(m);return p.slice(0,427).filter((_,i)=>i%7===0||i%7===6).map(q=>q.applyMatrix4(inv));
  });
 }
 for(const name of ['chr_run','chr_walk','chr_idle','chr_mine_pick']){
  const [id,c]=clips.find(([,c])=>c.name===name);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  function pose(t){
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  }
  const n=Math.ceil(c.duration*14),dt=c.duration/n;
  let last;
  pose(0);
  const sim=v.cloth86;
  for(let k=1;k<=n+1;k++){
   const t=k%n*dt;
   window.freeze=k!==n;pose(t);window.freeze=true;
   if(v.cloth86!==sim)throw Error('Lost simulation '+name+' '+k+' / '+n);
   const now=rails();
   if(last)now.forEach((q,i)=>{
    const mm=q.distanceTo(last[i])*1000;
    if(!peaks[name]||mm>peaks[name].mm)peaks[name]={mm,k,i};
   });
   last=now;
   const row={name,k,t,load:sim.sides.map(h=>h.load.length()),sleeve:sim.sides.map(h=>h.wrist.x.length())};
   rows.push(row);
   if(k!==Math.floor(n*.43)&&k!==n)continue;
   if(name==='chr_run'&&k<n)pictures.run=['full','back','sleeves','front'].map(shot);
   const on=snap(),worn=panels.map(stats);
   pose(t);const repeat=delta(on,snap());
   sim.enabled=false;pose(t);
   const effect=delta(on,snap()),base=panels.map(stats);
   sim.enabled=true;pose(t);
   const metrics=worn.map((a,i)=>{
    const b=base[i];let strain=0;
    a.edges.forEach((x,j)=>{if(b.edges[j]>.002)strain=Math.max(strain,Math.abs(x/b.edges[j]-1))});
    return {area:a.area/b.area-1,strain,lip:a.lip-b.lip,hem:a.hem-b.hem};
   });
   const comparison={name,k,effect,repeat,metrics};
   controls.push(comparison);
   if(k===n){
    const bones=()=>body.skeleton.bones.flatMap(b=>b.matrixWorld.toArray());
    const poseOn=bones(),start=snap();
    for(const value of ['off','original','off','original']){
     asset.outfit.set('pack',value);applyVisibility();pose(t);
     if(groups['Shoulder strap'][0].visible!==(value==='original'))throw Error('Pack visibility');
     const change=delta(start,snap()),current=bones();
     comparison.garment=Math.max(comparison.garment||0,...['Draped silk','Knife pleat','Hem piping'].map(g=>change[g]));
     comparison.bones=Math.max(comparison.bones||0,...poseOn.map((x,i)=>Math.abs(x-current[i])));
    }
   }
  }
 }
 const peak=fn=>Math.max(...controls.map(fn));
 const summary={frames:rows.length,paired:controls.length,peaks,
  repeat:peak(c=>Math.max(...Object.values(c.repeat))),
  garment:peak(c=>c.garment||0),bones:peak(c=>c.bones||0),
  effect:Object.fromEntries(Object.keys(groups).map(k=>[k,peak(c=>c.effect[k])])),
  ...Object.fromEntries(['area','strain','lip','hem'].map(k=>[k,peak(c=>Math.max(...c.metrics.map(m=>Math.abs(m[k]))))]))};
 return {summary,rows,controls,pictures};
})()
