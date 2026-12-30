// Measure final rendered triangles in the existing fitting view. Install only in a diagnostic tab.
(() => {
 const T=THREE, V=T.Vector3, cache=new WeakMap(), ray=new T.Ray(), hit=new V();
 function pose(m,frame,tree){
  const g=m.geometry,p=g.attributes.position,index=g.index;
  if(!m.isSkinnedMesh||!index||!p)throw Error('Missing skinned triangles: '+m.name);
  const start=g.drawRange.start, stop=Math.min(index.count,start+g.drawRange.count);
  if(start%3||stop%3||start>=stop)throw Error('Invalid apparel draw range '+m.name);
  let obj=cache.get(m);
  if(!obj||obj.p!==p||obj.index!==index||obj.revision!==index.version||obj.start!==start||obj.stop!==stop){
   obj={p,index,revision:index.version,start,stop,ps:Array.from({length:p.count},()=>new V()),faces:[],box:new T.Box3()};
   cache.set(m,obj);
   for(let i=start;i<stop;i+=3){
    const ids=[index.getX(i),index.getX(i+1),index.getX(i+2)];
    obj.faces.push({ids,points:ids.map(id=>obj.ps[id]),box:new T.Box3()});
   }
  }
  const {ps,faces,box}=obj;
  box.makeEmpty();
  for(let i=0;i<p.count;i++){
   const v=m.boneTransform(i,ps[i].fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(frame);
   box.expandByPoint(v);
  }
  if(!Number.isFinite(box.min.lengthSq()+box.max.lengthSq()))throw Error('Non-finite mesh '+m.name);
  for(const f of faces)f.box.setFromPoints(f.points);
  if(tree){
   if(!obj.root)obj.root=partition(faces.slice());
   else refit(obj.root);
  }
  return {geometry:obj,name:m.userData.name||m.name||m.parent.userData.name};
 }
 function partition(faces){
  const box=new T.Box3();
  for(const f of faces)box.union(f.box);
  if(faces.length<=8)return {box,faces};
  const size=box.getSize(new V()),axis=size.x>size.y&&size.x>size.z?'x':size.y>size.z?'y':'z';
  faces.sort((a,b)=>a.box.min[axis]-b.box.min[axis]);
  const mid=faces.length>>1;
  return {box,a:partition(faces.slice(0,mid)),b:partition(faces.slice(mid))};
 }
 function refit(node){
  const box=node.box.makeEmpty();
  if(node.faces){for(const f of node.faces)box.union(f.box)}
  else box.union(refit(node.a)).union(refit(node.b));
  return box;
 }
 function crosses(a,b){
  for(let k=0;k<3;k++){
   const from=a[k],to=a[(k+1)%3];
   ray.origin.copy(from);ray.direction.subVectors(to,from).normalize();
   if(ray.intersectTriangle(b[0],b[1],b[2],false,hit)&&from.distanceToSquared(hit)<from.distanceToSquared(to))return true;
  }
  return false;
 }
 function intersections(f,node,key,results){
  if(!node.box.intersectsBox(f.box))return;
  if(!node.faces){
   intersections(f,node.a,key,results);intersections(f,node.b,key,results);return;
  }
  for(const band of node.faces){
   if(!band.box.intersectsBox(f.box))continue;
   if(!crosses(band.points,f.points)&&!crosses(f.points,band.points))continue;
   const row=results[key]??=[0,new Set(),[]];
   row[0]++;
   for(const id of band.ids)row[1].add(id);
   if(row[2].length<4)row[2].push([band.ids[0],...hit.toArray().map(v=>Math.round(1000*v))]);
  }
 }
 window.webbing1230=function(view){
  const started=performance.now(),role=asset.model.userData.rainProfile;
  if(!['roen','yeh_chengxi'].includes(role)||view.studioProp||view.studioPropId)throw Error('Incompatible webbing mount');
  const body=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
  const sk=body.skeleton,j=sk.bones.findIndex(b=>b.name==='UpperChest');
  if(j<0)throw Error('Missing UpperChest');
  const frame=new T.Matrix4().multiplyMatrices(sk.bones[j].matrixWorld,sk.boneInverses[j]).invert();
  const wear=[],bands=[],pads=[],results={};
  view.clone.traverseVisible(m=>{
   if(!m.isSkinnedMesh||!m.geometry.drawRange.count)return;
   const name=m.userData.name||m.name,slot=m.userData.wardrobeSlot||m.parent?.userData?.wardrobeSlot;
   if(slot==='pack'){
    if(/^(Shoulder harness|Shoulder strap)([.]|$)/.test(name))bands.push(pose(m,frame,true));
    else if(/^(Shoulder pad|Harness pad)([.]|$)/.test(name))pads.push(pose(m,frame,true));
   }else if(['outer','middle','inner'].includes(slot)||m.parent?.userData?.name==='Sailor lapel'){
    wear.push(pose(m,frame,false));
   }
  });
  if(bands.length!==2||pads.length!==2||!wear.length)throw Error('Webbing coverage '+[bands.length,pads.length,wear.length]);
  if(window.receiveWebbing1230)window.receiveWebbing1230(bands.concat(pads),wear,frame.clone().invert());
  const tracks=bands.map(({geometry:{ps}})=>{
   const w=role==='roen'?12:20, count=role==='roen'?37:22, edges=role==='roen'?[3,9]:[0,10];
   if(ps.length!==count*w)throw Error('Strap topology drift');
   return Array.from({length:count},(_,j)=>edges.map(k=>ps[j*w+k].toArray().map(x=>Math.round(x*100000)/100)));
  });
  for(const band of bands.concat(pads))for(const g of wear){
   if(!band.geometry.box.intersectsBox(g.geometry.box))continue;
   const key=band.name+'/'+g.name;
   for(const f of g.geometry.faces)intersections(f,band.geometry.root,key,results);
  }
  for(const row of Object.values(results))row[1]=Array.from(row[1]).sort((a,b)=>a-b);
  return {results,tracks,bandCount:bands.length,padCount:pads.length,wearCount:wear.length,elapsedMs:performance.now()-started};
 };
})();
