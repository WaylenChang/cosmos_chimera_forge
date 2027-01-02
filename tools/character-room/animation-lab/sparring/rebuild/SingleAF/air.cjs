// Inspect active cycles on their own and frame the complete blade sweep.
const tab=require('../../cdp.cjs'),fs=require('fs'),assert=require('node:assert/strict');
const dest='../../../../../.local/rebuild40/SingleAF/';
const records=[];
(async()=>{
 for(const pair of ['linkAF','linkEAF']){
  for(const isolated of [true,false]){
   const url='http://127.0.0.1:19831/compare?view='+pair+'&weapon=dual&role=atk_flurry_'+(isolated?'loop':'start&queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish')+'&repeat=1&rate=0.5&zoom=1.25'+(isolated?'':'&preset=side');
   await tab(url,async({ev,send,wait})=>{
    await wait('window.compare?.ready&&compare.flowState.turn>='+(isolated?2:4));
    const result=await ev("compare.play(false);[compare.views.map(v=>v.row.revision),compare.flowState.turn,compare.role]");
    assert.deepEqual(result[0],[pair==='linkAF'?39:40,41]);
    records.push({url,result});
    const img=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
    fs.writeFileSync(dest+pair+(isolated?'-roll':'-chain')+'.jpg',Buffer.from(img.data,'base64'));
    console.log(pair,result);
   });
  }
 }
 for(const pair of ['sourceAF','sourceEAF']){
  const url='http://127.0.0.1:19831/compare?view='+pair+'&weapon=dual&role=atk_flurry_loop&repeat=1&rate=0.5&zoom=1.25';
  await tab(url,async({ev,send,wait})=>{
   await wait('window.compare?.ready&&compare.views[1].action.time>0.12');
   const result=await ev("compare.play(false);[compare.views.map(v=>v.row.revision),compare.views.map(v=>v.action.time),compare.role]");
   assert.deepEqual(result[0],[pair==='sourceAF'?39:40,41]);
   assert(Math.abs(result[1][0]-result[1][1])<1e-6);
   records.push({url,result});
   for(const key of [0,8,16,24,32,40,48,56,64]){
    await ev('compare.seek('+key+'/64)');
    const img=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
    fs.writeFileSync(dest+pair+'-roll-'+key+'.jpg',Buffer.from(img.data,'base64'));
   }
   console.log(pair,result);
  });
 }
 fs.writeFileSync(dest+'air.json',JSON.stringify(records,null,2));
})().catch(e=>{console.error(e);process.exitCode=1})
