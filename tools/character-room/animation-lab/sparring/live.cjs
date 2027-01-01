const fs=require('fs'),withTab=require('./cdp.cjs'),assert=require('node:assert/strict');
const out='.local/sparring-0101/';
withTab('http://127.0.0.1:19830/#video',async({ev,wait,send,delay,errors})=>{
 await wait("window.stage?.ready&&stage.mode==='video'");
 await ev("stage.play(false);$('loop').classList.remove('on');window.sheet=document.createElement('canvas');sheet.width=1248;sheet.height=1000;true");
 const results={};
 for(let i=0;i<await ev('stage.banks.video.rows.length');i++){
  await ev(`(async()=>{$('one').selectedIndex=${i};await stage.load('video',true);$('overlay').click();play(true);return true})()`);
  await wait("!stage.playing&&stage.time>=stage.total-.02",9000);
  const result=await ev(`(async()=>{
   const i=${i},a=stage.actors[0],W=312,H=125,x=i%2*W*2,y=Math.floor(i/2)*2*H;
   const ctx=sheet.getContext('2d');
   for(const [j,t] of [.29,.60].entries()){
    seek(state.total*t);film.currentTime=state.time;
    for(let n=0;n<120&&(film.seeking||film.readyState<2);n++)await new Promise(r=>setTimeout(r,12));
    if(film.seeking||film.readyState<2)throw Error('seek');
    const h=Math.min(H,W/a.row.aspect),w=h*a.row.aspect;
    ctx.fillStyle='#183048';ctx.fillRect(x+j*W,y,W,H*2);ctx.drawImage(film,x+j*W+(W-w)/2,y+(H-h)/2,w,h);
    const dom=renderer.domElement;
    yaw=0;render();ctx.globalAlpha=.64;ctx.drawImage(dom,x+j*W,y,W,H);
    ctx.globalAlpha=1;yaw=1.18;render();ctx.drawImage(dom,x+j*W,y+H,W,H);
    ctx.fillStyle='white';ctx.font='12px sans-serif';ctx.fillText(a.row.key+' '+state.time.toFixed(2),x+j*W+4,y+H*2-6);
   }
   return [a.row.key,state.total,film.duration,film.playbackRate,a.row.best];
  })()`);
  console.log('1x',result[0],result[4]);results[result[0]]=result.slice(1);
 }
 fs.writeFileSync(out+'overlay.jpg',Buffer.from(await ev("sheet.toDataURL('image/jpeg',.91).split(',')[1]"),'base64'));
 await ev("stage.load('duel',true)");
 const modes=await ev(`(async()=>{
  $('policy').value='manual';configure();
  const tests=[];
  for(const [role,lead] of [['block',.4],['parry',.45],['evade',.55]]){
   configure();seek(state.sim.turns[0].wall-lead);defend(role);
   tests.push(state.sim.turns[0].outcome);
   seek(state.total);$('reset').click();
   if(state.time!==0||inputs.length)throw Error('stale input');
  }
  $('policy').value='open';$('gap').value='1.2';configure();tests.push(state.sim.turns[0].outcome);
  $('gap').value='0';$('policy').value='mixed';configure();
  for(const t of [0,.24,.75,.98,.42,.11,.62,1])seek(state.total*t);
  $('swap').click();
  return tests;
 })()`);
 assert.deepEqual(modes,['block','parry','evade','miss']);await wait("stage.ready");
 assert.equal(errors.length,0);
 fs.writeFileSync(out+'live.json',JSON.stringify({results,modes},null,2));
 console.log('PASS',modes);
},[1248,715]).catch(e=>{console.error(e);process.exitCode=1});
