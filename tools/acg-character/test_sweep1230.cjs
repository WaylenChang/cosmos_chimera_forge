'use strict';
require('./sweep1230.js');
const assert=require('node:assert/strict');
const {tree,pairs,contact}=global.sweep1230;
function face(x,z){return [x,0,z,x+1,0,z,x,1,z]}
function mesh(a,b){return {prev:a,now:b,f:[0,1,2]}}
const a=mesh(face(0,0),face(0,0));
for(const [p,q,expected] of [
 [face(2,0),face(3,0),0], [face(.25,0),face(.25,0),1],
 [face(2,0),face(-2,0),2], [face(0,-1),face(0,1),2],
 [face(0,1),face(0,0),1], [face(.75,0).map((v,i)=>v+(i%3===1?.75:0)),face(2,0),0],
 [[.1,.1,-1,.1,.1,1,.1,.2,1],[.1,.1,1,.1,.1,2,.1,.2,2],0]
]){
 const b=mesh(p,q);
 assert.equal(contact(a,0,b,0,true),expected);
 const ta=tree(a,[0]),tb=tree(b,[0]),out={};
 for(const t of [ta,tb]){
  const n=t.m.now;t.m.now=t.m.prev;t.refit(true);t.m.now=n;t.refit(false);
 }
 pairs(ta,tb,'test',out,false);
 assert.equal(out.test?.sweep?2:out.test?.at?1:0,expected);
}
const fast=mesh(face(.1,-.4),face(.1,1));
assert.equal(contact(a,0,fast,0,true),-1); // unresolved instantaneous touch
assert.equal(contact(a,0,mesh(face(0,0),Array(9).fill(0)),0,false),-1);
console.log('Passed stationary, crossing, coplanar, grazing, degenerate and separating cases');
