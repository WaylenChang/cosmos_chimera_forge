function hangingScan(v,role){
 const targets={
 roen:/^(Access card|Pass holder|Hologram|Lanyard|Utility tape|Fold|Puzzle|Tile|Tag|Tie|Webbing|Cord|Crimp|Zip pull|Monitor|Headband|Flash|Tool loop|SewnKeeper)/,
 yeh_chengxi:/^(Cord|Finial|Mug|Rim|Handle|Snap hook|Clasp|Crystal|Refraction|Eye$|Eye\.|Admiralty|Tie|Tool roll|Strap end|Case|Dial|Bail|Bezel|Compass rose|Needle|Pivot|Map wallet|Map tape|D ring|Wrist tie|Scarf tail|Ear stud|Lock\.04[23])/,
 amemori_sumiha:/^(Braided drop|Tip|Piercing|Tassel|Fringe|Ferrule|Silk gleam|Lantern|Prayer slip|Game strap|Pocket game|Key|D pad|Screen|Tab|Pennant|Attachment|Waist sling|Bedroll|Cord|Tail|Brocade\.003|Ribbon binding\.003|Gold thread|Hip pocket|Clasp)/
 };
 const T=THREE,V=T.Vector3,ray=new T.Ray(),hit=new V(),all=[],hits={},info={};
 const inv=v.clone.matrixWorld.clone().invert();
 const seen=new Set();
 function read(m){
  if(!m.isMesh||seen.has(m)||!m.geometry.drawRange.count)return;
  seen.add(m);
  const g=m.geometry,p=g.attributes.position,ix=g.index;
  const slot=m.userData.wardrobeSlot||m.parent?.userData.wardrobeSlot||'-';
  const n=m.userData.name||m.name||m.parent?.userData.name||'child';
  const id=slot+'/'+n;
  const points=[],box=new T.Box3();
  for(let i=0;i<p.count;i++){
   const a=new V().fromBufferAttribute(p,i);
   if(m.isSkinnedMesh)m.boneTransform(i,a);
   a.applyMatrix4(m.matrixWorld).applyMatrix4(inv);
   points.push(a);box.expandByPoint(a);
  }
  const target=targets[role].test(n)&&slot!=='footwear';
  if(target)info[id]=box.getCenter(new V()).toArray().map(x=>Math.round(x*1000));
  let faces;
  all.push({id,box,target,faces(){
   if(faces)return faces;
   faces=[];
   const end=Math.min(ix?ix.count:p.count,g.drawRange.start+g.drawRange.count);
   for(let j=g.drawRange.start;j<end;j+=3){
    const tri=[0,1,2].map(k=>points[ix?ix.getX(j+k):j+k]);
    faces.push({tri,box:new T.Box3().setFromPoints(tri)});
   }
   return faces.sort((a,b)=>a.box.min.x-b.box.min.x);
  }});
 }
 v.clone.traverseVisible(read);
 for(const {mesh:m} of v.meshes)if(m.userData.fittingOnlyLayer==='body')read(m);
 function cut(a,b){
  for(let i=0;i<3;i++){
   const x=a[i],y=a[(i+1)%3];ray.origin.copy(x);ray.direction.subVectors(y,x).normalize();
   if(ray.intersectTriangle(...b,false,hit)&&x.distanceToSquared(hit)>1e-14&&x.distanceToSquared(hit)+1e-14<x.distanceToSquared(y))return true;
  }
 }
 for(const a of all)if(a.target)for(const b of all){
  if(a===b||b.target&&a.id>=b.id||!a.box.intersectsBox(b.box))continue;
  const other=b.faces().filter(f=>a.box.intersectsBox(f.box));
  let count=0;
  for(const f of a.faces()){
   if(!f.box.intersectsBox(b.box))continue;
   for(const h of other){
    if(h.box.min.x>f.box.max.x)break;
    if(f.box.intersectsBox(h.box)&&(cut(f.tri,h.tri)||cut(h.tri,f.tri)))count++;
   }
  }
  if(count)hits[a.id+'|'+b.id]=count;
 }
 if(!Object.keys(info).length)throw Error('No attachments');
 return {info,hits};
}
