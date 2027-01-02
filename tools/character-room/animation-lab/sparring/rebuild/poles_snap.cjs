const fs=require('node:fs'),withTab=require('../cdp.cjs');
const view=process.argv[2]||'proto';
const out='.local/rebuild40/poles/';
const run=async()=>{
 for(const [stem,k,t] of [['axe_hammer_2h','atk_front',136],['spear_2h','atk_dash',128],['scythe','atk_reap',60],['axe_2h','atk_sweep_r',140],['banner_2h','def_guard',12],['staff_2h','atk_jump_right',163]]){
  await withTab('http://127.0.0.1:19831/compare?weapon='+stem+'&view='+view+'&role='+k+'&frame='+t+'&trail=1',async({ev,wait,send})=>{
   await wait('window.compare?.ready',30000);
   console.log(stem,await ev('[S.ready,S.role,$("alert").textContent,S.views.map(v=>v.action?.time)]'));
   await ev('draw()');
   const data=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
   fs.writeFileSync(out+view+'-'+stem+'.jpg',Buffer.from(data.data,'base64'));
  },[1140,730]);
 }
};
run().catch(e=>{console.error(e);process.exitCode=1});
