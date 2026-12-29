 const g=body.geometry.fittingSource||body.geometry;
 window.fitCoverage(body,false);
 const ids=g.index.array.slice();
 window.fitCoverage(body,true,wardrobeOptions());
 const attr=g.attributes;
 const arms=new Map(),tri=[];
 function arm(i){
  let w=0,n='';
  for(let j=i*4;j<i*4+4;j++)if(attr.skinWeight.array[j]>w){
   w=attr.skinWeight.array[j];n=body.skeleton.bones[attr.skinIndex.array[j]].name;
  }
  return /UpperArm|LowerArm|ForeArm/.test(n)?n:'';
 }
 for(let i=0;i<ids.length;i+=3){
  const t=Array.from(ids.slice(i,i+3)),label=t.map(arm).find(Boolean);
  if(!label)continue;
  for(const k of t)arms.set(k,new V());
  tri.push({t,label});
 }
 if(!tri.length)throw Error('No arm skin');
 const box=new THREE.Box3(),ray=new THREE.Ray(),out=new V();
 function segment(a,b,x,y,z){
  ray.origin.copy(a);ray.direction.subVectors(b,a);
  const l=ray.direction.lengthSq();
  return ray.intersectTriangle(x,y,z,false,out)&&a.distanceToSquared(out)<l;
 }
 function tree(rows){
  const bounds=new THREE.Box3();
  for(const r of rows)bounds.union(r.bounds);
  if(rows.length<=6)return {bounds,rows};
  const size=bounds.getSize(new V()),axis=size.x>size.y?(size.x>size.z?'x':'z'):(size.y>size.z?'y':'z');
  rows.sort((a,b)=>a.bounds.min[axis]-b.bounds.min[axis]);
  const m=rows.length>>1;
  return {bounds,l:tree(rows.slice(0,m)),r:tree(rows.slice(m))};
 }
 function surface(){
  for(const [k,p] of arms)body.boneTransform(k,p.fromBufferAttribute(attr.position,k)).applyMatrix4(body.matrixWorld);
  return tree(tri.map(({t,label})=>{
   const pts=t.map(i=>arms.get(i));
   return {pts,label,bounds:new THREE.Box3().setFromPoints(pts)};
  }));
 }
 function inspect(root,q){
  const hits=[],m=q.mesh,p=m.geometry.attributes.position;
  const pts=Array.from({length:p.count},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld));
  for(const geo of [q.geo,q.binding]){
   const ix=geo.index.array;
   for(let i=0;i<ix.length;i+=3){
    const k=ix[i],a=pts[k],b=pts[ix[i+1]],c=pts[ix[i+2]];
    box.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(c);
    function visit(node){
     if(!box.intersectsBox(node.bounds))return;
     if(!node.rows)return visit(node.l)||visit(node.r);
     for(const {pts:[x,y,z],bounds,label} of node.rows)if(box.intersectsBox(bounds)&&(
      segment(a,b,x,y,z)||segment(b,c,x,y,z)||segment(c,a,x,y,z)||segment(x,y,a,b,c)||segment(y,z,a,b,c)||segment(z,x,a,b,c)))return label;
    }
    const label=visit(root);
    if(label)hits.push([label,Math.floor(k%2337/57),k%57,k>=2337?1:0]);
   }
  }
  return hits;
 }
