 // Observe final skinned stations. Do not touch solver state or source geometry.
 const extra={},rings={};
 for(const {mesh:m} of lower){
  const {rest,world}=cache294.get(m),n=rest.length/2,w=n===285?15:n===729?27:4;
  const part=m.userData.studyPart;
  const e=extra[m.name]={part,compression:0,extension:0,anchor:[],hem:[],opening:0};
  for(let i=0;i<world.length;i+=w){
   let width=0;
   for(let j=i+1;j<i+w;j++)width+=world[j].distanceTo(world[j-1])-rest[j].distanceTo(rest[j-1]);
   e.compression=Math.max(e.compression,-1000*width);
   e.extension=Math.max(e.extension,1000*width);
  }
  for(let i=0;i<w;i++){
   e.anchor.push(world[i].toArray());
   e.hem.push(world[n-w+i].toArray());
  }
  e.opening=1000*world[n-w].distanceTo(world[n-1]);
  if(w===15)(rings[part]??=[]).push({e,rest,world,n,w});
 }
 for(const ring of Object.values(rings))for(const s of ring){
  const {e,rest,world,n,w}=s;
  let min=Infinity,next;
  for(const t of ring)if(t!==s){
   let d=0;
   for(let i=0;i<n;i+=w)d+=rest[i+w-1].distanceToSquared(t.rest[i]);
   if(d<min){min=d;next=t}
  }
  e.neighbor=next.e===e?'self':Object.keys(extra).find(k=>extra[k]===next.e);
  const gap=i=>1000*(world[i+w-1].distanceTo(next.world[i])-rest[i+w-1].distanceTo(next.rest[i]));
  e.join=gap(0);e.slide=gap(n-w);
 }
 const hide=[];
 try{
  for(const {mesh:m} of v.meshes)if(m.visible&&m.userData.studyPart!=='Red skirt'&&m.userData.fittingOnlyLayer!=='body'){
   hide.push([m,m.layers.mask]);m.layers.mask=0;
  }
  sheet.sample(step,times.length-1);
  extra.iso=sheet.jpeg();
 }finally{for(const [m,mask] of hide)m.layers.mask=mask}
