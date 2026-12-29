(()=>{
 window.freeze=true;
 const v=views[0],V=THREE.Vector3,ray=new THREE.Ray(),hit=new V();
 const clips=[...asset.actualClips],results=[];
 function tree(faces,axis=0){
  const box=new THREE.Box3();
  for(const f of faces)box.union(f.box);
  if(faces.length<=8)return {box,faces};
  const mid=faces.length>>1,k=['x','y','z'][axis];
  faces.sort((a,b)=>a.box.min[k]-b.box.min[k]);
  return {box,l:tree(faces.slice(0,mid),(axis+1)%3),r:tree(faces.slice(mid),(axis+1)%3)};
 }
 function slice(m){
  const g=m.geometry,p=g.attributes.position,index=g.index.array;
  const points=Array.from({length:p.count},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld));
  const faces=[];
  for(let i=0;i<index.length;i+=3){
   const tri=[points[index[i]],points[index[i+1]],points[index[i+2]]];
   faces.push({i,tri,box:new THREE.Box3().setFromPoints(tri)});
  }
  return tree(faces);
 }
 function cut(a,b){
  for(let i=0;i<3;i++){
   const x=a[i],y=a[(i+1)%3];
   ray.origin.copy(x);ray.direction.subVectors(y,x).normalize();
   if(ray.intersectTriangle(...b,false,hit)&&x.distanceToSquared(hit)>1e-12&&hit.distanceToSquared(y)>1e-12&&x.distanceToSquared(hit)<x.distanceToSquared(y))return true;
  }
  return false;
 }
 function count(a,b,self){
  if(!a.box.intersectsBox(b.box))return 0;
  if(a.l)return count(a.l,b,self)+count(a.r,b,self);
  if(b.l)return count(a,b.l,self)+count(a,b.r,self);
  let n=0;
  for(const x of a.faces)for(const y of b.faces){
   if(self&&(x.i>=y.i||x.tri.some(t=>y.tri.includes(t))))continue;
   if(x.box.intersectsBox(y.box)&&(cut(x.tri,y.tri)||cut(y.tri,x.tri)))n++;
  }
  return n;
 }
 function scan(){
  const items=[];
  for(const {mesh:m} of v.meshes){
   const n=m.userData.name||m.name,key=n.split('.')[0];
   if(!m.visible||!['Draped silk','Knife pleat','Shoulder strap','Kosode','Fingerless glove','Strap pad'].includes(key))continue;
   items.push({n,key,t:slice(m)});
  }
  const result={};
  for(const a of items){
   if(['Draped silk','Knife pleat','Shoulder strap'].includes(a.key))result[a.n]=count(a.t,a.t,true);
   for(const b of items){
    if(a.n>=b.n||!a.t.box.intersectsBox(b.t.box))continue;
    if(![a,b].some(q=>['Draped silk','Knife pleat','Shoulder strap'].includes(q.key)))continue;
    const hits=count(a.t,b.t,false);
    if(hits)result[a.n+'|'+b.n]=hits;
   }
  }
  return result;
 }
 for(const name of ['chr_run','chr_walk','chr_mine_pick']){
  const [id,c]=clips.find(([,c])=>c.name===name);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  for(let j=0;j<=6;j++){
   const t=c.duration*j/12;
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
   if(j===3||j===6)results.push({name,t,hits:scan()});
  }
 }
 return {summary:results.map(q=>[q.name,q.t,Object.values(q.hits).reduce((a,b)=>a+b,0)]),results};
})()
