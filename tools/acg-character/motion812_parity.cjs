// Deterministic paired control. Never used for live submission rates.
module.exports=async({ev,save})=>{
 const rows=await ev('('+replay.toString()+')()');
 save('vertex',rows);
 console.log(rows.length,rows.at(-1).byName);
 async function replay(){
  const p=playback96,log=[];
  p.stop();cancelAnimationFrame(frame);
  clock=0;
  buildViews();
  const v=views[0],initial=body103.stats.body,lanes=Object.values(live415).map(l=>l.done);
  window.freeze=false;
  previousFrame=0;
  const base=performance.now();
  const hash=async chunks=>{
   const n=chunks.reduce((sum,a)=>sum+a.byteLength,0);
   const dst=new Uint8Array(n);
   let i=0;
   for(const a of chunks){dst.set(new Uint8Array(a.buffer,a.byteOffset,a.byteLength),i);i+=a.byteLength}
   const h=await crypto.subtle.digest('SHA-256',dst);
   return Array.from(new Uint8Array(h),x=>x.toString(16).padStart(2,'0')).join('');
  };
  for(let i=0;i<=36;i++){
   p.pump(base+i*1000/30);p.render();
   if(v!==views[0]||Math.abs(clock-i/30)>1e-5)throw Error('unexpected control history '+i+' '+clock);
   const parts=[],names=[];
   v.clone.traverseVisible(m=>{if(m.isMesh){parts.push(m.geometry.attributes.position.array);names.push(m.name)}});
   const matrices=new Float64Array([...v.bones.values()].flatMap(b=>b.matrixWorld.elements));
   const order=names.map((name,j)=>j).sort((a,b)=>names[a].localeCompare(names[b]));
   const detail=[0,1,18,36].includes(i)?await Promise.all(parts.map(async (arr,j)=>[names[j],await hash([arr])])):null;
   log.push({i,detail,name:v.clip.name,meshes:parts.length,bones:await hash([matrices]),positions:await hash(parts),byName:await hash(order.map(j=>parts[j])),body:body103.stats.body-initial,done:Object.values(live415).map((l,j)=>l.done-(lanes[j]||0))});
  }
  return log;
 }
};
