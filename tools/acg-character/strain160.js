 // Reuse the full hidden-arm triangle audit and add material measurements.
 const body=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 const contacts=(()=>{
  /* ARM_TRIANGLES */
  return panels=>{
   const root=surface();
   return panels.map(q=>inspect(root,q));
  };
 })();
 const stations=Array.from({length:2337},()=>new V());
 const du=new V(),dv=new V(),normal=new V(),previous=new V();
 const cuts=new WeakMap();
 function measureGrid(q,bind){
  const p=(bind?q.source:q.geo).attributes.position;
  for(let i=0;i<stations.length;i++){
   const a=stations[i].fromBufferAttribute(p,i);
   if(!bind)q.mesh.boneTransform(i,a).applyMatrix4(q.mesh.matrixWorld);
  }
  let area=0,folds=0;
  const lines=[];
  for(let r=0;r<=40;r++){
   let span=0;
   for(let c=0;c<56;c++){
    const i=r*57+c;
    du.subVectors(stations[i+1],stations[i]);
    span+=du.length();
    if(r===40)continue;
    dv.subVectors(stations[i+57],stations[i]);
    normal.crossVectors(du,dv);
    area+=.5*normal.length();
    if(c&&normal.dot(previous)<0)folds++;
    previous.copy(normal);
    du.subVectors(stations[i+58],stations[i+57]);
    dv.subVectors(stations[i+58],stations[i+1]);
    area+=.5*normal.crossVectors(du,dv).length();
   }
   lines.push(span);
  }
  return {area,lines,folds};
 }
 function strain(q){
  if(!cuts.has(q))cuts.set(q,measureGrid(q,true));
  const cut=cuts.get(q),draw=measureGrid(q,false);
  const errors=draw.lines.map((x,i)=>1000*(x-cut.lines[i]));
  const result=[Math.min(...errors),Math.max(...errors),100*(draw.area/cut.area-1),draw.folds];
  if(!result.every(Number.isFinite))throw Error('Invalid sleeve area');
  return result;
 }
