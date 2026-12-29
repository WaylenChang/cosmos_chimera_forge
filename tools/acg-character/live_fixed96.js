(async()=>{
 const engine=window.playback96;
 const wait=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now())));
 const marks=[];
 const counts=()=>engine?{...engine.stats}:{};
 const start=counts();
 for(let j=0;j<41;j++){
  const now=await wait();
  marks.push({now,t:clock,...counts(),debt:engine?.debt});
 }
 const end=counts();
 const duration=(marks.at(-1).now-marks[0].now)/1000;
 const real=(marks.at(-1).t-marks[0].t)/duration;
 const summary={duration,display:40/duration,simulation:real*30,real,draws:renderer.info.render,stats:end};
 if(engine){
  summary.painted=(end.paints-marks[0].paints)/duration;
  $('pause').click();
  await wait();await wait();
  const held=clock;
  const count=engine.stats.steps;
  for(let i=0;i<5;i++)await wait();
  if(held!==clock||engine.stats.steps!==count)throw Error('Pause drift');
  $('nextFrame').click();await wait();await wait();
  summary.single=clock-held;
  $('again').click();await wait();await wait();
  summary.replay=clock;
  await wait();await wait();
  summary.resumed=clock;
 }
 return {marks,summary};
})()
