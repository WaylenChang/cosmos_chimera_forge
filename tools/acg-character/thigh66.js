// Seat the strap around the actual right thigh. Use the unmasked triangle
// list, preserving the skin's own weights at each radial contact.
function thigh66(view,items){
 const T=THREE,V=T.Vector3;
 const band=items.find(t=>t.name==='Utility strap');
 if(!band)throw Error('No thigh support');
 const body=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 const g=body.geometry,src=g.kneeSource||g,p=src.attributes.position;
 const low=band.rest.getY(0)<.72;
 const tris=[],a=new V(),b=new V(),c=new V();
 for(let i=0;i<g.drawRange.count&&i<(g.index?.count??p.count);i+=3){
  const ids=[i,i+1,i+2].map(j=>g.index?g.index.getX(j):j);
  const y=ids.map(j=>p.getY(j));
  if(Math.min(...y)>.77||Math.max(...y)<.65||ids.every(j=>p.getX(j)>0))continue;
  tris.push(ids);
 }
 const ray=new T.Ray(),hit=new V(),bc=new V();
 function bind(m,geo,i,weights){
  const ids=geo.attributes.skinIndex,w=geo.attributes.skinWeight;
  const entries=[...weights].sort((a,b)=>b[1]-a[1]).slice(0,4);
  const total=entries.reduce((n,e)=>n+e[1],0);
  for(let k=0;k<4;k++){
   const pair=entries[k],idx=pair?m.skeleton.bones.indexOf(body.skeleton.bones[pair[0]]):0;
   if(idx<0)throw Error('Thigh joint mismatch');
   ids.array[4*i+k]=idx;w.array[4*i+k]=pair?pair[1]/total:0;
  }
  ids.needsUpdate=w.needsUpdate=true;
 }
 const rest=band.rest,point=new V();
 let best=Infinity,support;
 for(let i=0;i<rest.count;i++){
  const rim=i<52||i>=624;
  const y=rest.getY(i)+(i<52?-.001:i>=624?.001:0);
  ray.origin.set(low?-.084:-.079,y,.003);
  ray.direction.set(rest.getX(i)+(low?.088315:.082925),0,rest.getZ(i)-.004).normalize();
  let dist=Infinity,weights;
  for(const ids of tris){
   a.fromBufferAttribute(p,ids[0]);b.fromBufferAttribute(p,ids[1]);c.fromBufferAttribute(p,ids[2]);
   if(!ray.intersectTriangle(a,b,c,false,hit))continue;
   const d=hit.distanceTo(ray.origin);
   if(d>=dist)continue;
   dist=d;point.copy(hit);
   T.Triangle.getBarycoord(hit,a,b,c,bc);
   weights=new Map();
   for(let j=0;j<3;j++)for(let k=0;k<4;k++){
    const at=ids[j]*4+k,id=src.attributes.skinIndex.array[at];
    const w=src.attributes.skinWeight.array[at]*bc.getComponent(j);
    if(w>0)weights.set(id,(weights.get(id)||0)+w);
   }
  }
  if(!weights||dist<.04||dist>.11)throw Error('Open thigh section '+i+' '+dist);
  const pad=T.MathUtils.smoothstep(-ray.direction.x,.76,.99);
  point.addScaledVector(ray.direction,.003+.005*pad-(rim?.0013:0)+.001*(1-Math.min(1,Math.abs(y-(low?.67:.75))/.016)**2));
  rest.setXYZ(i,point.x,point.y,point.z);
  bind(band.m,band.geo,i,weights);
  const score=point.distanceToSquared(new V(-.153,low?.666:.746,.016));
  if(score<best){best=score;support=weights}
 }
 // The source also caps both ends across the entire thigh. Replace the
 // discs by the inward-facing return wall between the two rim loops.
 const cols=52,rows=13,indices=[];
 if(rest.count!==cols*rows)throw Error('Unexpected strap topology');
 for(let j=0;j<rows;j++)for(let k=0;k<cols;k++){
  const a=j*cols+k,b=((j+1)%rows)*cols+k;
  const c=b-k+(k+1)%cols,d=a-k+(k+1)%cols;
  indices.push(a,b,c,a,c,d);
 }
 band.geo.setIndex(indices);
 band.geo.setDrawRange(0,indices.length);
 const pocket=items.find(t=>t.name==='Hip pocket');
 const shift=new T.Box3().setFromBufferAttribute(rest).min.x+.0019-
  new T.Box3().setFromBufferAttribute(pocket.rest).max.x;
 for(const {name,m,geo,rest} of items){
  if(!['Hip pocket','Pocket flap','Pocket binding','Clip'].includes(name))continue;
  for(let i=0;i<rest.count;i++){bind(m,geo,i,support);rest.setX(i,rest.getX(i)+shift+(name==="Clip"?-.026:0))}
 }
}
