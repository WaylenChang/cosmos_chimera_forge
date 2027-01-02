const {plan}=require('./exchange.js');
const fs=require('node:fs'),assert=require('node:assert/strict'),withTab=require('../cdp.cjs');
const out='.local/rebuild40/';
async function test(){
 const report={};
 for(const key of ['A','B']){
  const bank=JSON.parse(fs.readFileSync(out+key+'/manifest.json'));
  const counts={};let n=0;
  for(const a of bank.rows)for(const b of bank.rows)for(const mode of ['mixed','open','steady','roll','counter']){
   const s=plan(a,b,mode,0,0);
   const result=s.turns.map(v=>v.outcome).join('/');
   counts[mode]??={};counts[mode][result]=(counts[mode][result]||0)+1;
   assert.equal(s.turns.length,2);
   assert(s.duration>0&&s.moves[0][1].start>s.moves[0][0].start);
   for(const turn of s.turns){
    const sample=s.tick(turn.wall);
    assert(Number.isFinite(sample.left.root+sample.right.root));
    s.tick(s.duration);
    assert.deepEqual(s.tick(turn.wall),sample);
   }
   n++;
  }
  assert.equal(n,8000);console.log(key,n,counts);report[key]={n,counts};
 }
 await withTab('http://127.0.0.1:19831/compare',async({ev,wait,errors,resize,delay,send})=>{
  await wait('window.compare?.ready',20000);
  await ev('compare.play(false);true');
  let cases=0;
  for(let i=0;i<40;i++){
   const result=await ev(`(async()=>{
     $('weapon').selectedIndex=${i};await compare.loadBanks();let n=0;
     for(const btn of $('family').children){
       btn.click();compare.seek(.54);
       for(const v of compare.views){
         if(v.row.stem!==$('weapon').value||v.action.getClip().name!==btn.dataset.act||!v.hips.matrixWorld.elements.every(Number.isFinite))throw Error('state');
         if(!v.el.querySelector('a').href.includes('/'+v.v+'/'))throw Error('href');
       }
       n++;
     }
     return n;
   })()`);
   cases+=result;if((i+1)%10===0)console.log('3-way',cases);
  }
  assert.equal(cases,240);report.comparisons=cases;
  const state=await ev(`(async()=>{
   $('old').value='oldA';await compare.loadBanks();$('preset').value='side';$('preset').onchange();
   $('track').value='base';$('track').onchange();$('sync').value='seconds';$('sync').onchange();$('bones').click();$('next').click();
   return [S.views.map(v=>v.v),S.views.every(v=>v.bones.visible),S.cursor];
  })()`);
  assert.deepEqual(state[0],['oldA','A','B']);assert(state[1]&&state[2]>0);
  await resize(390,844);await delay(240);
  report.mobile=await ev('[innerWidth,document.body.scrollWidth,document.body.scrollHeight]');
  assert.equal(errors.length,0);
 },[1210,810]);
 await withTab('http://127.0.0.1:19831/?weapon=sword_2h&version=B',async({ev,wait,errors,delay})=>{
  await wait('window.stage?.versions',20000);
  await ev('stage.play(false);true');
  for(const v of ['oldA','oldB','A','B']){
   const id=await ev(`(async()=>{$('ver').value='${v}';await stage.load();stage.seek(stage.sim.turns[0].wall);return stage.actors.map(a=>a.url)})()`);
   assert(id.every(s=>s.startsWith('/'+v+'/')));
  }
  const cases=await ev(`(async()=>{
   $('policy').value='manual';configure();
   const data=[];
   for(const [role,lead] of [['block',.4],['parry',.46],['evade',.51]]){
    configure();seek(state.sim.turns[0].wall-lead);defend(role);data.push(state.sim.turns[0].outcome);
    seek(state.total);$('reset').click();if(state.time!==0||inputs.length)throw Error('stale input');
   }
   $('gap').value='1.2';$('policy').value='open';configure();data.push(state.sim.turns[0].outcome);
   $('gap').value='0';$('policy').value='mixed';configure();$('swap').click();
   return data;
  })()`);
  await wait("window.stage?.ready");
  assert.deepEqual(cases,['block','parry','evade','miss']);report.manual=cases;
  assert.equal(errors.length,0);
 });
 fs.writeFileSync(out+'exchange.json',JSON.stringify(report,null,2));
 console.log('Done',report.comparisons,report.manual,report.mobile);
}
test().catch(e=>{console.error(e);process.exitCode=1});
