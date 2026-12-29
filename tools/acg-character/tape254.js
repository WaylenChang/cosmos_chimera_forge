 // Test actual skinned trim against both panels from the isolated camera.
 function inspectTape(pair,eye){
  function world(m){
   const g=m.geometry,attr=g.attributes.position;
   const points=Array.from({length:attr.count},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(attr,i)).applyMatrix4(m.matrixWorld));
   const ids=g.index.array,tris=[];
   for(let i=0;i<ids.length;i+=3)tris.push([points[ids[i]],points[ids[i+1]],points[ids[i+2]]]);
   return {points,tris};
  }
  const parts=pair.map(q=>({fabric:world(q.mesh),tape:world(q.lip)}));
  const hit=new V(),ray=new THREE.Ray(),dir=new V();
  function sight(x){
   const limit=dir.subVectors(x,eye).length()-.0005;
   ray.set(eye,dir.normalize());
   let closest=limit,label='visible';
   for(const part of parts)for(const key of ['fabric','tape']){
    for(const t of part[key].tris)if(ray.intersectTriangle(t[0],t[1],t[2],false,hit)){
     const d=eye.distanceTo(hit);
     if(d<closest){closest=d;label=key}
    }
   }
   return [label,(limit-closest)*1000];
  }
  return pair.map((q,f)=>{
   const pts=parts[f].tape.points;
   const index=(j,k,lining)=>q.tapeIndex(j===200?40+lining*41:Math.floor(j/5)+lining*41,k,j%5);
   const refined=q.lip.geometry!==q.binding;
   function at(j,k,lining=0){
    if(refined)return pts[index(j,k,lining)];
    const i=(Math.floor(j/5)+lining*41)*57+52+k;
    return j%5?pts[i].clone().lerp(pts[i+57],(j%5)/5):pts[i];
   }
   const rows=[];
   for(let j=0;j<=200;j+=2){
    const points=Array.from({length:5},(_,k)=>at(j,k));
    const arc=points.slice(1).reduce((s,p,i)=>s+p.distanceTo(points[i]),0);
    const center=points[2],chord=points[4].distanceTo(points[0]);
    const gaps=points.map((p,k)=>p.distanceTo(at(j,k,1))*1000);
    const skin=parts[f].fabric.points;
    const seam=skin[Math.floor(j/5)*57+52].clone();
    if(j%5)seam.lerp(skin[(1+Math.floor(j/5))*57+52],(j%5)/5);
    rows.push({j,refined,arc:1000*arc,chord:1000*chord,gaps,seam:1000*points[0].distanceTo(seam),
     eyes:[sight(center),sight(at(j,2,1)),sight(points[4]),sight(at(j,4,1))]});
   }
   return rows;
  });
 }
