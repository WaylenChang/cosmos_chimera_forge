// The hidden skin and both faces of the turned cloth participate.
// Move a pair of complete yarns together to preserve length, loft and stitching.
function armContact196(THREE,triangles,indices,read,side){
 const V=THREE.Vector3,W=57,N=2337;
 const points=new Map(),origin=new V(),ray=new THREE.Ray(),out=new V();
 const e=new V(),normal=new V(),force=new V(),box=new THREE.Box3();
 const correction=Array.from({length:W},()=>new V());
 const count=new Uint32Array(W);
 const rows=triangles.map(t=>{
  const p=t.map(i=>{
   if(!points.has(i))points.set(i,read(i,new V()));
   return points.get(i);
  });
  return {p,box:new THREE.Box3().setFromPoints(p)};
 });
 if(!rows.length)throw Error('No arm triangles for '+side);
 function tree(a){
  const box=new THREE.Box3();
  for(const row of a)box.union(row.box);
  if(a.length<=6)return {box,a};
  const d=box.getSize(new V()),k=d.x>=d.y&&d.x>=d.z?'x':d.y>=d.z?'y':'z';
  a.sort((p,q)=>p.box.min[k]-q.box.min[k]);
  const mid=a.length>>1;
  return {box,left:tree(a.slice(0,mid)),right:tree(a.slice(mid))};
 }
 const root=tree(rows);
 function refit(node){
  node.box.makeEmpty();
  if(node.a)for(const r of node.a)node.box.union(r.box.setFromPoints(r.p));
  else node.box.union(refit(node.left)).union(refit(node.right));
  return node.box;
 }
 function pierce(a,b,x,y,z){
  ray.origin.copy(a);ray.direction.subVectors(b,a);
  return ray.intersectTriangle(x,y,z,false,out)&&a.distanceToSquared(out)<ray.direction.lengthSq();
 }
 let a,b,c;
 function visit(node){
  if(!node.box.intersectsBox(box))return false;
  if(!node.a)return visit(node.left)||visit(node.right);
  for(const r of node.a){
   if(!r.box.intersectsBox(box))continue;
   const [x,y,z]=r.p;
   if(pierce(a,b,x,y,z)||pierce(b,c,x,y,z)||pierce(c,a,x,y,z)||pierce(x,y,a,b,c)||pierce(y,z,a,b,c)||pierce(z,x,a,b,c)){
    normal.subVectors(y,x).cross(e.subVectors(z,x)).normalize();
    origin.copy(x);
    return true;
   }
  }
  return false;
 }
 function check(p){
  count.fill(0);
  for(const v of correction)v.setScalar(0);
  let hits=0;
  for(let f=0;f<2;f++)for(const ix of indices[f])for(let k=0;k<ix.length;k+=3){
   a=p[f][ix[k]];b=p[f][ix[k+1]];c=p[f][ix[k+2]];
   box.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(c);
   if(!visit(root))continue;
   hits++;
   const depth=normal.dot(origin)-Math.min(normal.dot(a),normal.dot(b),normal.dot(c));
   force.copy(normal).multiplyScalar(Math.min(.005,.001+Math.max(depth,0)));
   for(let j=k;j<k+3;j++){
    const col=ix[j]%W;
    correction[col].add(force);count[col]++;
   }
  }
  return hits;
 }
 const moves=correction.map(()=>new V());
 return p=>{
  for(const [i,v] of points)read(i,v);
  refit(root);
  let hits=check(p);
  for(let it=0;hits&&it<4;it++){
   for(let j=0;j<W;j++)if(count[j])correction[j].divideScalar(count[j]);
   for(let j=0;j<W;j++){
    const v=moves[j].setScalar(0);
    let w=0;
    for(let k=Math.max(0,j-3);k<=Math.min(W-1,j+3);k++)if(count[k]){
     const t=[1,.72,.35,.10][Math.abs(j-k)];
     v.addScaledVector(correction[k],t);w+=t;
    }
    v.divideScalar(Math.max(1,w));
   }
   for(const face of p)for(let j=0;j<2*N;j++)face[j].add(moves[j%W]);
   const next=check(p);
   if(next>=hits){
    for(const face of p)for(let j=0;j<2*N;j++)face[j].sub(moves[j%W]);
    break;
   }
   hits=next;
  }
  return hits;
 };
}
