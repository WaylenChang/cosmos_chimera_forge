([first,last,dense])=>{
 window.freeze=true;
 const v=views[0],V=THREE.Vector3,clips=[...asset.actualClips],results=[];
 const a=new V(),b=new V(),inside=new V();
 function inspect(q){
  const {mesh:m,geo,source}=q;
  const rest=source.attributes.position,p=geo.attributes.position;
  const sample=(i,x)=>m.boneTransform(i,x.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld);
  let maxLength=0,minGap=Infinity,maxGap=0,rim=0,gapError=0,worst=0;
  for(let c=0;c<=56;c+=2){
   let error=0;
   for(let r=0;r<=40;r++){
    const i=r*57+c;
    sample(i,a);
    if(r){
     error+=a.distanceTo(b)-inside.fromBufferAttribute(rest,i).distanceTo(b.fromBufferAttribute(rest,i-57));
    }
    if(r>=1&&r<=39){
     const gap=a.distanceTo(sample(i+2337,inside));
     const S=THREE.MathUtils.smoothstep;
     const target=inside.fromBufferAttribute(rest,i).distanceTo(b.fromBufferAttribute(rest,i+2337))+
      .0011*S(c,4,14)*S(r,5,14)*S(40-r,0,4)*(.55+.45*S(c,44,55));
     gapError=Math.max(gapError,Math.abs(gap-target));
     minGap=Math.min(minGap,gap);maxGap=Math.max(maxGap,gap);
    }
    b.copy(a);
   }
   if(c===56)rim=error*1000;
   if(Math.abs(error)*1000>maxLength)worst=c;
   maxLength=Math.max(maxLength,Math.abs(error)*1000);
  }
  const metrics=[rim,maxLength,minGap*1000,maxGap*1000,gapError*1000,worst];
  if(!metrics.every(Number.isFinite))throw Error('Non-finite sleeve '+v.clip.name);
  return metrics;
 }
 const cuts=new Map();
 function bottomMetrics(bottoms){
  const result={};
  for(const {mesh:m} of bottoms){
   const p=m.geometry.attributes.position,tube=/^Waist_sling/.test(m.name);
   const ribbon=/^(Pennant|Prayer_slip)/.test(m.name);
   const part=tube||ribbon?m.name:m.userData.studyPart;
   const width=p.count===570?15:p.count===1458?27:ribbon?4:tube?14:0;
   if(!width)continue;
   const n=tube?p.count:p.count/2;
   if(!cuts.has(m)){
    const original=m.geometry.userData.cut156;
    if(!original)throw Error('Missing unloaded cut '+m.name);
    cuts.set(m,original);
   }
   const cut=cuts.get(m),values=result[part]??=[0,0,0];
   const sample=(i,x)=>m.boneTransform(i,x.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld);
   for(const col of [0,Math.floor((width-1)/2),width-1]){
    let length=0;
    for(let i=col;i<n;i+=width){
     sample(i,a);
     if(i>=width)length+=a.distanceTo(b)-inside.fromBufferAttribute(cut,i).distanceTo(b.fromBufferAttribute(cut,i-width));
     if(tube){b.copy(a);continue}
     const gap=a.distanceTo(sample(i+n,inside));
     const target=inside.fromBufferAttribute(cut,i).distanceTo(b.fromBufferAttribute(cut,i+n));
     values[1]=Math.max(values[1],Math.abs(gap-target)*1000);
     b.copy(a);
    }
    values[0]=Math.max(values[0],Math.abs(length)*1000);
   }
   values[2]++;
   if(!values.every(Number.isFinite))throw Error('Invalid '+part);
  }
  if(!result['Red skirt']||!result['Over skirt']||!result.Apron)throw Error('Missing layer');
  return result;
 }
 for(const [id,c] of clips.slice(first,last)){
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  const rows=[];
  const times=dense?Array.from({length:Math.ceil(c.duration*30-1e-7)+1},(_,i)=>Math.min(i/30,c.duration)):[0,c.duration*.5,Math.min(c.duration,c.duration*.5+1/30)];
  for(const t of times){
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
   const panels=v.fabric26.parts.filter(q=>q.binding&&q.mesh.visible);
   if(panels.length!==4)throw Error('Incomplete sleeves '+c.name);
   const bottoms=v.meshes.filter(({mesh:m})=>m.visible&&m.userData.wardrobeSlot==='bottoms');
   if(!bottoms.length)throw Error('Missing skirt');
   for(const {mesh:m} of bottoms){
    const pos=m.geometry.attributes.position.array;
    for(let i=0;i<pos.length;i++)if(!Number.isFinite(pos[i]))throw Error('Non-finite '+c.name+' '+m.name);
   }
   rows.push({t,panels:panels.map(inspect),bottoms:bottomMetrics(bottoms)});
  }
  results.push({id,name:c.name,duration:c.duration,rows});
 }
 return results;
}
