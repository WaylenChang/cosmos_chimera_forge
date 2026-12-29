// Fit a rotation from two independent material directions. Translate the
// whole assembly together, including buttons, screen and case.
function mount314(items){
 const V=THREE.Vector3,rest=[],world=[],ranges=[];
 for(const item of items){
  ranges.push(rest.length);
  for(let i=0;i<item.p.count;i++)rest.push(new V().fromBufferAttribute(item.cut,i));
 }
 if(!rest.length)throw Error('Empty rigid attachment');
 const center=a=>a.reduce((v,p)=>v.add(p),new V()).multiplyScalar(1/a.length);
 const origin=center(rest);
 const far=cost=>rest.reduce((k,p,i)=>cost(p)>cost(rest[k])?i:k,0);
 const j=far(p=>p.distanceToSquared(origin));
 const u=rest[j].clone().sub(origin);
 const k=far(p=>new V().subVectors(p,origin).cross(u).lengthSq());
 function basis(a,c){
  const x=a[j].clone().sub(c).normalize(),z=x.clone().cross(a[k].clone().sub(c)).normalize();
  if(z.lengthSq()<.99)throw Error('Collapsed accessory frame');
  return new THREE.Matrix4().makeBasis(x,z.clone().cross(x),z);
 }
 const inverse=basis(rest,origin).invert();
 rest.forEach(p=>{p.sub(origin);world.push(new V())});
 return attached=>{
  if(attached)attached.forEach((v,i)=>world[i].copy(v));
  else items.forEach(({p,refs},m)=>{
   for(let i=0;i<p.count;i++)world[ranges[m]+i].fromBufferAttribute(p,i).applyMatrix4(refs[i].f);
  });
  const target=center(world),rotation=basis(world,target).multiply(inverse);
  world.forEach((p,i)=>p.copy(rest[i]).applyMatrix4(rotation).add(target));
  return items.map(({p},m)=>world.slice(ranges[m],ranges[m]+p.count));
 };
}
function fittings314(hardware){
 const assemblies=new Map(),solvers=[];
 for(const item of hardware){
  const name=item.t.m.name;
  if(/^(Game_strap|Utility_strap)/.test(name)){
   const {points,fit}=piping313(item);
   solvers.push(()=>{
    points.forEach((v,i)=>v.fromBufferAttribute(item.p,i).applyMatrix4(item.refs[i].f));
    fit();return [[item,points]];
   });
  }else{
   const key=item.part==='Obi'?name:item.part;
   if(!assemblies.has(key))assemblies.set(key,[]);
   assemblies.get(key).push(item);
  }
 }
 for(const group of assemblies.values()){
  const solve=mount314(group);
  solvers.push(()=>solve().map((points,i)=>[group[i],points]));
 }
 const delta=new THREE.Vector3();
 return ()=>{
  for(const solve of solvers)for(const [{t,p,refs},points] of solve()){
   for(let i=0;i<p.count;i++){
    const v=delta.fromBufferAttribute(p,i).applyMatrix4(refs[i].f);
    v.sub(points[i]).applyMatrix3(refs[i].inverse);
    p.setXYZ(i,p.getX(i)-v.x,p.getY(i)-v.y,p.getZ(i)-v.z);
   }
   t.dirty=true;p.needsUpdate=true;normals94(t.geo);
  }
 };
}
