// Ensure the X control can play a Z-only queue without synthesizing X actions.
const tab=require('../../cdp.cjs'),fs=require('fs'),assert=require('node:assert/strict');
const D='../../../../../.local/rebuild40/SingleZ/';
(async()=>{
 const log=[];
 for(const [stem,route] of [['dual','atk_flurry_start,atk_flurry_loop,atk_flurry_loop,atk_flurry_finish'],['dagger_wand_1h','atk_rise,attack,atk_front,atk_rise'],['axe_1h','atk_shield_charge_start,atk_shield_charge_loop,atk_shield_charge_finish']]){
  const roles=route.split(','),first=roles.shift();
  const url='http://127.0.0.1:19831/compare?view=linkXZ&rate=1.5&repeat=0&weapon='+stem+'&role='+first+'&queue='+roles.join(',');
  await tab(url,async({ev,wait})=>{
   await wait('window.compare?.ready&&compare.flowState.turn==='+roles.length);
   const state=await ev('compare.play(false);[compare.views.map(v=>v.row.revision),compare.role,compare.views[0].c.label]');
   assert.deepEqual(state[0],[33,35]);assert.equal(state[1],roles.at(-1));
   log.push([url,state]);
  });
 }
 console.log(log);fs.writeFileSync(D+'legacy.json',JSON.stringify(log,null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
