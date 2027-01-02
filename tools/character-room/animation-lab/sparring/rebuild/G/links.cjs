// Verify the links as published, all queue cuts and the actual mixed duel.
const fs=require('node:fs'),assert=require('node:assert/strict'),withTab=require('../../cdp.cjs');
const output='.local/rebuild40/poles/G/';
function checkWindows(){
 const v=S.views[1],clips=v.row.clips,meta=v.pack.parser.json.asset.extras;
 const keys=Object.keys(clips).filter(k=>clips[k].event.at),r={cuts:0,automaticFinish:0,spinPort:0};
 const role=k=>findRole('atk_whirlwind_'+k);
 for(const a of keys)for(const b of keys){
  const finish=clips[a].end==='spin',wind=clips[b].start==='spin';
  const entry=finish?role('finish'):a,exit=wind?role('start'):b;
  const link=meta.combinations[entry][exit],edge=clips[link].depart;
  function plan(t){
   S.role=a;flow.pending=[b];flow.resume=0;S.duration=clips[a].duration;S.cursor=t/120/S.duration;
   planFlow();
   if(flow.parts.some(p=>p.end<=p.start))throw Error('non-positive duration');
  }
  if(finish){
   plan(clips[a].frames-2);
   if(!flow.combo||flow.late)throw Error('phase port');
   if(wind){
    if(flow.parts.length!==1)throw Error('repeated loop');
    r.spinPort++;
   }else{
    if(!flow.parts.some(p=>p.id===link))throw Error('exit');
    r.automaticFinish++;
   }
   continue;
  }
  for(const t of [edge-1,edge]){
   plan(t);
   if(!flow.combo||flow.late||!flow.parts.some(p=>p.id===link))throw Error('early '+link);
  }
  plan(edge+1);
  if(flow.combo||!flow.late||flow.parts[0].id!==a||Math.abs(flow.parts[0].end-clips[a].duration)>1e-6)throw Error('late '+link);
  r.cuts++;
 }
 return r;
}
async function run(){
 const doc=fs.readFileSync(__dirname+'/README.md','utf8'),checks=[],windows={};
 for(const [url] of doc.matchAll(/http:\/\/127\.0\.0\.1:19831\/(?:compare)?\?[^)\s]+/g)){
  const p=new URL(url).searchParams,stem=p.get('weapon');
  await withTab(url,async({ev,wait})=>{
   if(p.has('opponent')){
    await wait('window.stage?.versions&&stage.ready&&stage.actors?.length===2',30000);
    const actors=await ev('stage.play(false);stage.actors.map(a=>[a.row.stem,a.row.revision])');
    assert.deepEqual(actors,[[stem,20],[p.get('opponent'),20]]);
    checks.push({url,actors});return;
   }
   await wait('window.compare?.ready',30000);
   await ev('play(false);true');
   if(p.has('film')||p.has('rig'))await wait('refs.ready',22000);
   const state=await ev("({role:S.views[1].c.route,film:refs.clip,rig:!!refs.rig?.input,revisions:S.views.map(v=>v.row.revision),queue:flow.pending.map(k=>S.views[1].row.clips[k].route)})");
   assert.deepEqual(state.revisions,[18,20]);assert.equal(state.role,p.get('role'));
   if(p.has('film'))assert.equal(state.film,p.get('film'));
   if(p.has('rig'))assert(state.rig);
   if(p.has('queue')){
    assert.deepEqual(state.queue,p.get('queue').split(','));
    windows[stem]=await ev('('+checkWindows.toString()+')()');
   }
   checks.push({url,state});
  });
 }
 const total=Object.values(windows).reduce((n,v)=>n+v.cuts+v.automaticFinish+v.spinPort,0);
 assert.equal(total,1407);
 console.log(checks.length,'links',windows);
 fs.writeFileSync(output+'links.json',JSON.stringify({checks,windows},null,2));
}
run().catch(e=>{console.error(e);process.exitCode=1});

