 const trace=[];
 function verify(condition,detail){
  if(!condition)throw Error(detail+' at '+clock+' debt '+fixed.debt);
 }
 function pump(dt,label){
  now+=dt;
  fixed.pump(now);fixed.render();
  if(!label)return;
  const v=views[0];
  capture(v,trace.length);
  trace.push({label,clip:v.clip.name,clock,debt:fixed.debt,paused:window.freeze,
   steps:fixed.stats.steps-initial.steps,resets:fixed.stats.initial-initial.initial,
   outfit:Object.fromEntries(asset.outfit)});
 }
 function rate(x){
  $('playRate').value=String(x);
  $('playRate').dispatchEvent(new Event('change',{bubbles:true}));
  verify(Number($('playRate').value)===x,'Speed control');
 }
 function click(id){$(id).click()}
 function expect(dt,n,label){
  const start=fixed.stats.steps;
  pump(dt,label);
  verify(fixed.stats.steps-start===n,label);
 }
 click('again');pump(0,'start');
 verify(clock===0&&!window.freeze,'Start');
 expect(35,1,'normal');
 click('pause');pump(5,'pause');
 const held=clock;
 expect(500,0,'held');
 verify(window.freeze&&clock===held,'Pause drift');
 const seek=$('seekTime');
 seek.value='250';seek.dispatchEvent(new Event('input',{bubbles:true}));
 pump(0,'seek');
 const at=clock;
 verify(window.freeze&&at>held,'Seek');
 click('nextFrame');pump(0,'step');
 verify(Math.abs(clock-at-1/30)<1e-7&&window.freeze,'Forward step');
 click('previousFrame');pump(0,'back');
 verify(Math.abs(clock-at)<1e-7&&window.freeze,'Reverse step');
 click('again');pump(1,'replay');
 verify(!window.freeze&&clock===0,'Replay');
 rate(.5);expect(35,0,'half waiting');expect(35,1,'half step');
 rate(2);expect(17,1,'double step');
 rate(1);
 const oldTime=clock,oldDebt=fixed.debt;
 if(Object.hasOwn(document,'hidden'))throw Error('Unexpected visibility override');
 try{
  Object.defineProperty(document,'hidden',{value:true,configurable:true});
  document.dispatchEvent(new Event('visibilitychange'));
  expect(5000,0,'simulated hidden');
 }finally{
  delete document.hidden;
  document.dispatchEvent(new Event('visibilitychange'));
 }
 expect(3000,0,'visible');
 verify(clock===oldTime&&fixed.debt===oldDebt,'Hidden time integrated');
 expect(34,1,'after visibility');
 for(const motion of ['walk','climb_move']){
  const before=views[0];
  selectMotion(keys.get('chr_'+motion));
  window.freeze=false;
  pump(100,'mount '+motion);
  verify(views[0]!==before&&views[0].clip.name==='chr_'+motion,'Motion remount');
  verify(asset.outfit.get('pack')==='original','Pack changed');
  expect(35,1,'tick '+motion);
 }
 return {trace,snapshots,worker:window.sleeveStats335};
})()
