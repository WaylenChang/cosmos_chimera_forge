// Exercise the 828C comparison without writing reference preferences.
const withTab=require('../cdp.cjs'),assert=require('node:assert/strict');
const url='http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=project&preset=top&trail=1';
withTab(url,async({ev,wait,errors})=>{
 await wait('window.compare?.ready');
 await ev("S.play(false);true");
 const paths=await ev("S.views.map(v=>v.el.querySelector('a').getAttribute('href'))");
 assert.deepEqual(paths,['/oldA/sword_2h.glb','/B/sword_2h_r5.glb']);
 assert.deepEqual(await ev("[$('refMode').value,$('old').value,$('sync').value,S.views.length]"),['none','project','seconds',2]);
 assert(await ev("S.seek(.5);Math.abs(S.views[0].action.time-S.views[1].action.time)<1e-6"));
 assert(await ev("S.seek(1);S.views.every(v=>v.trace.visible&&v.trace.geometry.drawRange.count===v.trace.geometry.attributes.position.count)"));
 assert(await ev("$('sync').value='event';$('sync').onchange();S.seek(.54);S.views.every(v=>Math.abs(v.action.time-v.c.event.at)<1e-6)"));
 await ev("$('refMode').value='movie';$('refMode').onchange();true");await wait("refs.ready && refs.mode==='movie'",12000);
 console.log('Movie',await ev("refs.clip"));
 await ev("$('refMode').value='rig';$('refMode').onchange();true");await wait("refs.ready&&refs.mode==='rig'",12000);
 console.log('Rig',await ev("S.seek(.4);$('refInfo').textContent"));
 await ev("$('refMode').value='none';$('refMode').onchange();true");
 const cases=await ev(`(async()=>{
  let n=0;
  for(const [id,want] of Object.entries({coordination:[3,4],r3:[0,3],three:[0,2,3],sequence:[0,3,4],project:[0,5],grip:[4,5],hands:[0,4,5],r4:[0,4]})){
   $('old').value=id;await S.loadBanks();S.seek(.54);
   if(S.views.map(v=>v.c.revision||0).join()!==want.join())throw Error('revision '+id);
  }
  for(const row of S.banks.B.rows){
   $('weapon').value=row.stem;await S.loadBanks();
   for(const role in names){
    S.select(role);S.seek(.625);
    if(S.views[0].v!=='oldA'||S.views[1].v!=='B'||S.views[0].c.id!==S.views[1].c.id)throw Error(row.stem+' '+role);
    if(S.views.some(v=>!v.hips.matrixWorld.elements.every(Number.isFinite)))throw Error('nonfinite');
    if(!$('trail').hidden&&(row.stem!=='sword_2h'||role!=='attack'))throw Error('trail');
    if(S.views.some(v=>v.trace?.visible)&&$('trail').hidden)throw Error('stale trail');
    n++;
   }
  }
  $('weapon').value='sword_2h';await S.loadBanks();S.select('attack');$('old').value='priorB';await S.loadBanks();
  if(S.views.length!==3||!$('trail').hidden)throw Error('toggle');
  return n
 })()`);assert.equal(cases,240);console.log('PASS',cases,errors)
},[1140,780]).catch(e=>{console.error(e);process.exitCode=1});
