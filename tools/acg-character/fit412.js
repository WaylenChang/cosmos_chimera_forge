// A private attribute lets bundled boneTransform reload the fitted red wall.
// Nothing is published before checking the actual sleeve field of this tick.
function fit412(targets,legs,stats){
 const pending=[];
 const begin=performance.now();
 for(const layer of ['Red skirt','Over skirt','Apron'])for(const t of targets){
  const {m,geo}=t;
  if(m.userData.studyPart!==layer||!m.visible||m.geometry!==geo)continue;
  const attrs=geo.attributes,p=attrs.position;
  const out=t.scratch412??=p.clone();
  if(out.array.length!==p.array.length||out.array.buffer===p.array.buffer)throw Error('Skirt scratch layout');
  out.array.set(p.array);
  out.version=0;
  let changed;
  try{
   attrs.position=out;
   changed=legs.fit(m,out,layer==='Red skirt'?.009:layer==='Over skirt'?.024:.035);
   if(layer==='Red skirt')legs.support(m,out);
  }finally{attrs.position=p}
  pending.push({t,p,out,changed,version:p.version,array:p.array,dirty:t.dirty});
 }
 stats.prepared412++;
 stats.earlyMs412+=performance.now()-begin;
 let consumed=false;
 return pushed=>{
  if(consumed)throw Error('Repeated skirt fit');
  consumed=true;
  if(pushed){
   // Support is a max envelope. Rebuild it from zero after even one push.
   legs.clearLining412();
   stats.retry412++;
   return false;
  }
  for(const {t,p,array,version,dirty} of pending){
   // Pressure also notifies Three.js of already dirty targets on zero push.
   if(t.m.geometry!==t.geo||t.geo.attributes.position!==p||p.array!==array||
      t.dirty!==dirty||p.version!==version+Number(dirty))throw Error('Skirt changed before publication');
  }
  for(const {t,p,out,changed} of pending)if(changed){
   p.array.set(out.array);
   p.needsUpdate=true;
   t.dirty=true;
  }
  stats.accepted412++;
  return true;
 };
}
