// Evaluate in a disposable, mounted astra_fit tab. Keep the room clock stopped during sampling.
(()=>{
 if(!currentKey.endsWith(':astra_fit') || asset.cycles) throw Error('Expected fitted GLB clips');
 selectLayer('body');
 const view=views[0], mesh=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 if(!mesh.visible || !mesh.isSkinnedMesh) throw Error('Missing surface');
 const {position,skinIndex,skinWeight}=mesh.geometry.attributes;
 const indices=mesh.geometry.index.array, p=position.array;
 const groups={}, skin=mesh.skeleton;
 // Select only edges crossing a skin-weight gradient. Stratify by anatomical region and side.
 for(let i=0;i<indices.length;i++){
  const a=indices[i], b=indices[i%3===2?i-2:i+1];
  if(a>=b || (skinWeight.array[4*a]===1 && skinWeight.array[4*b]===1 && skinIndex.array[4*a]===skinIndex.array[4*b]))continue;
  const length=Math.hypot(...[0,1,2].map(k=>p[3*a+k]-p[3*b+k]));
  if(length<.0015)continue;
  const x=Math.abs(p[3*a]),y=p[3*a+1];
  const label=y<.26?'ankle':y<.65?'knee':y<.97?'hip':y<1.26?'spine':
   x>.44?'wrist':x>.24?'elbow':x>.083?'shoulder':'neck';
  const side=p[3*a]<0?'R':'L';
  (groups[label+side]??=[]).push([a,b,length]);
 }
 const edges={}, clips=[], mat=skin.boneMatrices;
 for(const [key,all] of Object.entries(groups)){
  const count=Math.min(240,all.length);
  groups[key]=Array.from({length:count},(_,i)=>all[Math.floor(i*all.length/count)]);
  const replay=Object.values(window.fittingReplay?.[key]||{});
  for(const [a,b] of replay){
   const length=Math.hypot(...[0,1,2].map(k=>p[3*a+k]-p[3*b+k]));
   groups[key].push([a,b,length]);
  }
  edges[key]=groups[key].length;
 }
 function coord(i,k){
  const x=p[3*i],y=p[3*i+1],z=p[3*i+2];
  let sum=0;
  for(let j=4*i;j<4*i+4;j++){
   const w=skinWeight.array[j];if(!w)break;
   const o=skinIndex.array[j]*16+k;
   sum+=w*(mat[o]*x+mat[o+4]*y+mat[o+8]*z+mat[o+12]);
  }
  return sum;
 }
 view.mixer.stopAllAction();
 for(const [id,clip] of asset.actualClips){
  view.id=id;view.clip=clip;
  const action=view.mixer.clipAction(clip).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  const regions={}, steps=Math.ceil(clip.duration*30);
  for(const key in groups)regions[key]={max:0,min:Infinity};
  for(let frame=0;frame<=steps;frame++){
   const time=Math.min(frame/30,clip.duration);
   view.mixer.setTime(clip.name.startsWith("chr_throw_")?clipTime(view,Math.min(time,clip.duration-1e-7)):time);view.clone.updateMatrixWorld(true);
   window.fitFrame(view,time);view.clone.updateMatrixWorld(true);skin.update();
   for(const key in groups){
    const r=regions[key];
    for(const [a,b,d] of groups[key]){
     const dx=coord(a,0)-coord(b,0),dy=coord(a,1)-coord(b,1),dz=coord(a,2)-coord(b,2);
     const ratio=Math.sqrt(dx*dx+dy*dy+dz*dz)/d;
     if(!Number.isFinite(ratio))throw Error(clip.name);
     if(ratio>r.max)Object.assign(r,{max:ratio,at:time,edge:[a,b]});
     if(ratio<r.min)Object.assign(r,{min:ratio,lowAt:time,lowEdge:[a,b]});
    }
   }
  }
  clips.push({name:clip.name,frames:steps+1,regions});action.stop();
 }
 return {currentKey,edges,clips};
})()
