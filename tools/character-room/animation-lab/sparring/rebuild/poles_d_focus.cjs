// Compare the authored beats to selected, local video cues in the shared review profile.
const fs=require('node:fs'),assert=require('node:assert/strict'),withTab=require('../cdp.cjs');
const out='.local/rebuild40/poles/D/';
const shots=[
 ['spear_2h','atk_dash','refn53'],['spear_2h','atk_front','nio17'],
 ['banner_2h','atk_front','nio17'],['banner_2h','atk_sweep_l','nio18'],
 ['staff_2h','atk_rise','soloStaff'],['staff_2h','atk_sweep','takeSweep'],
 ['scythe','atk_reap','e36'],['scythe','atk_whirlwind','refn65'],
 ['spear_2h','atk_jump','nio19'],['spear_2h','atk_roll','nio40']
];
async function run(){
 const receipt=[];
 for(const [stem,role,film] of shots){
  const url='http://127.0.0.1:19831/compare?weapon='+stem+'&view=reach&role='+role+'&film='+film+'&sync=event&frame=0';
  await withTab(url,async({ev,wait,send})=>{
   await wait('window.compare?.ready&&refs.ready',30000);
   const meta=await ev("[S.views.map(v=>v.row.revision),S.views[1].c.route,refs.clip,refs.anchor,refs.span,$('back').href,S.views[1].c.event.tick]");
   console.log(stem,role,meta);
   assert.deepEqual(meta[0],[13,14]);assert.equal(meta[1],role);assert.equal(meta[2],film);assert(meta[5].includes('version=PD'));
   for(const offset of [-22,0,16,32]){
    const shot=await ev(`(()=>{
     const v=S.views[1],t=v.c.event.tick+${offset};
     const close=${offset===32};
     $('track').value=close?'hilt':'hips';$('track').onchange();
     yaw=${offset===16?.49:offset===32?-1.25:1.28};zoom=close?.72:.87;
     $('bones').classList.toggle('on',${offset===-22});seek(cursorAt(v.c,t/120));draw();
     const fx=v.fx?.mesh;
     if(fx&&${offset===0}){
      if(!fx.visible||fx.geometry.drawRange.count<1)throw Error('missing spell');
      $('elements').click();if(fx.visible)throw Error('cannot hide spell');
      $('elements').click();if(!fx.visible)throw Error('cannot restore spell');
     }
     return {t,target:refs.target,times:S.views.map(w=>w.action.time),vertices:fx?.visible?fx.geometry.drawRange.count:0};
    })()`);
    assert(Math.abs(shot.times[0]-shot.times[1])<.000001);
    if(!offset)assert(Math.abs(shot.target-meta[3])<.001);
    await wait("!$('refVideo').seeking&&$('refVideo').readyState>=2&&Math.abs($('refVideo').currentTime-refs.target)<.05",10000);
    const data=await send('Page.captureScreenshot',{format:'jpeg',quality:91});
    const name=stem+'-'+role+'-'+offset+'.jpg';
    fs.writeFileSync(out+name,Buffer.from(data.data,'base64'));
    receipt.push({url,name,...shot,actual:await ev("$('refVideo').currentTime")});
   }
  },[1520,812]);
 }
 fs.writeFileSync(out+'focus.json',JSON.stringify(receipt,null,2));
}
run().catch(e=>{console.error(e);process.exitCode=1});

