// Check original and earlier siblings in the existing test profile.
const withTab=require('../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const out='.local/rebuild40/poles/F/',base='http://127.0.0.1:19831/compare?';
const cases=[
 ['spear_2h','atk_front',[28,51,75]],
 ['banner_2h','adv_roll',[48,55,63]],
 ['scythe','atk_reap',[42,68,86]],
 ['staff_2h','atk_whirlwind_start',[36,61,109,154,185]],
];
async function main(){
 const result={};
 for(const [stem,role,frames] of cases){
  for(const [view,rev] of [['originalF',0],['beforeF',13]]){
   await withTab(base+'weapon='+stem+'&view='+view+'&role='+role+'&frame=0',async({ev,wait,send})=>{
    await wait('window.compare?.ready',30000);
    const pair=await ev('S.views.map(v=>v.row.revision)');
    assert.deepEqual(pair,[rev,18]);
    const count=await ev(`(()=>{
     const v=S.views[1],old=S.views[0];let seen=0;
     for(const [key,c] of Object.entries(v.row.clips)){
      if(c.transition)continue;
      S.select(key);S.seek(.46);
      if(c.id!==old.c.id||!S.views.every(a=>a.hips.matrixWorld.elements.every(Number.isFinite)))throw Error(c.id+' missing equivalent '+old.c.id);
      seen++;
     }
     S.select(findRole('${role}'));zoom=.79;return seen;
    })()`);
    result[view+'-'+stem]=count;
    if(rev===0)for(const tick of frames){
     const key=await ev(`(()=>{const v=S.views[1]; S.seek(cursorAt(v.c,${tick}/120));draw();return v.c.route})()`);
     assert.equal(key,role);
     const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:91,clip:{x:595,y:141,width:579,height:374,scale:1}});
     fs.writeFileSync(out+'motion-'+stem+'-'+tick+'.jpg',Buffer.from(shot.data,'base64'));
    }
   },[1180,690]);
  }
 }
 console.log(result);
 assert.equal(Object.values(result).reduce((a,b)=>a+b,0),310);
 fs.writeFileSync(out+'earlier.json',JSON.stringify(result,null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1});