const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const T=require('../../vendor/three.min.js'),V=T.Vector3,Q=T.Quaternion;
const player=fs.readFileSync(process.argv[2],'utf8');
function block(a,b){
 const i=player.indexOf(a),j=player.indexOf(b,i);
 assert(i>=0&&j>i);return player.slice(i,j);
}
const shift=Function('THREE',block(' function cycleShift312(','function update26(')+'return cycleShift312;')(T);
const fabric=block('function clothStep174(','function skirtMaterial(');
const chain=Function('THREE',fabric+block('function hanging228(','function mount85(')+'return hanging228;')(T);
const clips=JSON.parse(fs.readFileSync(path.join(path.dirname(process.argv[2]),'../rain82cloth309/wrap309/rig.json'))).data;
let active=0;
for(const c of clips){
 const v={clip:{duration:c.duration,tracks:[]},root:{name:'Root',parent:{matrixWorld:new T.Matrix4()}}};
 if(c.cycle)v.clip.tracks.push({name:'Root.position',getValueSize:()=>3,values:[0,0,0,...c.cycle.map(x=>-x/1000)]});
 const prior=(c.edge-1)/30,time=c.edge/30;
 const s=shift(v,prior,time,1/30);
 assert.equal(shift(v,time,time+1/30,1/30),null);
 assert.equal(shift(v,prior,time,-1),null);
 assert.equal(shift(v,prior,time,0),null);
 if(Math.hypot(...(c.cycle||[]))<=350){assert.equal(s,null);continue}
 active++;
 assert(s.distanceTo(new V(...c.cycle).multiplyScalar(.001))<1e-10);
 const make=()=>{
  const g={origin:new V(),q:new Q(),length:.15,rate:7,limit:.08,tail:{joint:.06,pivot:new V(),q:new Q()}};
  return {g,f:chain(g)};
 };
 const a=make(),b=make(),rot=new Q().setFromAxisAngle(new V(0,1,0),.71);
 v.root.parent.matrixWorld.makeRotationFromQuaternion(rot);
 const delta=shift(v,prior,time,1/30);
 assert(delta.distanceTo(s.applyQuaternion(rot))<1e-10);
 for(let i=0;i<16;i++){
  const dir=new V(Math.sin(.6*i)*.4,-1,.2).normalize();
  a.g.origin.set(.11*Math.sin(.21*i),1+.025*Math.cos(.12*i),.01*i);
  b.g.origin.copy(a.g.origin);
  if(i>=8)b.g.origin.add(delta);
  a.f.advance(dir,i?1/30:-1);
  b.f.advance(dir,i?1/30:-1,i===8?delta:null);
  for(const k of ['joint','end']){
   const expected=a.f[k].x.clone();
   if(i>=8)expected.add(delta);
   assert(expected.distanceTo(b.f[k].x)<1e-9);
   assert(a.f[k].v.distanceTo(b.f[k].v)<1e-8);
  }
 }
}
assert.equal(active,16);
console.log(clips.length,'root paths,',active,'rotated cycle offsets, 256 position and velocity histories passed');
