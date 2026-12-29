// Exercise the player's actual scratch and publication path without a renderer.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const source=fs.readFileSync(path.join(__dirname,'fit412.js'),'utf8');
const fit=new Function(source+'\nreturn fit412;')();
function attribute(x){
 return {array:new Float32Array([x]),version:1,clone(){return attribute(this.array[0])},
         set needsUpdate(value){if(value)this.version++}};
}
function target(layer,x,dirty){
 const geo={attributes:{position:attribute(x)}};
 return {geo,dirty,m:{userData:{studyPart:layer},geometry:geo,visible:true}};
}
const outer=target('Over skirt',8,false),red=target('Red skirt',4,true);
const apron=target('Apron',3,true),hidden=target('Apron',0,false);
hidden.m.visible=false;
const targets=[outer,apron,red,hidden];
const stats={prepared412:0,accepted412:0,retry412:0,earlyMs412:0};
const order=[];
let lining=0;
const legs={
 fit(m,p,gap){
  assert.equal(m.geometry.attributes.position,p);
  order.push(gap);
  if(gap===.035)return false;
  p.array[0]+=1+lining;
  p.needsUpdate=true;
  return true;
 },
 support(m,p){assert.equal(m.geometry.attributes.position,p);lining=p.array[0]},
 clearLining412(){lining=0}
};
function values(){return targets.map(t=>t.geo.attributes.position.array[0])}
function notify(){for(const t of targets)if(t.dirty)t.geo.attributes.position.needsUpdate=true}
const initial=values();
let commit=fit(targets,legs,stats);
assert.deepEqual(order,[.009,.024,.035]);
assert.deepEqual(values(),initial);
notify();
assert.equal(commit(0),true);
assert.deepEqual(values(),[14,3,5,0]);
assert.throws(()=>commit(0),/Repeated/);
assert.equal(outer.dirty,true);
assert.equal(red.geo.attributes.position.version,3);
lining=0;
commit=fit(targets,legs,stats);
red.geo.attributes.position.array[0]=50;
notify();
assert.equal(commit(1),false);
assert.equal(lining,0);
assert.deepEqual(values(),[14,3,50,0]);
commit=fit(targets,legs,stats);
notify();
red.geo.attributes.position.needsUpdate=true;
assert.throws(()=>commit(0),/changed/);
assert.deepEqual(values(),[14,3,50,0]);
const p=red.geo.attributes.position;
assert.throws(()=>fit(targets,{fit(){throw Error('failed')}},stats),/failed/);
assert.equal(p,red.geo.attributes.position);
assert.equal(stats.retry412,1);
assert.equal(stats.accepted412,1);
console.log('412 private fit, layer order, visibility, commit, rejection, invalidation and restoration passed.');
