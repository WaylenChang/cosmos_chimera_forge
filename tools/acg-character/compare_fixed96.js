(()=>{
 cancelAnimationFrame(frame);
 const fps=FPS96, fixed=window.playback96;
 fixed?.stop();
 const initial=fixed?{...fixed.stats}:null;
 const plan=[['climb_move',66],['craft_forge',6],['run',3],['walk',9],['climb_move',6]];
 const snapshots=[],images=[],costs=[];
 const keys=new Map([...asset.actualClips].map(([key,c])=>[c.name,key]));
 let now=1000;
 function capture(v,j){
  const hash=a=>{
   const words=new Uint32Array(a.buffer,a.byteOffset,a.byteLength/4);
   let h=2166136261;
   for(let i=0;i<words.length;i++)h=Math.imul(h^words[i],16777619);
   return h;
  };
  const geometry=[];
  v.clone.traverseVisible(m=>{
   if(!m.isMesh)return;
   const a=m.geometry.attributes;
   geometry.push([m.name,hash(a.position.array),a.normal&&hash(a.normal.array)]);
  });
  const loads=v.cloth86.sides.flatMap(h=>[h.elbow,h.wrist,h.pleat,h.outer,h.strap].flatMap(b=>[...b.x.toArray(),...b.v.toArray(),...b.load.toArray()]));
  const bones=Array.from(v.bones.values(),b=>b.matrixWorld.toArray()).flat();
  snapshots.push({clip:v.clip.name,j,clock,phase:v.mixer.existingAction(v.clip).time,geometry:geometry.sort(),loads,bones:hash(Float64Array.from(bones))});
 }
 for(const [name,n] of plan){
  selectMotion(keys.get('chr_'+name));
  const v=views[0];
  if(!v||v.clip.name!=='chr_'+name)throw Error(name);
  const start=now;
  for(let i=0;i<=n*fps/30;i++){
   if(fps===10&&n===66&&(i===4||i===5))continue;
   now=start+1000*i/fps;
   const a=performance.now();
   if(!fixed){clock=i/30;previousFrame=0}
   if(fixed){
    fixed.pump(now);
    while(fixed.due())fixed.pump(now);
    fixed.render();
   }else{draw(now);cancelAnimationFrame(frame)}
   costs.push(performance.now()-a);
   if((i*30)%fps===0){
    const j=i*30/fps;
    if(Math.abs(clock-j/30)>1e-7)throw Error('clock '+clock+' expected '+j/30);
    if(j%3===0)capture(v,j);
    if([0,3,n,30,33,60,63].includes(j)){
     const canvas=document.createElement('canvas');canvas.width=320;canvas.height=320;
     canvas.getContext('2d').drawImage(renderer.domElement,0,0,320,320);
     images.push(canvas.toDataURL('image/png'));
    }
   }
  }
  now+=100;
 }
 return {summary:{fps,samples:snapshots.length,images:images.length,costs:costs.reduce((a,b)=>a+b,0),ticks:fixed?Object.fromEntries(Object.entries(fixed.stats).map(([k,v])=>[k,v-initial[k]])):null},snapshots,images,costs,skin396:window.skinStats396};
})()
