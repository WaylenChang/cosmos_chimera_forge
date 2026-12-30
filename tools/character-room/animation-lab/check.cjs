// Read the mounted choices from the running 828C laboratory, not a stale clip list.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const context=vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(__dirname,'matches.js'),'utf8'),context);
const library=require('./sources.json');
const rows=JSON.parse(fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,''));
const all=new Set(), ids=new Set();
let min=Infinity,attacks=0,minValid=Infinity;
for(const row of rows.filter(row=>row.mounted)){
 assert(!ids.has(row.id));ids.add(row.id);
 if(row.id.startsWith('chr_atk_'))attacks++;
 const {refs}=context.motionReferences(row);
 let valid=0;
 for(const k of refs.keys()){
  assert(k in library,k);
  if(library[k][3]>0)valid++;
  all.add(k);
 }
 assert(valid>=3,row.id);
 min=Math.min(min,refs.size);minValid=Math.min(minValid,valid);
}
assert(attacks>0);
for(const [key,entry] of Object.entries(library)){
 const meta=entry[6];
 const action=meta?.reviewAction||meta?.partialAction;
 if(action){
  assert(ids.has(action)&&!(meta.reviewAction&&meta.partialAction),key);
  const [start,end]=meta.reviewRange;
  assert(start>=0&&end-start>=.1&&end<=entry[4]+.001,key);
  const dir=path.dirname(process.argv[2]);
  const pose=JSON.parse(fs.readFileSync(path.join(dir,key+'.json'),'utf8'));
  assert.equal(require('node:crypto').createHash('sha256').update(fs.readFileSync(path.join(dir,key+'.mp4'))).digest('hex'),pose.sha256,key);
  assert(Math.abs(pose.duration-entry[4])<.01,key);
  if(meta.axisLabel){
   const depth=pose.pose3d.layers.A;
   assert.equal(depth.length,pose.frames.length,key);
   assert(meta.videoOnly||depth.some(Boolean),key);
   assert.equal(meta.coverage,Math.round(100*pose.valid/pose.frames.length),key);
   const hands=Object.values(pose.autoDetailsV1).flatMap(x=>x.fingers||[]);
   assert(hands.length>0,key);
   for(const [wrist,points] of hands){
    assert([5,6].includes(wrist)&&points.length===21,key);
    assert(points.every(p=>p.length===2&&p.every(v=>v>=0&&v<=1)),key);
   }
   for(const [i,part] of Object.entries(pose.details)){
    assert(pose.frames[i]&&part.blades.every(axis=>axis.flat().length===4&&axis.flat().every(n=>n>=0&&n<=1)),key);
   }
  }
  all.add(key);
 }
 assert(all.has(key),key);
 if(entry[6]?.window){
  const {window:[a,b],hits:[n,total]}=entry[6];
  assert(a>=0&&b<=entry[4]&&a<b&&n>=0&&n<=total&&total>0,key);
 }
}
for(const row of rows.filter(r=>r.id.startsWith('chr_atk_dual_flurry'))){
 const list=[...context.motionReferences(row).refs.keys()];
 assert(list.indexOf('nio42')===0&&list.indexOf('m59_6')>5,row.id);
 const [n,total]=library[list[0]][6].hits;
 assert(n/total>=.8);
}
console.log({total:ids.size,attacks,min,minValid,used:all.size,unused:Object.keys(library).filter(k=>!all.has(k))});
const cache=path.dirname(process.argv[2]);
const player=fs.readFileSync(path.join(__dirname,'animation-lab.js'),'utf8');
const start=player.indexOf(' function suggest('),end=player.indexOf(' function syncRange()',start);
assert(start>0&&end>start);
const suggest=vm.runInContext('((selected,active,video,data,meta)=>{'+player.slice(start,end)+';return suggest(data,meta)})',context);
const poses=new Map();
let reviewed=0;
for(const row of rows.filter(r=>r.mounted)){
 for(const key of context.motionReferences(row).refs.keys()){
  if(!poses.has(key))poses.set(key,JSON.parse(fs.readFileSync(path.join(cache,key+'.json'),'utf8')));
  const data=poses.get(key);
  const choices=suggest(row,{key},data,data,library[key][6]);
  assert(choices.length>0);
  for(const {a,b} of choices)assert(a>=0&&b-a>=.09999&&b<=data.duration,key+' '+row.id);
  reviewed++;
 }
}
console.log({actionVideoPairs:reviewed,sources:poses.size});
for(const [key,pose] of poses){
 const trial=pose.trial;
 assert.equal(trial?.model,library[key][6]?.trial,key);
 if(!trial)continue;
 assert.deepEqual(trial.frames.map(f=>f[0]),pose.frames.map(f=>f[0]),key);
 assert.equal(trial.valid,trial.frames.filter(([,p])=>p.filter(v=>v[2]>=.45).length>=8).length,key);
 for(const [idx,row] of Object.entries(trial.details)){
  for(const [wrist,hand] of row.fingers){
   assert(trial.frames[idx][1][wrist][2]>=.45);
   assert.equal(hand.length,21);
   assert(hand.flat().every(n=>n>=0&&n<=1));
  }
 }
 for(const [idx,row] of Object.entries(trial.equipment||{})){
  assert(trial.frames[idx]);
  const axes=[...(row.blades||[]),...(row.shield?[row.shield]:[])];
  for(const axis of axes)assert(axis.flat().length===4&&axis.flat().every(n=>n>=0&&n<=1));
 }
}
const strict=process.argv.includes('--all-methods');
let ready=0;
for(const [key,pose] of poses){
 if(!pose.trial)continue;
 if(!pose.comparison&&!strict)continue;
 assert(pose.comparison,key);
 ready++;
 const {layers,labels,stats,marks}=pose.comparison;
 assert.deepEqual(Object.keys(labels),[...'ABCDEF']);
 assert.deepEqual(Object.keys(layers),[...'CDEF']);
 const marked=Object.values(marks).flat(2).length;
 for(const [code,layer] of Object.entries({A:pose,B:pose.trial,...layers})){
  const msg=key+' '+code;
  assert.deepEqual(layer.frames.map(f=>f[0]),pose.frames.map(f=>f[0]),msg);
  const readable=layer.frames.filter(([,points])=>points.filter(p=>p[2]>=.45).length>=8).length;
  assert.deepEqual(stats[code].whole,[readable,pose.frames.length],msg);
  assert.equal(stats[code].marks[1],marked,msg);
  assert.equal(layer.valid,readable,msg);
  assert(stats[code].inspect.every(i=>i>0&&i<layer.frames.length-1),msg);
  for(const [idx,row] of Object.entries(layer.details||{})){
   for(const [wrist,hand] of row.fingers||[]){
    assert(layer.frames[idx][1][wrist][2]>=.45,msg);
    assert.equal(hand.length,21,msg);
    assert(hand.flat().every(v=>v>=0&&v<=1),msg);
   }
  }
  if(!layers[code])continue;
  for(const [i,[t,points]] of layer.frames.entries()){
   assert.equal(points.length,15,msg);
   assert(points.flat().every(Number.isFinite),msg);
   points.forEach(([x,y,p],j)=>{
    if(p>=.45)assert(x>=0&&x<=1&&y>=0&&y<=1,msg);
    if(code==='F'){
     const old=layers.E.frames[i][1][j];
     if(layer.repairs[i]?.includes(j)){
      assert(old[2]===0&&p===1,msg);
     }else assert.deepEqual([x,y,p],old,msg);
    }
   });
  }
 }
}
if(strict)assert.equal(ready,9);
console.log({sixMethodClips:ready});
if(strict){
 const report=JSON.parse(fs.readFileSync(path.join(cache,'comparison-report.json'),'utf8'));
 assert.equal(Object.keys(report.clips).length,ready);
 assert.deepEqual(report.excluded,['m59_11']);
 for(const [key,stats] of Object.entries(report.clips)){
  const pose=poses.get(key);
  assert.deepEqual(stats,pose.comparison.stats,key);
  const window=library[key][6].window||[0,pose.duration];
  assert.deepEqual(pose.comparison.window,window,key);
  for(const [code,track] of Object.entries({A:pose,B:pose.trial,...pose.comparison.layers})){
   const phase=track.frames.filter(([ms])=>ms>=window[0]*1000&&ms<window[1]*1000);
   const hits=phase.filter(([,joints])=>joints.filter(p=>p[2]>=.45).length>=8).length;
   assert.deepEqual(stats[code].phase,[hits,phase.length],key+' '+code);
  }
 }
 const distinct=Object.keys(report.clips).filter(k=>!report.excluded.includes(k));
 for(const code of 'ABCDEF'){
  for(const metric of ['whole','marks','grip','jumps']){
   const totals=[0,1].map(i=>distinct.reduce((n,k)=>n+report.clips[k][code][metric][i],0));
   assert.deepEqual(totals,report.summary[code][metric],metric+' '+code);
  }
 }
 console.log({distinctClips:distinct.length,reportVerified:true});
}
if(process.argv.includes('--3d')){
 const parent=[0,0,1,2,0,4,5,0,7,8,9,8,11,12,8,14,15];
 let layers=0,full=0,bridged=0,samples=0;
 for(const [key,data] of poses){
  const pose=data.pose3d;
  assert.equal(pose.model,'MotionBERT-Lite',key);
  const sources={A:data};
  if(data.trial)Object.assign(sources,{B:data.trial},data.comparison.layers);
  if(data.sceneFrames)sources.scene={frames:data.sceneFrames};
  assert.deepEqual(Object.keys(pose.layers),Object.keys(sources));
  const first=data.trial?'B':'A';
  assert(pose.layers[first].some(Boolean),key);
  for(const [method,points] of Object.entries(pose.layers)){
   const msg=key+' '+method;
   const frames=sources[method].frames;
   layers++;
   assert.equal(points.length,frames.length,msg);
   let lengths=null;
   const enough=frames.map(([,p])=>{
    const visible=p.slice(0,13).map(([x,y,c])=>c>=.45&&x>=0&&y>=0&&x<=1&&y<=1);
    return visible.filter(Boolean).length>=8&&(visible[1]||visible[2])&&(visible[7]||visible[8]);
   });
   if(method===first)samples+=points.length;
   for(const [i,p] of points.entries()){
    assert.equal(p?.[0]===1,!!enough[i],msg+' '+i);
    if(!p)continue;
    const [ok,mask,v]=p;
    assert(mask>=0&&mask<1<<17&&Number.isInteger(mask),msg);
    if(!ok){
     assert(enough.slice(Math.max(0,i-2),i).some(Boolean)&&enough.slice(i+1,i+3).some(Boolean),msg);
    }
    if(method===first){if(ok)full++;else bridged++}
    assert.equal(v.length,51,msg);
    assert(v.every(Number.isFinite),msg);
    assert(v.slice(0,3).every(x=>x===0),msg);
    assert(v.some((x,j)=>j%3===2&&Math.abs(x)>.001),msg);
    const d=parent.map((a,b)=>Math.hypot(...[0,1,2].map(k=>v[3*a+k]-v[3*b+k])));
    if(lengths)assert(d.every((x,j)=>Math.abs(x-lengths[j])<.0001),msg);
    lengths=d;
   }
  }
 }
 console.log({layers,samples,full,bridged,missing:samples-full-bridged});
}
if(process.argv.includes('--direct3d')){
 const report=JSON.parse(fs.readFileSync(path.join(cache,'direct3d-report.json'),'utf8'));
 let clips=0,withHands=0;
 for(const [key,data] of poses){
  if(!data.trial)continue;
  clips++;
  const rgb=data.directPose;
  assert.equal(rgb.sha256,data.sha256);
  assert.deepEqual(rgb.times,data.frames.map(p=>p[0]));
  assert.deepEqual(rgb.stats,report.clips[key]);
  for(const [id,layer] of Object.entries({mb:data.pose3d.layers.B,...rgb.layers})){
   const stats=rgb.stats[id];
   assert.deepEqual(stats.coverage,[layer.filter(Boolean).length,data.frames.length]);
   const [a,b]=data.comparison.window;
   const phase=layer.filter((_,i)=>a*1000<=rgb.times[i]&&rgb.times[i]<b*1000);
   assert.deepEqual(stats.phase,[phase.filter(Boolean).length,phase.length]);
   assert.equal(stats.handframes,layer.filter(t=>t?.[3]?.length).length);
   for(const sample of layer.filter(Boolean)){
    const [supported,mask,xyz,hands=[]]=sample;
    if(id!=='mb')assert.equal(supported,1);
    assert.equal(xyz.length,51);
    assert(xyz.every(Number.isFinite)&&xyz.slice(0,3).every(x=>x===0));
    assert(xyz.some((v,i)=>i%3===2&&Math.abs(v)>.001),key+' '+id);
    if(hands.length)withHands++;
    for(const [j,points] of hands){
     assert.equal(id,'rtm');
     assert([13,16].includes(j)&&(mask&(1<<j)));
     assert.equal(points.length,63);
     assert(points.every(Number.isFinite)&&points.slice(0,3).every(v=>v===0));
    }
   }
  }
 }
 assert.equal(clips,9);
 assert(withHands>0);
 console.log({rgbTrials:clips,withHands});
}
