// Public IDs, action switching, repeat and comparison playback on the existing lab browser.
const withTab=require('../cdp.cjs'),assert=require('node:assert/strict'),fs=require('node:fs');
const base='http://127.0.0.1:19831/',out='.local/rebuild40/greatsword/';
const expected=JSON.parse(fs.readFileSync('Art/_incoming/motion828/828c/check-1798440722676/catalog.json')).combo.filter(k=>k.includes('_sword_2h_')).sort();
async function verify(){
 const result={};
 await withTab(base+'compare?weapon=sword_2h&view=library&role=atk_jump&frame=165',async({ev,wait,errors,send})=>{
  await wait('window.compare?.ready',20000);
  assert.equal(await ev('S.views[1].c.route'),'atk_jump');
  const rows=await ev(`(()=>{
   const out=[];
   for(const opt of $('catalog6').options){
    $('catalog6').value=opt.value;$('catalog6').onchange();
    const [a,b]=S.views;
    if(a.c.id!==b.c.id||a.pack.animations.length!==40||b.pack.animations.length!==40)throw Error('missing '+opt.value);
    for(const z of [0,.25,.55,.78,1,0]){
     S.seek(z);
     for(const v of S.views)for(const bone of ['LeftHand','RightHand','LeftFoot','RightFoot','Tool54_Kit499sword']){
      if(!v.root.getObjectByName(bone).matrixWorld.elements.every(Number.isFinite))throw Error(opt.value);
     }
    }
    if(b.c.event.at){
     $('jump').click();
     if(+$('frameNo').value!==b.c.event.tick)throw Error('strike '+opt.value);
    }
    out.push(b.c.id);
   }
   S.select('guard');$('track').value='hilt';$('track').onchange();S.seek(.5);
   return out;
  })()`);
  assert.deepEqual(rows.sort(),expected);
  result.ids=rows;
  async function snap(n){fs.writeFileSync(out+n+'.jpg',Buffer.from((await send('Page.captureScreenshot',{format:'jpeg',quality:90})).data,'base64'))}
  await snap('R6-defense');
  await ev("$('track').value='hips';$('track').onchange();S.select('chr_atk_sword_2h_jump');$('jump').click();true");
  await snap('R6-jump');
  await ev("S.select('attack');$('jump').click();$('next').click();true");
  assert.equal(await ev("+$('frameNo').value"),141);
  assert.deepEqual(errors,[]);
 },[1280,760]);
 await withTab(base+'?weapon=sword_2h&version=R6',async({ev,wait,errors})=>{
  await wait('window.stage?.versions',20000);
  result.fight=await ev(`(()=>{
   stage.play(false);
   const a=stage.actors[0],ar=a.row;
   if(ar.revision!==6)throw Error('R6 missing');
   const b=stage.banks.R6.rows.find(r=>r.stem===ar.stem);
   const policies={};
   for(const policy of ['steady','open','counter','roll','mixed']){
    const sim=plan(ar,b,policy,0,0);
    policies[policy]=sim.turns.map(t=>t.outcome);
    for(let i=0;i<=160;i++){
     a.draw(sim.tick(sim.duration*i/160).left);
     if(!a.root.getObjectByName('LeftHand').matrixWorld.elements.every(Number.isFinite))throw Error('pose');
    }
   }
   return {policies,url:a.url,sha:ar.sha256};
  })()`);
  assert.deepEqual(errors,[]);
  assert.deepEqual(result.fight.policies.mixed,['block','evade']);
  assert.deepEqual(['steady','open','counter','roll'].map(k=>result.fight.policies[k][0]),['block','hit','parry','evade']);
  const hash=require('node:crypto').createHash('sha256').update(fs.readFileSync('.local/rebuild40/B/sword_2h_r6.glb')).digest('hex');
  assert.equal(result.fight.sha,hash);
 });
 fs.writeFileSync(out+'r6-player.json',JSON.stringify(result,null,1));
 console.log(result.ids.length,result.fight);
}
verify().catch(e=>{console.error(e);process.exitCode=1});
