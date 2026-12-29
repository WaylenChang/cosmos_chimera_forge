 // Limit stretch introduced when interpolating the two support rotations.
 // The target is the skinned assembly before fabric motion on this step.
 function finish230(piece){
  if(!piece.group.fabric)return;
  const {m,p,g,rest,group}=piece,ids=groups94(piece);
  let grid=piece.grid230;
  if(!grid||grid.ids!==ids||grid.index!==g.index){
   const byPoint=new Map(),vertices=[],refs=[],edges=[],seen=new Set();
   for(let i=0;i<p.count;i++){
    const key=rest.subarray(i*3,i*3+3).join(',');
    let at=byPoint.get(ids[i]);
    if(!at){at=new Map();byPoint.set(ids[i],at)}
    if(!at.has(key)){
     at.set(key,vertices.length);
     vertices.push({i,rest:new V(),x:new V(),fixed:group.top-rest[3*i+1]<.003});
    }
    refs.push(at.get(key));
   }
   const ix=g.index?.array;
   for(let k=0;k<(ix?.length??p.count);k++){
    const j=k%3===2?k-2:k+1;
    const a=refs[ix?ix[k]:k],b=refs[ix?ix[j]:j];
    const key=Math.min(a,b)*vertices.length+Math.max(a,b);
    if(a===b||seen.has(key))continue;
    seen.add(key);
    const x=vertices[a],y=vertices[b];
    if(x.fixed&&y.fixed)continue;
    edges.push({x,y,share:x.fixed||y.fixed?1:.5,len:0});
   }
   piece.grid230=grid={vertices,refs,edges,ids,index:g.index};
  }
  const {vertices,edges,refs}=grid;
  const pose={};
  for(const q of vertices){
   const i=q.i,frame=ids[i];
   if(frame.pose!==pose){
    frame.forward.copy(skin(piece,i));
    if(Math.abs(frame.forward.determinant())<1e-9)throw Error('Singular assembly '+m.name);
    frame.inverse.copy(frame.forward).invert();
    frame.pose=pose;
   }
   q.rest.fromArray(rest,3*i).applyMatrix4(frame.forward);
   if(q.fixed)q.x.copy(q.rest);
   else q.x.fromBufferAttribute(p,i).applyMatrix4(frame.forward);
  }
  for(const e of edges)e.len=e.x.rest.distanceTo(e.y.rest);
  for(let pass=0;pass<12;pass++){
   let peak=0;
   for(let j=0;j<edges.length;j++){
    const e=edges[pass%2?edges.length-j-1:j];
    const {x,y}=e;
    delta.subVectors(y.x,x.x);
    const distance=delta.length();
    if(distance<1e-10)continue;
    const diff=distance-e.len;
    peak=Math.max(peak,Math.abs(diff));
    const scale=e.share*diff/distance;
    if(!x.fixed)x.x.addScaledVector(delta,scale);
    if(!y.fixed)y.x.addScaledVector(delta,-scale);
   }
   if(peak<.00001)break;
  }
  for(let i=0;i<p.count;i++){
   u.copy(vertices[refs[i]].x).applyMatrix4(ids[i].inverse);
   p.setXYZ(i,u.x,u.y,u.z);
  }
 }
