const fs=require('node:fs'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(process.argv[2],'utf8');
const start=code.indexOf(' function crown208('),end=code.indexOf(' let extra285=',start);
assert(start>0&&end>start&&!/chr_|\.motion|\.clip/.test(code.slice(start,end)));
const solve=Function('V','THREE',code.slice(start,end)+';return crown208')(V,THREE);
const w=57,n=w*41;
const grid=fn=>[0,1].map(f=>Array.from({length:n},(_,i)=>fn(f,i%w,Math.floor(i/w))));
for(const sign of [-1,1]){
 const p=grid((f,c,r)=>new V(.004*c,.012*r+.001*Math.cos(c*1.7),(f?1:-1)*r*.004));
 const before=grid((f,c,r)=>p[f][r*w+c].clone());
 const q=grid((f,c,r)=>new V(.005*c,.012*r,0));
 const u=grid(f=>new V(0,0,f?-sign:sign)),g=grid(()=>.003);
 const length=face=>face.slice(1,w).reduce((s,v,i)=>s+v.distanceTo(face[i]),0);
 assert(solve(p,q,u,3,16,.18,[sign,-sign],g,true,3));
 assert(length(p[0])>length(before[0]));
 for(let i=0;i<w;i++)assert(p[0][i].distanceTo(p[1][i])<1e-12);
 for(let f=0;f<2;f++)for(let i=0;i<n;i++){
  if(i>=w*3||i%w===0||i%w===w-1)assert.deepEqual(p[f][i],before[f][i]);
  if(i>=w)assert(Math.abs(p[f][i].distanceTo(p[f][i-w])-before[f][i].distanceTo(before[f][i-w]))<1e-12);
  assert(Math.abs(u[f][i].length()-1)<1e-12);
 }
}
console.log('Shared opening, fixed supports, both signs, warp links and thickness directors passed');
