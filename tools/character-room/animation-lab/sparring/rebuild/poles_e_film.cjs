const studyF=process.argv.includes('--study-f');
// Review the same source frames and the actual GLB together on the original origin.
const withTab=require('../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const out='.local/rebuild40/poles/'+(studyF?'F':'E')+'/',base='http://127.0.0.1:19831/';
async function main(){
 const result={};
 for(const [stem,role,film] of [['spear_2h','atk_front',studyF?'refn53':'nio17'],['banner_2h','atk_dash','refn53'],['spear_2h','atk_sweep','nio18'],['banner_2h','atk_jump','nio19'],['staff_2h','atk_rise','soloStaff'],['scythe','atk_reap','refn65']]){
  const url=base+'compare?weapon='+stem+'&view='+(studyF?'sourceF':'sourceE')+'&role='+role+'&frame=0&film='+film+'&sync=event&rate=0.5';
  await withTab(url,async({ev,wait,send,delay})=>{
   await wait('window.compare?.ready&&refs.ready&&document.querySelector("video").readyState>=2',25000);
   const name=stem+'-'+role;
   const info=await ev(`(()=>{
    const c=S.views[1].c;
    const data=c.motion.video;
    const index=data?data.weight.findIndex(w=>w>=.95):c.event.tick;
    const tick=index>0?index:c.event.tick;
    S.seek(cursorAt(c,tick/120));draw();
    return {film:refs.clip,id:c.id,channel:data?.clip||null,tick,expected:data?.clock[tick],measured:!!refs.measured};
   })()`);
   assert.equal(info.film,film);
   await wait('!document.querySelector("video").seeking&&document.querySelector("video").readyState>=2',5000);
   info.actual=await ev('document.querySelector("video").currentTime');
   if(info.measured)assert(Math.abs(info.expected-info.actual)<.021);
   const img=await send('Page.captureScreenshot',{format:'jpeg',quality:88});
   fs.writeFileSync(out+(studyF?name+'-':'')+film+'-sync.jpg',Buffer.from(img.data,'base64'));
   console.log(name,info.actual,info.channel);
   result[name]={...info,url};
  },[1250,690]);
 }
 fs.writeFileSync(out+'synchronization.json',JSON.stringify(result,null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1});

