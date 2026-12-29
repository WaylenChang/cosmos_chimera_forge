const fs=require('node:fs'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const source=fs.readFileSync(process.argv[2],'utf8');
const version=source.includes(' function fold212(')?212:211;
const a=source.indexOf(' function fold'+version+'('),b=source.indexOf(' function relax'+version+'(',a);
assert(a>=0&&b>a);
const code=source.slice(a,b);
assert(!/chr_|\.clip|\.motion/.test(code));
const solve=Function('V','THREE',code+'return fold'+version+';')(V,THREE);
const w=57,n=41*w;
const samples=JSON.parse(fs.readFileSync(process.argv[3])).results;
const e=new V(),h=new V(),t=new V();
function area(p){
 let sum=0;
 for(let i=w+1;i<n;i++)if(i%w){
  for(const j of [i-w,i-1])sum+=t.crossVectors(e.subVectors(p[j],p[i]),h.subVectors(p[i-w-1],p[i])).length();
 }
 return sum;
}
function width(p,r){
 let len=0;
 for(let i=w*r+1;i<w*(r+1);i++)len+=p[i].distanceTo(p[i-1]);
 return len;
}
let moved=0,maxGrain=0;
for(const row of samples)for(let f=0;f<4;f++){
 const points=row.panels[f].points;
 const p=points.slice(0,n).map(x=>new V(...x)),old=p.map(x=>x.clone());
 const cut=p.map((_,i)=>new V().fromArray(row.source[f],3*i));
 const u=p.map((x,i)=>new V(...points[n+i]).sub(x));
 const g=u.map(x=>x.length());u.forEach(x=>x.normalize());
 const dirs=u.map(x=>x.clone());
 solve(p,cut,u,g,[-1,1,1,-1][f],2);
 const target=area(cut);
 assert(Math.abs(area(p)-target)<=Math.abs(area(old)-target)+1e-12);
 for(let r=0;r<41;r++){
  const x=width(old,r)-width(cut,r),y=width(p,r)-width(cut,r);
  assert(Math.abs(y)<=Math.abs(x)+1e-12&&x*y>=-1e-12);
 }
 for(let i=0;i<n;i++){
  if(i<w||i>=n-w)assert(p[i].equals(old[i]));
  if(!p[i].equals(old[i]))moved++;
  assert(u[i].equals(dirs[i]));
  if(i>=w)maxGrain=Math.max(maxGrain,Math.abs(p[i].distanceTo(p[i-w])-old[i].distanceTo(old[i-w])));
 }
}
assert(moved>0&&maxGrain<1e-12);
console.log({samples:samples.length,moved,maxGrain});
