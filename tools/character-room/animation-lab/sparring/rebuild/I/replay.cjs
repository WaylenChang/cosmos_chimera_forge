// Check deep links through the existing project Chrome, never writing review selections.
const withTab=require('../../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const base='http://127.0.0.1:19831/',out='.local/rebuild40/poles/I/';
const q=[
 ['spear_2h','atk_front','atk_sweep_l,atk_sweep_r,atk_dash'],
 ['spear_2h','atk_sweep_r','atk_roll_backward'],
 ['banner_2h','atk_dash','atk_front,atk_whirlwind_start,atk_whirlwind_loop'],
 ['axe_2h','atk_front','atk_sweep_r,atk_rise'],
 ['axe_hammer_2h','atk_front','atk_sweep_r,atk_rise'],
 ['sword_2h','atk_front','atk_sweep_r,atk_rise'],
 ...['staff_2h','scythe'].flatMap(s=>[[s,'atk_whirlwind_start','atk_whirlwind_loop,atk_whirlwind_loop'],[s,'atk_whirlwind_start','atk_whirlwind_loop,atk_whirlwind_finish,atk_dash']])
];
const sources=[['spear_2h','atk_front','refn53'],['banner_2h','atk_dash','refn53'],['staff_2h','atk_sweep','takeSweep'],['scythe','atk_reap','refn65']];
async function run(){
 const checked=[];
 for(const [stem,role,list] of q.concat(sources)){
  const film=!list.startsWith('atk_');
  const url=base+'compare?view='+(film?'sourceI':'linkI')+'&weapon='+stem+'&role='+role+(film?'&film='+list+'&sync=event&rate=0.5':'&queue='+list+'&repeat=0');
  await withTab(url,async({wait,ev})=>{
   await wait('window.compare?.ready'+(film?"&&refs.ready&&$('refVideo').readyState>=2":''),30000);
   const c=await ev("play(false);({role:S.views[1].c.route,queue:S.flow?flow.pending.map(k=>S.views[1].row.clips[k].route):[],v:S.views.map(v=>v.row.revision),clip:refs.clip,combo:S.flow&&flow.combo})");
   assert.equal(c.role,role);assert.deepEqual(c.v,[film?18:21,22]);
   if(film)assert.equal(c.clip,list);else assert.deepEqual(c.queue,list.split(','));
   checked.push({url,c});
  });
 }
 const url=base+'?weapon=staff_2h&opponent=scythe&version=PI';
 await withTab(url,async({wait,ev})=>{
  await wait('window.stage?.versions&&stage.actors?.length===2',30000);
  const c=await ev('stage.actors.map(a=>[a.row.stem,a.row.revision])');
  assert.deepEqual(c,[['staff_2h',22],['scythe',22]]);
  checked.push({url,c});
 });
 fs.writeFileSync(out+'replay-links.json',JSON.stringify(checked,null,2));console.log(checked.length,'links');
}
run().catch(e=>{console.error(e);process.exitCode=1});

