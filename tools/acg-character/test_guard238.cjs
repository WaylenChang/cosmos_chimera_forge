const fs=require('node:fs'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(process.argv[2],'utf8');
const start=code.indexOf(' function protected238('),end=code.indexOf(' function shell210(',start);
assert(start>0&&end>start&&!/chr_|\.motion|\.clip/.test(code.slice(start,end)));
const W=57,N=W*41;
const faces=fn=>[0,1].map(f=>Array.from({length:N},(_,i)=>fn(f,i)));
for(const sign of [-1,1]){
 const inward171=[sign,-sign];
 const draw154=faces((f,i)=>new V(i%W*.005,Math.floor(i/W)*.01,0));
 const dirs172=faces(f=>new V(0,0,inward171[f]));
 const thickness172=faces(()=>.003);
 const saved206=faces((f,i)=>draw154[f][i].clone());
 const lining206=faces((f,i)=>dirs172[f][i].clone());
 const guard=Function('V','W','draw154','dirs172','thickness172','inward171','saved206','lining206',
  code.slice(start,end)+';return protected238;')(V,W,draw154,dirs172,thickness172,inward171,saved206,lining206);
 assert(guard(5));
 for(const start of (code.includes("protected238(depth,start=0)")?[0,35]:[0]))for(let f=0;f<2;f++)for(let r=start;r<start+5;r++)for(const c of [0,18,52,55]){
  const i=r*W+c;
  for(const j of [i,i+1,i+W+1])dirs172[f][j].negate();
  assert(!guard(5,start));
  for(const j of [i,i+1,i+W+1])dirs172[f][j].negate();
  // Collapse only the inside face while keeping the projected gap positive.
  dirs172[f][i].set(.95,0,.31225*inward171[f]).normalize();
  dirs172[f][i+1].set(-.95,0,.31225*inward171[f]).normalize();
  assert(!guard(5,start));
  for(const j of [i,i+1])dirs172[f][j].copy(lining206[f][j]);
  assert(guard(5,start));
 }
}
console.log('Both windings, seam and binding, local thickness and opposing faces passed');
