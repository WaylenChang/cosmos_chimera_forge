const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const recover=Function('THREE','V',fs.readFileSync(__dirname+'/recover317.js','utf8')+';return recover317')(THREE,V);
function sample(pitch=.02){
 const x=[],y=[],fans=Array.from({length:12},()=>[]);
 for(let i=0;i<12;i++){
  x.push(new V(pitch*(i%3),-.04*Math.floor(i/3),0));
  y.push(x[i].clone().add(new V(0,0,.001)));
 }
 for(let i=0;i<9;i++)if(i%3!==2)for(const [u,v,w] of [[i,i+3,i+1],[i+1,i+3,i+4]]){
  const f={i:u,j:v,k:w,sign:1};
  for(const l of [u,v,w])fans[l].push(f);
 }
 return {world:x,lining:y,width:3,n:x.length,gap:x.map(()=>.001),pattern:x.map(v=>v.clone()),innerCut:y.map(v=>v.clone()),fans};
}
const near=()=>({depth:.01,normal:new V(0,0,1)});
for(const mode of ['clear','contact','blocked','tight']){
 const s=sample(),{world:x,lining:y}=s;
 const count=()=>mode==='clear'?0:mode==='blocked'?1:Number(x[9].z<(mode==='tight'?.008:.004));
 recover(s,count,near);
 assert.equal(count(),Number(mode==='blocked'||mode==='tight'));
 for(let i=0;i<s.n;i++){
  if(i<3||mode!=='contact'){assert.deepEqual(x[i],s.pattern[i]);assert.deepEqual(y[i],s.innerCut[i]);}
  assert(Math.abs(y[i].distanceTo(x[i])-.001)<1e-12);
  if(i>=3)assert(Math.abs(x[i].distanceTo(x[i-3])-.04)<1e-12);
 }
}
// Tight synthetic grids cannot pass a single flipped director through the
// width guard. Preserve this rejected case alongside the wider grid.
const tight=sample();
for(let i=3;i<tight.n;i++)tight.lining[i].z=-.001;
const saved=tight.lining.map(v=>v.clone());
recover(tight,()=>0,near);
assert.deepEqual(tight.lining,saved);
const s=sample(.05);
for(let i=3;i<s.n;i++)s.lining[i].z=-.001;
const below=()=>s.lining.filter(v=>v.z<0).length;
const old=below();
recover(s,()=>0,near);
assert(below()<old);
console.log('Fixed pins, clear control, contact recovery, fallback, gauge and lining passed',old,below());
