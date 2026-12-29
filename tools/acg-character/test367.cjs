const fs=require('node:fs'),assert=require('node:assert/strict');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function load(bytes){
 const memory=new WebAssembly.Memory({initial:1536,maximum:1536,shared:true});
 const api=new WebAssembly.Instance(new WebAssembly.Module(bytes),{env:{memory,angle:Math.atan2,hypot2:Math.hypot}}).exports;
 api.__stack_pointer.value=60<<20;
 return {api,faces:new Float64Array(memory.buffer,16<<20,10*131072)};
}
const text=fs.readFileSync(root+'release-326/studio.js','utf8');
const src=text.slice(text.indexOf('window.chest102='));
const base=load(Buffer.from(src.match(/atob\('([^']+)'/)[1],'base64'));
const trial=load(fs.readFileSync(root+'perf367/query367.wasm'));
let seed=367;
const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
let matches=0,hits=0;
const time=[0,0];
for(const n of [1,15,16,17,65,3000,90123,131072]){
 const queries=[];
 for(let i=0;i<n;i++){
  const x=(i%256)*.002-.25,y=1.1+Math.floor(i/256)%200*.002,z=.01+.09*rnd();
  base.faces.set([x,y,z,x+.009,y,z+.001,x,y+.01,z-.003,i%2],i*10);
 }
 trial.faces.set(base.faces.subarray(0,10*n));
 for(const {api} of [base,trial])api.refit101(16<<20,n);
 for(let j=0;j<2000;j++){
  const i=Math.floor(rnd()*n)*10;
  const [x,y,z]=base.faces.subarray(i,i+3);
  const point=[x+.002,y+.002,z+.008];
  if(j%7===0)point[0]=x-.046;
  if(j%11===0)point[1]=y+.056;
  if(j%13===0)point[2]=z+.15;
  const d=j%3===0?[0,-0,-1]:[rnd()-.5,rnd()-.5,-1];
  queries.push([...point,x+.002,y+.002,z+.046,...d,j%2,.084]);
 }
 const a=new Float64Array(queries.length),b=new Float64Array(queries.length);
 for(let pass=0;pass<4;pass++)for(const k of pass%2?[1,0]:[0,1]){
  const call=k?trial.api.query367:base.api.query,out=k?b:a;
  const start=performance.now();
  for(let j=0;j<queries.length;j++)out[j]=call(...queries[j]);
  if(pass>0&&n>3000)time[k]+=performance.now()-start;
 }
 assert.deepStrictEqual(a,b);
 hits+=a.filter(v=>v<.084).length;matches+=a.length;
}
const visited=trial.api.counts367(0)>>>0,rejected=trial.api.counts367(1)>>>0;
assert(hits>0&&hits<matches&&visited>rejected&&rejected>0);
console.log({matches,hits,visited,rejected,time});
