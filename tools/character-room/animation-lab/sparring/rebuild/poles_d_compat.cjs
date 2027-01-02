// Use only the existing dedicated test process. Cache settings are per test tab.
const fs=require('node:fs'),assert=require('node:assert/strict'),withTab=require('../cdp.cjs');
const base='http://127.0.0.1:19831/';
const cases=[
 ['scythe','poles','atk_reap',[0,11,12]],
 ['scythe','refine','adv_roll_right',[11,12,13]],
 ['axe_2h','polish','atk_whirlwind_finish',[12,13]],
 ['axe_hammer_2h','refine','atk_whirlwind_finish',[11,12,13]],
 ['sword_2h','landing','atk_jump',[9,10]]
];
async function run(){
 const result=[];
 for(const [stem,view,role,revision] of cases){
  await withTab(base+'compare?weapon='+stem+'&view='+view+'&role='+role+'&frame=0',async({ev,wait})=>{
   await wait('window.compare?.ready');
   const actual=await ev('S.views.map(v=>v.row.revision)');
   assert.deepEqual(actual,revision);
   assert.equal(await ev("$('elements').hidden"),true);
   result.push({stem,view,role,actual});
  });
 }
 for(const stem of ['spear_2h','banner_2h','scythe','staff_2h']){
  await withTab(base+'compare?weapon='+stem+'&view=linkD&role=atk_dash&queue=atk_sweep&repeat=0&frame=0',async({ev,wait,send})=>{
   await wait('window.compare?.ready');
   await send('Network.enable');
   const receipt={stem};
   const marks=await ev('JSON.stringify(Object.entries(localStorage).sort())');
   for(const phase of ['uncached','warm']){
    await send('Network.setCacheDisabled',{cacheDisabled:phase==='uncached'});
    const ms=await ev('play(false);(async()=>{const then=performance.now();await S.loadBanks();S.seek(.38);return performance.now()-then})()');
    assert(await ev('S.ready&&S.views[1].row.revision===14&&S.views[0].row.revision===13'));
    assert.equal(await ev('JSON.stringify(Object.entries(localStorage).sort())'),marks);
    receipt[phase]=Math.round(ms);
   }
   result.push(receipt);
  });
 }
 console.log(result);
 fs.writeFileSync('.local/rebuild40/poles/D/compatibility.json',JSON.stringify(result,null,2));
}
run().catch(e=>{console.error(e);process.exitCode=1});

