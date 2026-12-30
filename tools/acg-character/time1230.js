// Time the stock draw loop. Do not load the triangle probes in this tab.
window.time1230=async function(name,seconds,settle){
 const select=$('clipSelect');
 const [id,c]=[...asset.actualClips].find(([,clip])=>clip.name===name);
 if(window.freeze||document.hidden||state.layer!=='dressed')throw Error('Paused or invisible stage');
 const frames=[],start=performance.now();
 select.value=id;select.dispatchEvent(new Event('change',{bubbles:true}));
 const v=views[0],actor=v.clone;
 if(v.clip!==c||v.bones.size!==276||asset.outfit.get('pack')!=='original')throw Error('Bad motion mount');
 const fit=window.fitFrame,draw=renderer.render;
 let fits=0,fitMs=0,frameT=-1,unique=0,same=0,replaced=0,history,lastFit=-1;
 window.fitFrame=function(view,t){
  const begin=performance.now();
  const result=fit.apply(this,arguments);
  if(view===v){
   if(v.fabric26!==history){if(history)replaced++;history=v.fabric26}
   fitMs=performance.now()-begin;lastFit=t;fits++;
  }
  return result;
 };
 renderer.render=function(scene,camera){
  const begin=performance.now(),result=draw.apply(this,arguments),end=performance.now();
  if(scene===v.scene&&camera===v.camera){
   if(frameT===clock)same++;
   else{
    if(lastFit!==clock||v.fabric26?.time!==clock||v.studioProp||v.studioPropId||
       !v.knees.mesh.lining1229?.visible||v.clip!==c||v.clone!==actor)throw Error('Stale frame');
    frameT=clock;unique++;
    frames.push({wall:(end-start)/1000,clock,fitMs,drawMs:end-begin,
     calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,fits});
   }
  }
  return result;
 };
 try{
  const next=()=>new Promise(resolve=>requestAnimationFrame(resolve));
  while(frames.length<2||frames.at(-1).wall<settle){
   if(performance.now()-start>30000)throw Error('No warm-up');
   await next();
  }
  const first=frames.at(-1),from=frames.length-1;
  while(frames.at(-1).wall-first.wall<seconds||frames.length-from<3){
   await next();
   if(performance.now()-start>(seconds+settle+30)*1000)throw Error('Live draw timeout');
   if(views[0]!==v||document.hidden||window.freeze)throw Error('Lost actor or foreground');
  }
  const last=frames.at(-1),dt=last.wall-first.wall,sim=last.clock-first.clock;
  const windowRows=frames.slice(from),gaps=windowRows.slice(1).map((r,i)=>1000*(r.wall-windowRows[i].wall));
  const pct=(a,p)=>a.slice().sort((x,y)=>x-y)[Math.ceil(p*a.length)-1];
  const debt=windowRows.map(r=>r.wall-first.wall-(r.clock-first.clock));
  const fps=gaps.length/dt;
  const ticks=windowRows.slice(1).map((r,i)=>r.clock-windowRows[i].clock);
  const seatReset=ticks.filter(t=>t>=.1).length;
  const streamReset=ticks.filter(t=>t>.16).length;
  const fitHz=(last.fits-first.fits)/dt;
  const cycle=c.duration+(asset.cycles&&!asset.cycles.has(name)?2*recoverySeconds:0);
  return {name,id,seconds,settle,frames,from,unique,same,fits,replaced,firstPaint:frames[0].wall,
   fps,simRate:sim/dt,growth:dt-sim,peakDebt:Math.max(...debt),p50:pct(gaps,.5),p95:pct(gaps,.95),worst:Math.max(...gaps),
   slow:gaps.filter(g=>g>2000/30).length,fit50:pct(windowRows.map(r=>r.fitMs),.5),draw50:pct(windowRows.map(r=>r.drawMs),.5),
   elapsed:dt,sim,cycle,seatReset,streamReset,fitHz,wraps:Math.floor(last.clock/cycle)-Math.floor(first.clock/cycle),
   pass:seconds>=20&&!seatReset&&fitHz>=29.91&&fps>=29.91&&sim/dt>=.997&&dt-sim<=.001&&replaced===0};
 }finally{renderer.render=draw;window.fitFrame=fit}
};
