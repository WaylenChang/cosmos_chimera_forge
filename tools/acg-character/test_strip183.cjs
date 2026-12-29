const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3;
const script=fs.readFileSync(path.join(__dirname,'strip183.js'),'utf8').replaceAll('\r\n','\n');
assert(fs.readFileSync(process.argv[2],'utf8').replaceAll('\r\n','\n').includes(script));
const W=57,N=W*41;
const recover=Function('W','N','rest','draw154','cut160','paths','across',script+';strip183();');
for(const angle of [0,.5,1.4,3]){
 const axis=new V(1,2,3).normalize(),across=new V(0,0,1).applyAxisAngle(axis,angle);
 const rest=[0,1].map(f=>Array.from({length:N},(_,i)=>new V(.005*(i%W),.006*Math.floor(i/W),0).applyAxisAngle(axis,angle)));
 const cuts=rest.map(p=>p.map((_,i)=>.006*Math.floor(i/W)));
 const copy=p=>p.map(face=>face.map(v=>v.clone()));
 const draw=copy(rest);
 let calls=0;
 function check(hinge,mask){
  calls++;
  assert(hinge);
  assert.deepEqual(Array.from(mask.keys()).filter(i=>mask[i]),[16,17,18,19,20,21,22,23]);
 }
 recover(W,N,rest,draw,cuts,check,across);
 assert.equal(calls,0);
 assert.deepEqual(draw,rest);
 for(let j=18;j<=21;j++)draw[1][W*20+j].addScaledVector(across,.1);
 const prior=copy(draw);
 recover(W,N,rest,draw,cuts,()=>{draw[0][W*20+19].addScaledVector(across,1)},across);
 assert.deepEqual(draw,prior);
 recover(W,N,rest,draw,cuts,check,across);
 assert(calls>0);
 for(let i=0;i<N;i++)for(const f of [0,1])assert(draw[f][i].distanceTo(rest[f][i])<1e-12);
}
console.log('Connected strip recovery, rollback, unchanged rest and rotation passed');
