// Continuous 1x entry and ordinary release, including a queue into the full series.
const withTab=require('../../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const base='http://127.0.0.1:19831/compare?view=linkJ&repeat=0&rate=1&frame=0&weapon=';
const out='.local/rebuild40/poles/J/';
async function run(){
 const records=[];
 for(const stem of ['staff_2h','scythe']){
  for(const [role,queue] of [['atk_whirlwind_start','atk_whirlwind_loop,atk_whirlwind_loop'],[stem==='staff_2h'?'atk_sweep':'atk_reap','atk_whirlwind,atk_dash']]){
   const url=base+stem+'&role='+role+'&queue='+queue;
   await withTab(url,async({ev,wait,send})=>{
    await wait('window.compare?.ready',30000);
    await ev(`(()=>{
     const seen=window.checkLive={phases:[],beats:[],ticks:0,gaps:[],reversals:0};
     const v=S.views[1],parts=flow.parts;let last=null,lastTime=performance.now();
     play(true);
     function observe(now){
      const t=v.action.time*120,clip=v.row.clips[v.bound],k=clip.route;
      if(last?.key!==k)seen.phases.push(k);
      else if(t<last.t-.01&&k!=='atk_whirlwind_loop')seen.reversals++;
      if(k==='atk_whirlwind')for(const b of clip.beats)if(t>=b&&(!last||last.key!==k||last.t<b))seen.beats.push(b);
      if(!toolOf(v).matrixWorld.elements.every(Number.isFinite))throw Error('nonfinite prop');
      if(seen.ticks>0)seen.gaps.push(now-lastTime);
      last={t,key:k};lastTime=now;seen.ticks++;
      if(S.playing)requestAnimationFrame(observe);else seen.finished=true;
     }
     requestAnimationFrame(observe);return true;
    })()`);
    await wait("window.checkLive.finished",30000);
    const r=await ev("({...checkLive,turn:flow.turn,stop:S.cursor,repeat:$('repeat').classList.contains('on'),remaining:flow.pending.length})");
    assert(r.stop===1&&!r.repeat&&!r.remaining&&r.turn===2&&!r.reversals);
    if(role==='atk_whirlwind_start')assert.equal(r.phases.at(-1),'atk_whirlwind_finish');
    else{assert.equal(r.phases.at(-1),'atk_dash');assert.equal(r.beats.length,9)}
    const ms=r.gaps.reduce((x,y)=>x+y,0),gap=Math.max(...r.gaps);
    console.log(stem,role,r.ticks,(1000*r.gaps.length/ms).toFixed(1),'Hz, worst ms',gap.toFixed(1),r.phases,r.beats);
    records.push({url,...r});
   },[1280,720]);
  }
 }
 fs.writeFileSync(out+'continuous.json',JSON.stringify(records,null,2));
}
run().catch(e=>{console.error(e);process.exitCode=1});
