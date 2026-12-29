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
const rest=clone();
api.spread177();
assert.deepEqual(clone(),rest);
for(let i=0;i<N;i++)faces[0][i*3]*=.8;
const start=clone(),area=api.area176(0);
api.spread177();
assert(api.area176(0)>area);
assert.deepEqual(faces[1],rest[1]);
for(let i=0;i<N;i++){
 const r=Math.floor(i/W);
 const delta=[0,1,2].map(k=>faces[0][3*i+k]-start[0][3*i+k]);
 assert(Math.hypot(...delta)<=.0180000001);
 if(r<=11||r===40)assert.equal(Math.hypot(...delta),0);
}
console.log('Embedded kernel, planar rest, area recovery, sewn edges, cap and panel isolation passed');
