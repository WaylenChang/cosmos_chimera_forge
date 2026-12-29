const fs=require('node:fs'),assert=require('node:assert/strict');
const V=require('../../vendor/three.min.js').Vector3;
const src=fs.readFileSync(process.argv[2],'utf8');
const i=src.indexOf(' function shell210('),j=src.indexOf(' function settle210(',i);
const kernel=src.slice(i,j<0?src.length:j);
assert(i>=0&&!/chr_|\.motion|\.clip/.test(kernel));
const solve=Function('V',kernel+'return shell210;')(V);
const w=57,n=w*41;
const p=[0,1].map(f=>Array.from({length:n},(_,i)=>{
 const r=Math.floor(i/w),theta=Math.PI*r/40;
 return new V((i%w)*.007,.09*(1-Math.cos(theta)),(f?1:-1)*.09*Math.sin(theta));
}));
const sign=[1,-1];
const dirs=p.map((row,f)=>row.map((_,i)=>{
 const theta=Math.PI*Math.floor(i/w)/40;
 return new V(0,Math.cos(theta),(f? -1:1)*Math.sin(theta));
}));
const gauge=dirs.map(row=>row.map(()=>.004));
const clone=sheet=>sheet.map(face=>face.map(v=>v.clone()));
const original=clone(p),ideal=clone(dirs);
for(const row of dirs)for(const r of [0,15,40])for(let c=17;c<=23;c++){
 row[r*w+c].set(1,0,0);
}
const initial=clone(dirs);
const finish=process.argv.includes('--finish');
if(finish)assert(kernel.includes('function wallCost('));
const limit=finish?.84:.35;
const exact=process.argv.includes('--exact');
if(exact)assert(finish&&kernel.includes('function improve263()'));
solve(p,dirs,gauge,sign,finish?4:2,finish?6:4,limit,initial,finish,exact);
for(let f=0;f<2;f++)for(let i=0;i<n;i++){
 const v=dirs[f][i];
 assert(v.dot(initial[f][i])>=Math.cos(limit)-1e-12);
 assert(Math.abs(v.length()-1)<1e-12);
 assert(p[f][i].equals(original[f][i]));
 if(i<w||i>=n-w)assert(v.distanceTo(dirs[1-f][i])<1e-12);
}
for(const r of [0,15,40]){
 const k=r*w+20;
 assert(dirs[0][k].dot(ideal[0][k])>.1);
}
console.log('Outer, angle, gauge, shared seams and projected thickness passed');
