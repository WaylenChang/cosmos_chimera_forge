// Run against a dedicated preview port. The playback tests never touch the source lab's storage.
const withTab=require('../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
async function exercise(){
 const result={};
 await withTab('http://127.0.0.1:19832/compare?weapon=bow_arc&role=follow',async({ev,wait,delay,errors,send,resize})=>{
  await wait('window.compare?.references?.ready && document.getElementById("refVideo").readyState>=2');
  await ev('compare.play(false);compare.seek(.42);true');
  await wait('!$("refVideo").seeking');
  const point=await ev('[refs.clip,refs.target,$("refVideo").currentTime]');
  assert.equal(point[0],'soloArc');assert(Math.abs(point[1]-point[2])<.002);
  result.frame=point;
  const mounted=await ev(`(async()=>{
   const tag=compare.banks.A.rows.find(r=>r.stem==='boomerang_throw').clips.attack.id;
    for(const k of ['choice/'+tag,tag+'/takeCatch'])localStorage.removeItem('cosmos.comparison.reference.v1/'+k);
    $('refMode').value='rig';$('refMode').onchange();let n=0,unique=new Set(),catalog=new Set();
   for(let i=0;i<40;i++){
    $('weapon').selectedIndex=i;await compare.loadBanks();
    for(const role of ['attack','follow','guard','block','parry','evade']){
     compare.select(role);
     for(let spin=0;spin<100&&!refs.ready;spin++)await new Promise(r=>setTimeout(r,10));
     if(!refs.ready||!refs.opts.size||!refs.opts.has($('refSelect').value))throw Error(role+' '+i);
     const c=compare.views[1].c,l=refs.rig.tracks;
     if(refs.action!==c.id||l.length!==c.donors.length||l.some((o,j)=>o.clip.name!==c.donors[j]))throw Error('wrong donor '+c.id);
     catalog.add($('refSelect').value);
     for(const v of [.1,.45,.84]){compare.seek(v);unique.add(refs.rig.action.getClip().name)}
     n++;
    }
   }
   return [n,unique.size,catalog.size]
  })()`);
  result.mounted=mounted;assert.equal(mounted[0],240);
  await ev(`(async()=>{
    $('weapon').value='boomerang_throw';await compare.loadBanks();compare.select('attack');
    $('refMode').value='movie';$('refMode').onchange();return true;
  })()`);
  await wait('refs.ready && !$("refWait").hidden===false');
  assert.equal(await ev('refs.clip'),'takeBoom');
  const saved=await ev(`(async()=>{
   const before=[refs.action,refs.clip];
   $('refSelect').value='takeCatch';$('refSelect').onchange();
   return before;
  })()`);
  await wait('refs.ready&&refs.clip==="takeCatch"');
  const cuts=await ev(`(()=>{
    const pin=(x,id)=>{$('refScrub').value=x;$('refScrub').oninput();$(id).click()};
    pin(.2,'refIn');pin(1.75,'refOut');pin(.64,'refAnchor');
    return [refs.span,refs.anchor,compare.cursor,refs.target];
  })()`);
  assert.deepEqual(cuts,[[.2,1.75],.64,.54,.64]);
  await send('Page.reload',{ignoreCache:true});await delay(400);
  await wait('window.compare?.ready');
  await ev(`(async()=>{compare.play(false);$('weapon').value='boomerang_throw';await compare.loadBanks();compare.select('attack');return true})()`);
  await wait('refs.ready && !$("refWait").hidden===false');
  result.reloaded=await ev('[refs.clip,refs.span,refs.anchor]');
  assert.deepEqual(result.reloaded,['takeCatch',[.2,1.75],.64]);
  await ev(`$('refReset').click();$('refSelect').value='takeBoom';$('refSelect').onchange();compare.play(true);true`);
  await wait('refs.ready&&$("refVideo").readyState>=2&&refs.clip==="takeBoom"');
  await delay(470);
  result.running=await ev('[refs.target,$("refVideo").currentTime,$("refVideo").paused]');
  assert(Math.abs(result.running[0]-result.running[1])<.14&&!result.running[2]);
  await ev(`compare.play(false);$('refMode').value='none';$('refMode').onchange();true`);
  assert(await ev('$("refPanel").hidden&&$("refVideo").paused'));
  assert(!errors.length);
  // Clear only this disposable comparison test on the preview origin.
  await ev(`for(const k of ['choice/'+refs.action,refs.action+'/takeCatch'])localStorage.removeItem('cosmos.comparison.reference.v1/'+k);true`);
 },[1390,810]);
 fs.writeFileSync('.local/rebuild40/film-test.json',JSON.stringify(result));console.log(result);
}
exercise().catch(e=>{console.error(e);process.exitCode=1});

