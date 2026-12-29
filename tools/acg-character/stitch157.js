// Attach decoration to material coordinates on the actual outer triangles.
// The frame rotates with the cloth. Only the tangential coordinates stretch.
function stitchTrim(surfaces,trim){
 const V=THREE.Vector3,tri=new THREE.Triangle(),pt=new V(),closest=new V();
 const axis=new V(),normal=new V(),offset=new V(),cross=new V();
 const triangles=new Map();
 for(const s of surfaces){
  if(s.ribbon||s.tube)continue;
  const idx=s.t.geo.index.array,faces=[];
  for(let i=0;i<idx.length;i+=3){
   const a=idx[i],b=idx[i+1],c=idx[i+2];
   if(Math.max(a,b,c)>=s.n)continue;
   const face=new THREE.Triangle(...[a,b,c].map(j=>new V().fromBufferAttribute(s.cut,j)));
   if(face.getArea()<1e-12)continue;
   faces.push({face,a:s.world[a],b:s.world[b],c:s.world[c]});
  }
  triangles.set(s,faces);
 }
 for(const item of trim){
  // Choose the pleat once for the whole piping, including overlapping ends.
  const choices=surfaces.filter(s=>s.part===item.part&&triangles.has(s));
  let owner,score=Infinity;
  for(const s of choices){
   let sum=0;
   for(let i=0;i<item.p.count;i+=5){
    pt.fromBufferAttribute(item.cut,i);
    let min=Infinity;
    for(let k=s.n-s.width;k<s.n;k++)
     min=Math.min(min,closest.fromBufferAttribute(s.cut,k).distanceToSquared(pt));
    sum+=min;
   }
   if(sum<score){score=sum;owner=s}
  }
  if(!owner)throw Error('Missing trim owner '+item.t.m.name);
  item.follow=[];
  for(let i=0;i<item.p.count;i++){
   pt.fromBufferAttribute(item.cut,i);
   let best,dist=Infinity;
   for(const f of triangles.get(owner)){
    const d=f.face.closestPointToPoint(pt,closest).distanceToSquared(pt);
    if(d<dist){dist=d;best=f}
   }
   const face=best.face;
   face.closestPointToPoint(pt,closest);
   const weights=face.getBarycoord(closest,new V());
   face.getNormal(normal);axis.subVectors(face.b,face.a).normalize();
   cross.crossVectors(normal,axis);
   offset.subVectors(pt,closest);
   item.follow.push({best,weights,x:offset.dot(axis),y:offset.dot(cross),z:offset.dot(normal)});
  }
 }
 return ()=>{
  for(const {t,p,refs,follow} of trim){
   for(let i=0;i<p.count;i++){
    const {best:{a,b,c},weights:w,x,y,z}=follow[i];
    axis.subVectors(b,a).normalize();
    normal.crossVectors(axis,offset.subVectors(c,a)).normalize();
    cross.crossVectors(normal,axis);
    pt.copy(a).multiplyScalar(w.x).addScaledVector(b,w.y).addScaledVector(c,w.z);
    pt.addScaledVector(axis,x).addScaledVector(cross,y).addScaledVector(normal,z);
    const ref=refs[i];
    offset.fromBufferAttribute(p,i).applyMatrix4(ref.f);
    pt.sub(offset).applyMatrix3(ref.inverse);
    p.setXYZ(i,p.getX(i)+pt.x,p.getY(i)+pt.y,p.getZ(i)+pt.z);
   }
   t.dirty=true;p.needsUpdate=true;normals94(t.geo);
  }
 };
}
