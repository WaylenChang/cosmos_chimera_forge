const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const V=require('../../vendor/three.min.js').Vector3;
const solve=Function('V',fs.readFileSync(path.join(__dirname,'orient311.js'),'utf8')+';return orient311')(V);
const axis=new V(.7,.3,-.9).normalize(),offset=new V(-1.3,2,.4);
const rot=v=>v.clone().applyAxisAngle(axis,.82);
const n=2337,w=57;
let count=0,err=0,energy=[0,0],total=[0,0,0],after=[0,0,0];
for(const filename of process.argv.slice(2)){
 const data=JSON.parse(fs.readFileSync(filename));
 for(const s of data.results)for(const [idx,panel] of s.panels.entries()){
  const pts=panel.points.map(v=>new V(...v)),p=pts.slice(0,n),orig=p.map(v=>v.clone());
  const g=p.map((v,i)=>v.distanceTo(pts[i+n]));
  const u=p.map((v,i)=>pts[i+n].clone().sub(v).normalize()),old=u.map(v=>v.clone());
  const cut=Array.from({length:2*n},(_,i)=>new V().fromArray(s.source[idx],3*i));
  const l=25*w+36;
  const sign=Math.sign(cut[l+1].clone().sub(cut[l-1]).cross(cut[l+w].clone().sub(cut[l-w])).dot(cut[l+n].clone().sub(cut[l])));
  function stats(field,acc,k){
   const inner=p.map((v,i)=>v.clone().addScaledVector(field[i],g[i]));
   const flags=[];
   for(let i=0;i<n;i++)for(const j of [i+w,i%w===w-1?n:i+1])if(j<n){
    energy[k]+=(inner[i].distanceTo(inner[j])-cut[i+n].distanceTo(cut[j+n]))**2;
   }
   for(const ids of data.meshIds[idx])for(let r=0;r<ids.length;r+=3){
    const [i,j,h]=ids.slice(r,r+3);
    if(Math.max(i,j,h)>=n)continue;
    const normal=x=>x[j].clone().sub(x[i]).cross(x[h].clone().sub(x[i])).normalize();
    const a=normal(p),b=normal(inner);
    const height=[i,j,h].reduce((v,t)=>v+a.dot(p[t].clone().sub(inner[t])),0)/(g[i]+g[j]+g[h]);
    const bits=[height<.5,height<0,a.dot(b)<0];
    bits.forEach((v,t)=>acc[t]+=+v);
    flags.push(...bits);
   }
   assert.equal(flags.length,4480*3);return flags;
  }
  const before=stats(old,total,0);
  solve(p,u,g,sign,cut.slice(n));
  const now=stats(u,after,1);
  assert(now.every((v,i)=>!v||before[i]));
  const rotated=old.map(rot);solve(p.map(v=>rot(v).add(offset)),rotated,g,sign,cut.slice(n));
  for(let i=0;i<n;i++){
   assert.deepEqual(p[i],orig[i]);
   if(i<w||i>=n-w)assert.deepEqual(u[i],old[i]);
   assert(Math.abs(u[i].length()-1)<1e-12);
   assert(rot(u[i]).distanceTo(rotated[i])<1e-7);
   err=Math.max(err,u[i].distanceTo(old[i])*g[i]*1000);
  }
  count++;
 }
}
console.log({count,total,after,err,energy});
assert(energy[1]<=energy[0]);assert(count&&after.every((v,i)=>v<total[i]));
