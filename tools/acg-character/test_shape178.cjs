const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const folder=process.argv[2],W=57,H=41,N=W*H;
const binary=fs.readFileSync(path.join(folder,'weave.wasm'));
const source=fs.readFileSync(path.join(folder,'studio.js'),'utf8');
assert(source.includes(binary.toString('base64')));
const api=new WebAssembly.Instance(new WebAssembly.Module(binary)).exports;
const modes=new Float64Array(api.memory.buffer,api.modes177(),4*H);
for(let k=0;k<4;k++)for(let r=0;r<H;r++){
 const t=Math.max(0,Math.min(1,(r-11)/9));
 modes[k*H+r]=Math.sin((k+1)*Math.PI*r/40)*t*t*(3-2*t);
}
const faces=[0,1].map(f=>new Float64Array(api.memory.buffer,api.buffer(f),3*N));
for(const [f,p] of faces.entries()){
 for(let i=0;i<N;i++)p.set([.005*(i%W),.012*Math.floor(i/W),.02*f],i*3);
 api.pattern177(f);
 assert(Math.abs(api.area176(f)-2*.28*.48)<1e-10);
}
const clone=()=>faces.map(p=>p.slice());
const pressure=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(path.resolve(folder,'../rain82cloth177/weave.wasm')))).exports;
new Float64Array(pressure.memory.buffer,pressure.modes177(),modes.length).set(modes);
const ref=faces.map((p,f)=>{
 const q=new Float64Array(pressure.memory.buffer,pressure.buffer(f),3*N);
 q.set(p);pressure.pattern177(f);return q;
});
const rest=clone();
api.spread177();
function unchanged(p,q){
 const peak=Math.max(...p.map((x,i)=>Math.abs(x-q[i])));
 console.log('max displacement (m)',peak);
 assert(peak<1e-14);
}
for(let f=0;f<2;f++)unchanged(faces[f],rest[f]);
const rotate=p=>{
 for(let i=0;i<N;i++){
  const [x,y,z]=p.slice(i*3,i*3+3);
  p.set([y+.15,-x+.08,z-.02],3*i);
 }
};
const free=clone();
for(let f=0;f<2;f++)rotate(faces[f]);
const pivot=clone();
api.spread177();
for(let f=0;f<2;f++){unchanged(faces[f],pivot[f]);faces[f].set(free[f])}
for(let i=0;i<N;i++)faces[0][i*3]*=.8;
const start=clone(),area=api.area176(0);
ref[0].set(start[0]);pressure.spread177();
function strain(p){
 let sum=0;
 for(let i=0;i<N;i++)for(const step of [1,W]){
  if(i+step>=N||step===1&&i%W===W-1)continue;
  const d=Math.hypot(...[0,1,2].map(k=>p[i*3+k]-p[(i+step)*3+k]));
  sum+=(d/(step===1?.005:.012)-1)**2;
 }
 return sum;
}
api.spread177();
assert(api.area176(0)>area);
unchanged(faces[1],rest[1]);
for(let i=0;i<N;i++){
 const r=Math.floor(i/W);
 const delta=[0,1,2].map(k=>faces[0][3*i+k]-start[0][3*i+k]);
 assert(Math.hypot(...[0,1,2].map(k=>ref[0][3*i+k]-start[0][3*i+k]))<=.0180000001);
 // Local membrane strain acts up to both sewn edges. Only the modal pressure skips rows 1 to 11.
 if(r===0||r===40)assert.equal(Math.hypot(...delta),0);
}
console.log('Strain before and after local projection',strain(ref[0]),strain(faces[0]));
assert(strain(faces[0])<strain(ref[0]));
console.log('Embedded kernel, planar rest, area recovery, sewn edges, cap and panel isolation passed');
