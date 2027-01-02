// Inspect the moving grip at release, pivot and closure in the actual mixer.
const tab=require('../../cdp.cjs'),fs=require('fs'),assert=require('node:assert/strict');
const D='../../../../../.local/rebuild40/SingleAD/';
const root='http://127.0.0.1:19831/compare?view=linkAD&role=atk_rise&queue=attack,atk_front,atk_rise&rate=0.5&repeat=0&focus=hilt&weapon=';
(async()=>{
 for(const weapon of ['dual','dagger_wand_1h']){
  await tab(root+weapon,async({ev,wait,send,delay})=>{
   await wait('window.compare?.ready&&compare.flowState.combo');
   const id=await ev('compare.play(false);compare.flowState.parts.at(-1).id');
   assert.equal(id,'sq_atk_rise__attack');
   for(const t of [.14,.30,.41,.53,.67]){
    const bound=await ev(`(()=>{const a=compare.flowState.parts.at(-1);compare.seek((a.start+(a.end-a.start)*${t})/compare.duration);return compare.views[1].bound})()`);
    assert.equal(bound,id);
    await delay(60);
    const image=await send('Page.captureScreenshot',{format:'jpeg',quality:91});
    fs.writeFileSync(D+weapon+'-flip-'+Math.round(100*t)+'.jpg',Buffer.from(image.data,'base64'));
   }
   console.log(weapon,id);
  });
 }
})().catch(e=>{console.error(e);process.exitCode=1});
