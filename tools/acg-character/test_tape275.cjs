const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(process.argv[2],'utf8');
const name=code.match(/ function (tape27[5678])\(/)[1];const a=code.indexOf(' function '+name+'('),b=code.indexOf(' function finish254()',a);
assert(a>0&&b>a);
const kernel=code.slice(a,b);
assert(!/clip|chr_|motion/.test(kernel));
const fold=Function('V','THREE',kernel+'return '+name+';')(V,THREE);
const w=57,n=41*w,arr=fn=>Array.from({length:n},(_,i)=>fn(i%w,Math.floor(i/w)));
const cut=arr((x,y)=>new V(x*.006,y*.012,0)),g=arr(()=>.004);
let changes=0;
for(const sign of [1,-1]){
 const p=arr((x,y)=>new V(.006*x*(1-.03*Math.cos(.4*y)),.012*y,.005*Math.sin(1.1*y+.1*x)));
 const u=arr((x,y)=>new V(0,0,sign).normalize());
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


 fold(p,cut,u,g,sign);
 {
  function angles(points){
   const edge=points.filter((v,i)=>i%w===56);
   const t=edge.slice(1).map((v,i)=>v.clone().sub(edge[i]));
   return t.slice(1).map((v,i)=>v.angleTo(t[i]));
  }
  const pre=angles(old),post=angles(p),energy=a=>a.reduce((s,x)=>s+1-Math.cos(x),0);
  assert(energy(post)<energy(pre));
  assert(Math.max(...post)<=Math.max(...pre)+1e-10);
  for(let i=0;i<n;i++)if(i%w!==56)assert.deepEqual(p[i],old[i]);
 }
 for(let i=0;i<n;i++){
  if(i<w||i>=n-w)assert.deepEqual(p[i],old[i]);
  if(i>=w)assert(Math.abs(p[i].distanceTo(p[i-w])-old[i].distanceTo(old[i-w]))<1e-11);
  if(!p[i].equals(old[i]))changes++;
  if(i>=w&&i%w)for(const [j,k] of [[i-w,i],[i,i-1]])
    assert.equal(flags(p,i-w-1,j,k)&~flags(old,i-w-1,j,k),0);
 }
 const peak=points=>Math.max(...Array.from({length:39},(_,i)=>Math.abs(row(points,i+1)-row(cut,i+1))));
 assert(peak(p)<=peak(old)+1e-10);
}
assert(changes>0);
console.log(changes,'changed vertices. Both windings, all pitches, width errors and wall flags passed');
