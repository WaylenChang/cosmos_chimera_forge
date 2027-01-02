// Input playback on the existing lab browser only.
const withTab=require('../../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const out='.local/rebuild40/poles/G/',base='http://127.0.0.1:19831/';
const mode=process.argv[2]||'draftG',expected=mode==='draftG'?19:20;
async function main(){
 const checks={};
 for(const [stem,role] of [['spear_2h','atk_front'],['staff_2h','atk_whirlwind'],['scythe','atk_reap'],['banner_2h','atk_dash']]){
  const url=base+'compare?weapon='+stem+'&view='+mode+'&role='+role+'&frame=0&rig=1&rate=1';
  await withTab(url,async({ev,wait,send,delay})=>{
   await wait('window.compare?.ready&&refs.ready&&!!refs.rig?.input',25000);
   const r=await ev(`(()=>{
    const v=S.views[1],clips=v.row.clips,role=S.role;
    const ids=[];
    for(const [key,c] of Object.entries(clips)){
     if(c.transition)continue;
     S.select(key);if(!refs.rig?.input)throw Error('no skeleton '+key);
     for(const t of [0,.25,.54,.81,1]){
      S.seek(t);if(!v.hips.matrixWorld.elements.every(Number.isFinite))throw Error('pose '+key);
     }
     ids.push(c.id);
    }
    S.select(role);$('rate').value='1×';$('rate').onchange();go(0);play(true);
    return {revision:v.row.revision,route:v.c.route,ids,seconds:S.duration};
   })()`);
   assert.equal(r.revision,expected);assert.equal(r.route,role);
   await delay(1000*r.seconds+280);
   await ev("play(false);$('jump').click();zoom=.78;draw();true");
   for(const pose of ['strike','return','grip']){
    await ev(pose==='grip'?"$('track').value='hilt';$('track').onchange();$('jump').click();draw();true":pose==='return'?'yaw=-.47;S.seek(.73);draw();true':'draw();true');
    const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:89});
    fs.writeFileSync(out+mode+'-'+stem+'-'+pose+'.jpg',Buffer.from(shot.data,'base64'));
   }
   const digest=require('node:crypto').createHash('sha256').update(fs.readFileSync('.local/rebuild40/B/'+stem+'_p'+(expected===19?'O':'G')+'.glb')).digest('hex');checks[stem]={...r,url,digest};
   console.log(stem,role,r.revision,r.ids.length);
  },[1380,752]);
 }
 fs.writeFileSync(out+mode+'.json',JSON.stringify(checks,null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1});
