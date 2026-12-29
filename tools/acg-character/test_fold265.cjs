const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(process.argv[2],'utf8');
const a=code.indexOf(' function fold212('),b=code.indexOf(' function relax212()',a);
assert(a>0&&b>a);
const kernel=code.slice(a,b);
assert(!/clip|chr_|motion/.test(kernel)&&kernel.includes('paired'));
const fold=Function('V','THREE',kernel+'return fold212;')(V,THREE);
const w=57,n=41*w,arr=fn=>Array.from({length:n},(_,i)=>fn(i%w,Math.floor(i/w)));
const cut=arr((x,y)=>new V(x*.006,y*.012,0)),g=arr(()=>.004);
let changes=0;
for(const sign of [1,-1]){
 const p=arr((x,y)=>new V(.005*x,.012*y,.013*Math.sin(1.5*x+.9*y)));
 const u=arr((x,y)=>new V(.4*Math.cos(x+y),.5*Math.sin(x-y),sign*.75).normalize());
 const old=p.map(q=>q.clone());
 function row(p,r){
  let len=0;
  for(let j=r*w+1;j<(r+1)*w;j++)len+=p[j].distanceTo(p[j-1]);
  return len;
 }
 function flags(p,i,j,k){
  const normal=new V().crossVectors(p[j].clone().sub(p[i]),p[k].clone().sub(p[i])).normalize();
  const inside=h=>p[h].clone().addScaledVector(u[h],g[h]);
  const gap=normal.dot(u[i].clone().add(u[j]).add(u[k]))*sign/3;
  const det=normal.dot(new V().crossVectors(inside(j).sub(inside(i)),inside(k).sub(inside(i))));
  return (gap<.5?1:0)|(gap<0?2:0)|(det<0?4:0);
 }
 const tension=process.argv.includes('--tension');
 if(tension)assert(kernel.includes('tension=false'));
 fold(p,cut,u,g,sign,3,true,tension);
 if(tension){
  function lengths(face){
   return face.map((x,i)=>i%w?Math.abs(x.distanceTo(face[i-1])-cut[i].distanceTo(cut[i-1])):0);
  }
  const prev=lengths(old),next=lengths(p);
  assert(Math.max(...next)<=Math.max(...prev)+1e-12);
  assert(next.reduce((s,d)=>s+d*d,0)<prev.reduce((s,d)=>s+d*d,0));
  for(let i=0;i<n;i++)if(i%w===0||i%w===w-1)assert.deepEqual(p[i],old[i]);
 }
 for(let i=0;i<n;i++){
  if(i<w||i>=n-w)assert.deepEqual(p[i],old[i]);
  if(i>=w)assert(Math.abs(p[i].distanceTo(p[i-w])-old[i].distanceTo(old[i-w]))<1e-12);
  if(!p[i].equals(old[i]))changes++;
  if(i>=w&&i%w)for(const [j,k] of [[i-w,i],[i,i-1]])
    assert.equal(flags(p,i-w-1,j,k)&~flags(old,i-w-1,j,k),0);
 }
 for(let r=0;r<=40;r++)assert(Math.abs(row(p,r)-row(cut,r))<=Math.abs(row(old,r)-row(cut,r))+1e-10);
}
assert(changes>0);
console.log(changes,'changed vertices. Both windings, all pitches, width errors and wall flags passed');
