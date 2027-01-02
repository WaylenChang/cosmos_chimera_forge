const studyF=process.argv.includes('--study-f');
// Inspect real WebGL objects and the incoming and outgoing spell windows.
const fs=require('node:fs'),withTab=require('../cdp.cjs'),assert=require('node:assert/strict');
const out='.local/rebuild40/poles/'+(studyF?'F':'E')+'/',base='http://127.0.0.1:19831/';
const run=async()=>{
 const result={};
 for(const [stem,role,next] of [['staff_2h','atk_sweep','atk_whirlwind'],['scythe','atk_reap','atk_dash']]){
  await withTab(base+'compare?weapon='+stem+'&view='+(studyF?'linkF':'linkE')+'&frame=0&role='+role+'&queue='+next+'&repeat=0',async({ev,wait,send})=>{
   await wait('window.compare?.ready');
   const r=await ev(`(()=>{
    const [old,v]=S.views,fx=v.fx.mesh,g=fx.geometry;
    if(!old.fx)throw Error('lost comparison FX');
    const sample=()=>{
     if(!fx.visible)return 0;
     const n=g.drawRange.count;
     for(const a of Object.values(g.attributes)){
      if(n>a.count||!a.array.subarray(0,n*a.itemSize).every(Number.isFinite))throw Error('buffer');
     }
     return n;
    };
    let attacks=0,bridges=0,lit=0;
    for(const [id,c] of Object.entries(v.row.clips)){
     if(c.event.at){
      v.fx.update(id,c.event.at);
      if(!sample())throw Error(id+' lacks cast');
      attacks++;
      const a=g.attributes.position.array.slice(0,36);
      v.fx.update(id,0);if(sample())throw Error(id+' start');
      v.fx.update(id,c.duration);if(sample())throw Error(id+' end');
      v.fx.update(id,c.event.at);
      if(!a.every((s,i)=>s===g.attributes.position.array[i]))throw Error('seek drift');
     }else if(c.combo){
      bridges++;
      for(const t of [0,.05,c.duration/2,c.duration-.05,c.duration]){
       v.fx.update(id,t);
       if(sample())lit++;
      }
     }
    }
    const clip=flow.parts.find(o=>o.clip.combo);
    if(!clip)throw Error('queue');
    const frames=[];
    for(let i=0;i<clip.clip.frames;i++){
     S.seek((clip.start+i/120)/S.duration);
     sample();
     frames.push(v.action.time);
    }
    S.seek(v.c.event.at/S.duration);draw();
    return {attacks,bridges,lit,frames:frames.length,visible:!!sample()};
   })()`);
   assert(r.visible&&r.lit>0);
   const data=await send('Page.captureScreenshot',{format:'jpeg',quality:93});
   fs.writeFileSync(out+stem+'-cast.jpg',Buffer.from(data.data,'base64'));
   result[stem]=r;
  },[1280,760]);
  await withTab(base+'?weapon='+stem+'&opponent=axe_2h&version='+(studyF?'PF':'PE'),async({ev,wait})=>{
   await wait('window.stage?.versions&&stage.ready');
   const pair=await ev(`(()=>{
    stage.play(false);
    const [actor,other]=stage.actors;
    const role=Object.keys(actor.row.clips).find(k=>actor.row.clips[k].route==='${role}');
    actor.draw({role,t:actor.row.clips[role].event.at,x:0,w:1});
    return [actor.row.revision,other.row.revision,actor.root.getObjectByName('ElementArc')?.visible,!!other.root.getObjectByName('ElementArc')];
   })()`);
   assert.deepEqual(pair,[studyF?18:16,13,true,false]);result[stem].duel=pair;
  });
 }
 console.log(result);fs.writeFileSync(out+'elements.json',JSON.stringify(result,null,2));
};
run().catch(e=>{console.error(e);process.exitCode=1});

