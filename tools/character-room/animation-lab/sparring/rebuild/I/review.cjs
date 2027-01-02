// Seek decoded film and live rig on the same I samples. Do not write reference preferences.
const withTab=require('../../cdp.cjs'),assert=require('node:assert/strict'),fs=require('node:fs');
const base='http://127.0.0.1:19831/',out='.local/rebuild40/poles/I/';
async function run(){
 const result={};
 for(const stem of ['spear_2h','banner_2h','staff_2h','scythe']){
  const url=base+'compare?weapon='+stem+'&view=sourceI&rig=1&frame=0&sync=event&rate=0.5';
  await withTab(url,async({ev,wait,send,delay})=>{
   await wait('window.compare?.ready&&refs.ready&&!!refs.rig?.input',30000);
   const before=await ev("JSON.stringify(localStorage)");
   const takes=await ev(`(()=>{play(false);return Object.entries(S.views[1].row.clips).filter(([k,c])=>!c.transition).map(([k,c])=>[k,c.route,c.id,c.videoCue,c.motion.video?.clip,c.event.tick,c.frames])})()`);
   const rows=result[stem]={};
   for(const [key,role,id,cue,track,hit,n] of takes){
    const r=rows[role]={id,track,cue};
    r.rig=await ev(`(()=>{ $('refMode').value='rig'; S.select(${JSON.stringify(key)});const c=S.views[1].c;
     if(c.id!==${JSON.stringify(id)}||!refs.rig.input||S.views[0].row.revision!==18||S.views[1].row.revision!==22)throw Error('bank');
     return [0,.24,.54,.79,1].map(x=>{S.seek(x);draw();return S.views.map(v=>{
      const w=toolOf(v);if(!w.matrixWorld.elements.every(Number.isFinite))throw Error('pose');return w.matrixWorld.elements.slice(12,15);
     })})})()`);
    if(!cue)continue;
    await ev("$('sync').value=S.views[1].c.event.at?'event':'phase';$('refMode').value='movie';$('refMode').onchange();true");
    try {
     await wait("refs.ready&&$('refVideo').readyState>=2",18000);
    } catch(err){
     console.error(stem,role,cue,await ev("({clip:refs.clip,ready:refs.ready,message:$('refWait').textContent,url:$('refVideo').currentSrc,error:$('refVideo').error?.message})"));throw err;
    }
    const info=await ev("({clip:refs.clip,measured:!!refs.measured,range:refs.span,anchor:refs.anchor})");
    r.player=info;r.samples=[];
    if(info.clip!==cue[0])throw Error(role+' expected '+cue[0]+' loaded '+info.clip);
    const pivot=hit||Math.floor(n/2);
    for(const tick of [...new Set([0,Math.max(1,pivot-26),pivot,Math.min(n-2,pivot+19),n-1])]){
     const target=await ev(`(()=>{let c=S.views[1].c;S.seek(cursorAt(c,${tick}/120));draw();return refs.target})()`);
     await ev(`new Promise((resolve,reject)=>{const end=performance.now()+6500;function check(){
     if(!$('refVideo').seeking&&$('refVideo').readyState>=2)return resolve(true);
     if(performance.now()>end)return reject(Error('decoder timeout'));setTimeout(check,12)}check()})`);
     const actual=await ev("$('refVideo').currentTime");
     assert(Math.abs(actual-target)<.04,role+' film drift '+actual+' '+target);
     r.samples.push({tick,target,actual});
     if(tick===pivot&&['atk_front','atk_dash','atk_whirlwind_loop','atk_reap','atk_jump','atk_sweep'].includes(role)){
      const data=await send('Page.captureScreenshot',{format:'jpeg',quality:86});
      fs.writeFileSync(out+stem+'-'+role+'-film.jpg',Buffer.from(data.data,'base64'));
     }
    }
   }
   assert.equal(await ev("JSON.stringify(localStorage)"),before);
   console.log(stem,Object.keys(rows).length,'clips',Object.values(rows).filter(r=>r.samples).length,'film comparisons');
   fs.writeFileSync(out+'review.partial.json',JSON.stringify(result));
  },[1280,736]);
 }
 fs.writeFileSync(out+'review.json',JSON.stringify(result,null,1));
}
run().catch(e=>{console.error(e);process.exitCode=1});

