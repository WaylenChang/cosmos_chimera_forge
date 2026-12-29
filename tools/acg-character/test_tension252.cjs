const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const W=57,H=41,N=H*W;
function solve(name,mode){
 const binary=fs.readFileSync(path.join(process.argv[2],name+'.wasm'));
 const api=new WebAssembly.Instance(new WebAssembly.Module(binary)).exports;
 const buf=new Float64Array(api.memory.buffer,api.buffer(0),3*N+10*W+9+H);
 for(let i=0;i<N;i++){
  const c=i%W,r=Math.floor(i/W);
  buf.set([.009*c,.013*r+.015*Math.cos(.13*c),.045*Math.sin(.21*c+.11*r)],3*i);
 }
 let at=3*N;
 for(let m=0;m<9;m++)for(let c=0;c<W;c++)buf[at++]=m?Math.sin(m*Math.PI*c/56):c/56;
 for(let m=0;m<9;m++)buf[at++]=mode===m?1:0;
 for(let r=0;r<H;r++)buf[at++]=.46;
 const before=buf.slice(0,3*N);
 api.tension();
 return before.map((x,i)=>buf[i]-x);
}
for(let mode=0;mode<9;mode++){
 const old=solve('reference',mode),now=solve('candidate',mode);
 for(let r=0;r<H;r++)for(let k=0;k<3;k++){
  const t=Math.min(1,Math.max(0,(r-7)/12)),release=t*t*(3-2*t);
  let a=0,b=0;
  for(let c=0;c<W;c++){
   const i=3*(r*W+c)+k,m=c===0||c===W-1?.5:1;
   a+=old[i]*m;b+=now[i]*m;
   if(c)assert(Math.abs((old[i]-old[i-3])-(now[i]-now[i-3]))<1e-12);
   if(r<=7)assert.equal(old[i],now[i]);
  }
  assert(Math.abs(b-(1-release)*a)<1e-12);
 }
}
console.log('Nine tension modes preserve edge differences and release net force across the shoulder');
