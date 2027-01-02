// Check the rendering window, including the extra hand, on both sides.
const tab=require('../../cdp.cjs'),fs=require('fs'),assert=require('node:assert/strict');
const D='../../../../../.local/rebuild40/SingleAF/';
const index=[];
(async()=>{
 for(const s of ['dual','sword_shield_guard','dagger_wand_1h','sword_1h','axe_1h']){
  const role=s==='dual'?'atk_spin':'atk_charged_spin';
  const url='http://127.0.0.1:19831/compare?view=sourceAF&weapon='+s+'&role='+role+'&rate=0.5&cut=1&trail=1&repeat=1'+(s.startsWith('sword')?'&zoom=1.25':s==='axe_1h'?'&zoom=1.1':'');
  await tab(url,async({ev,wait,send,delay,errors})=>{
   await wait('window.compare?.ready');
   const state=await ev(`compare.play(false);[compare.views[1].c.level,document.getElementById('trail').textContent]`);
   console.log(s,state);
   assert.equal(state[1],'橫斬軌跡');
   const [a,b]=state[0],display=[];
   for(const frame of [a-1,a,a+34,b,b+6]){
    const draw=await ev(`compare.seek(${frame}/120/compare.duration);compare.views.map(v=>[v.trace.geometry.drawRange.count,v.trace.geometry.attributes.position.count])`);
    const full=(s==='dual'?4:2)*136,now=frame<=a?0:frame>=b?full:full/2;
    assert.deepEqual(draw,[[now,full],[now,full]]);
    display.push([frame,draw]);
    if(frame===b){
     await delay(60);
     const img=await send('Page.captureScreenshot',{format:'jpeg',quality:92});
     fs.writeFileSync(D+s+'-circle.jpg',Buffer.from(img.data,'base64'));
    }
   }
   index.push({s,url,display});
  });
 }
 fs.writeFileSync(D+'circles.json',JSON.stringify(index,null,2));
})().catch(e=>{console.error(e);process.exitCode=1})
