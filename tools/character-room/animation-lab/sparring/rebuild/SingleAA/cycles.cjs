// Reuse the dedicated test process and inspect real wraparound and missed queues.
const tab=require('../../cdp.cjs'),fs=require('fs'),assert=require('node:assert/strict');
const base='http://127.0.0.1:19831/compare?view=linkAA&rate=1.5&repeat=1&weapon=';
(async()=>{
 const evidence=[];
 for(const route of ['dual&role=atk_flurry_loop','sword_shield_guard&role=atk_shield_charge_loop','dual&role=attack&queue=atk_flurry_loop,attack','sword_shield_guard&role=atk_shield_charge_start&queue=atk_shield_charge_loop,atk_shield_charge_loop,atk_shield_charge_finish','axe_1h&role=atk_shield_charge_start&queue=atk_shield_charge_loop,atk_shield_charge_finish','dagger_wand_1h&role=idle_forward&queue=adv_watch_forward,attack,atk_front,atk_rise','dual&role=atk_flurry_start&queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish','sword_1h&role=atk_front','dual&role=atk_melee_sweep_l&queue=atk_melee_front_r','dagger_wand_1h&role=attack&queue=atk_front,atk_rise']){
  await tab(base+route,async({ev,wait})=>{
   await wait("window.compare?.ready&&compare.flowState.turn>="+(route.includes('queue')?route.split(',').length+1:1));
   const sample=await ev("compare.play(false);[compare.role,compare.flowState.turn,compare.views.map(v=>v.row.revision),compare.flowState.parts.map(p=>p.id)]");
   assert.deepEqual(sample[2],[35,36]);assert.equal(sample[0],route.split('role=')[1].split('&')[0]);
   evidence.push(sample)
  });
 }
 console.log(evidence);
 fs.writeFileSync('../../../../../.local/rebuild40/SingleAA/cycles.json',JSON.stringify(evidence,null,2))
})().catch(e=>{console.error(e);process.exitCode=1});
