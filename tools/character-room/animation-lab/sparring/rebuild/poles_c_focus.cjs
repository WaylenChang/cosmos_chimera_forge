// Focused frame and timing checks in the existing review browser.
const fs=require('node:fs'),assert=require('node:assert/strict'),withTab=require('../cdp.cjs');
const out='.local/rebuild40/poles/C/';
const checks=[
 ['scythe','adv_roll_right','', [53,77,110,133]],
 ['scythe','atk_roll_left','',[69,118,150]],
 ['axe_2h','atk_whirlwind_finish','',[122,142,166,197]],
 ['axe_hammer_2h','adv_roll_right','',[81,121]],
 ['axe_2h','atk_dash','atk_jump',[29,43,44]],
 ['staff_2h','atk_whirlwind','atk_rise',[22,33,42]],
 ['banner_2h','atk_jump','atk_rise',[24,40,42]],
 ['scythe','atk_roll_backward','atk_whirlwind',[2,28,43]],
 ['axe_2h','atk_roll_right','atk_sweep_r',[26,44,56]],
 ['staff_2h','atk_jump_left','atk_sweep',[20,32,39]],
 ['banner_2h','atk_sweep_r','atk_sweep_r',[31,38]],
 ['spear_2h','atk_roll_left','atk_rise',[21,32]]
];
async function main(){
 const result=[];
 for(const [stem,role,queue,frames] of checks){
  const view=queue?'polish':'refine',url='http://127.0.0.1:19831/compare?weapon='+stem+'&view='+view+'&role='+role+'&frame=0&repeat=0'+(queue?'&queue='+queue:'');
  await withTab(url,async({ev,wait,send})=>{
   await wait('window.compare?.ready',30000);
   const meta=await ev('[S.views.map(o=>o.row.revision),S.views[1].c.route,flow.parts.find(p=>p.clip.combo)?.start||0,$("back").href]');
   assert.deepEqual(meta[0],queue?[12,13]:[11,12,13]);
   assert.equal(meta[1],role);
   if(queue)assert(meta[2]>0);
   assert(meta[3].includes('version=PC'));
   for(const [i,frame] of frames.entries()){
    const at=frame+Math.round(120*meta[2]);
    const times=await ev("go("+at+");$('track').value='"+(i===frames.length-1?'hilt':'hips')+"';$('track').onchange();yaw="+(i%2===0?1.4:.27)+";zoom="+(i===frames.length-1?.78:.68)+";draw();S.views.map(v=>v.action.time)");
    assert(Math.max(...times)-Math.min(...times)<.000002);
    const data=await send('Page.captureScreenshot',{format:'jpeg',quality:89});
    const name=stem+'-'+role+'-'+at+'.jpg';
    fs.writeFileSync(out+name,Buffer.from(data.data,'base64'));
    result.push({url,at,name,times});
   }
   console.log(stem,role,meta);
  },[1300,745]);
 }
 fs.writeFileSync(out+'focus.json',JSON.stringify(result,null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1});

