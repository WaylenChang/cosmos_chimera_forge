// Verify the public review links on first load and reload in the same test profile.
const tab=require('../../cdp.cjs'), fs=require('fs'),assert=require('node:assert/strict');
const base='http://127.0.0.1:19831/compare?view=linkAF&weapon=dual&role=atk_flurry_start&queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish&repeat=1';
const data=[];
(async()=>{
 for (const view of ['linkAF','linkEAF']) for (const rate of ['1','0.5']) {
  const url=base.replace('linkAF',view)+'&rate='+rate+(rate==='1'?'':'&preset=side');
  await tab(url,async ({wait,ev,send,delay})=>{
    for(const cold of [true,false]){
     if(!cold){
      await send('Page.reload',{ignoreCache:false});
      await delay(500);
     }
     await wait('window.compare?.ready && compare.flowState.turn>=4');
     const r=await ev("[compare.views.map(v=>[v.row.revision,v.pack.parser.json.asset.extras.stage]),compare.flowState.turn,document.getElementById('rate').value,document.getElementById('preset').value]");
     assert.deepEqual(r[0],[view==='linkAF'?[39,'SQAD']:[40,'SQAE'],[41,'SQAF']]);
     assert.equal(r[2],rate+'×');
     if(rate==='0.5')assert.equal(r[3],'side');
     data.push({cold,url,result:r});console.log(cold,r);
    }
  });
 }
 fs.writeFileSync('../../../../../.local/rebuild40/SingleAF/reload.json',JSON.stringify(data,null,2));
})().catch(e=>{console.error(e);process.exitCode=1})
