// Exhaust the selectable layer vocabulary independent of the browser.
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js');
const root=path.resolve(__dirname,'../../Art/_incoming/motion811');
const library=JSON.parse(fs.readFileSync(path.join(root,'catalog.json')));
const code=['face','pose','social'].map(k=>fs.readFileSync(path.join(__dirname,'motion811_'+k+'.js'),'utf8')).join('\n');
const api=vm.runInNewContext('(()=>{'+code.replace('return {mount,sample,draw,dispose,leave,lockIdle};',
 'return {settings,choose,actionAt,stance,target,fingers,lips,orientation,leave,init(x){ui=x}};')+'})()',
 {THREE,library,asset:{model:{userData:{rainProfile:'amemori_sumiha'}}},
 currentKey:'local:chr_protagonist_amemori_sumiha:astra_fit',views:[{clip:{name:'chr_idle'}}],
 clock:0,window:{freeze:false}});
api.init({stopSequence(){},setPaused(){}});
const keys=Object.keys;
assert.deepEqual(keys(api.stance).sort(),keys(library.poses).sort());
assert.deepEqual(['auto',...keys(api.lips)].sort(),keys(library.mouths).sort());
assert.equal(new Set(Object.values(library.states).map(r=>JSON.stringify(r.expr))).size,20);
const state=api.settings,choose=api.choose;
let combinations=0;
for(const preset of keys(library.states)){
 choose('preset',preset);
 assert.equal(state.face,preset);assert.equal(state.pose,preset);
 assert.equal(state.handR,'auto');assert.equal(state.handL,'auto');
 for(const face of keys(library.states)){
  choose('face',face);
  for(const [action,row] of Object.entries(library.actions)){
   choose('action',action);
   if(action==='talk_lipsync'){
    assert.ok(state.talk);choose('action',action);assert.ok(!state.talk);
   }else{
    assert.equal(api.actionAt(row.seconds/2).id,action);
    assert.equal(api.actionAt(row.seconds).id,'');
   }
   assert.equal(state.face,face);assert.equal(state.pose,preset);combinations++;
  }
 }
}
for(const right of keys(library.hands))for(const left of keys(library.hands)){
 choose('handR',right);choose('handL',left);
 assert.equal(state.handR,right);assert.equal(state.handL,left);
}
for(const [i,[r,l]] of library.pairs.entries()){
 choose('pair',i);assert.equal(state.handR,r);assert.equal(state.handL,l);
}
for(const key of keys(library.gestures))assert.equal(api.fingers(key).length,5);
const targets=new Set([...Object.values(api.stance).flat(),...keys(library.hands).filter(k=>k!=='auto'),
 ...keys(library.actions).filter(k=>/wave|point|rps|bow/.test(k))]);
let frames=0;
for(const id of targets)for(const s of [-1,1])for(let i=0;i<=90;i++){
 const move=api.target(id,s,i/30,{id,u:i/90});
 assert.ok(move.pos.toArray().every(Number.isFinite));
 assert.ok(Math.abs(api.orientation(move).length()-1)<1e-6);
 assert.ok(api.fingers(move.gesture).every(Number.isFinite));
 frames++;
}
api.leave();assert.ok(!state.perform);
console.log({combinations,pairedHands:400,frames});
