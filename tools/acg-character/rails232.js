 const [id,c]=clips.find(([,c])=>c.name==='chr_run');
 v.mixer.stopAllAction();v.clip=c;v.id=id;
 const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
 action.clampWhenFinished=true;action.reset().play();
 function pose(t){
  action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
  v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
 }
 const bands=()=>v.meshes.map(q=>q.mesh).filter(m=>m.visible&&m.userData.wardrobeSlot==='pack'&&/^(Shoulder strap|Strap pad|Strap leather|Slider|Sternum belt|Piping)$/.test((m.userData.name||m.name).split('.')[0]));
 function fitted(){
  const b=body.skeleton,i=b.bones.findIndex(j=>j.name==='UpperChest');
  const inv=new M().multiplyMatrices(b.bones[i].matrixWorld,b.boneInverses[i]).invert();
  const result={};
  for(const m of bands()){
   const p=m.geometry.attributes.position;
   const at=i=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(inv);
   const key=m.userData.name||m.name;
   if(!/^(Shoulder strap|Strap pad|Strap leather)/.test(key)){result[key]=[at(0).toArray()];continue}
   const width=key.startsWith('Shoulder strap')?7:9,rows=p.count/(2*width);
   result[key]=Array.from({length:rows},(_,r)=>[0,(width-1)/2,width-1].flatMap(k=>[at(r*width+k).toArray(),at(r*width+k+width*rows).toArray()]));
  }
  return result;
 }
 function intersections(){
  const straps=bands().filter(m=>/^(Shoulder strap|Strap pad|Strap leather)/.test(m.userData.name||m.name)).map(m=>[m.name,slice(m)]);
  const hits={};
  for(const {mesh:m} of v.meshes)if(m.visible&&m.isSkinnedMesh&&/^(Draped silk|Shoulder|Shoulder facing|Kosode|Lapel|Blouse|Underlayer|Windbreaker|Jersey|Balloon sleeve|Lacquer braid)$/.test((m.userData.name||m.name).split('.')[0])){
   const layer=slice(m);
   for(const [key,strap] of straps){
    const n=count(layer,strap,false);
    if(n)hits[key+'|'+m.name]=n;
   }
  }
  return hits;
 }
 const results=[],pictures={};
 const shots=()=>['front','side','shoulder','rear','full'].map(k=>shot(k));
 const n=Math.ceil(c.duration*30-1e-7);
 for(let j=0;j<=n;j++){
  const t=Math.min(j/30,c.duration);window.freeze=j>0;pose(t);window.freeze=true;
  const sim=v.cloth86;
  const state=sim.sides.map(h=>h.strap.nodes?h.strap.nodes.map(q=>q.shift.toArray()):[h.load.toArray()]);
  const sample=[0,6,12,18,21].includes(j);
  const row={j,t,state,rails:fitted(),hits:sample?intersections():null};
  results.push(row);
  if(sample)pictures[j]=shots();
 }
 const garment=()=>v.meshes.map(q=>q.mesh).filter(m=>m.visible&&m.isSkinnedMesh&&['bottoms','middle'].includes(m.userData.wardrobeSlot));
 const skin=()=>body.skeleton.bones.flatMap(b=>b.matrixWorld.toArray());
 const read=()=>Object.fromEntries(garment().map(m=>[m.name,m.geometry.attributes.position.array.slice()]));
 const before=read(),bones=skin(),changes=[];
 try{
  for(const slot of ['off','original','off','original']){
   asset.outfit.set('pack',slot);applyVisibility();pose(c.duration);
   const now=read(),rig=skin(),different={};
   if((bands().length>0)!==(slot==='original'))throw Error('Visibility mismatch');
   for(const name in before){
    const p=before[name],q=now[name];
    if(!q||p.length!==q.length)throw Error('Garment mismatch '+name);
    let d=0;for(let i=0;i<p.length;i++)d=Math.max(d,Math.abs(p[i]-q[i]));
    if(d)different[name]=d*1000;
   }
   changes.push({slot,different,bones:Math.max(...bones.map((x,i)=>Math.abs(x-rig[i])))});
   pictures['toggle'+changes.length]=shots();
  }
 }finally{asset.outfit.set('pack','original');applyVisibility()}
 return {summary:{steps:results.length,changes:changes.map(c=>Object.keys(c.different).length)},changes,results,pictures};
})()
