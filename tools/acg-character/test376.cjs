const fs=require('node:fs'),assert=require('node:assert/strict');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/',n=41*57;
const input=[0,1].map(f=>Float64Array.from({length:3*n},(_,i)=>{
 const id=Math.floor(i/3),c=id%57,r=Math.floor(id/57);
 return [c*.008+f*.003,-.006*r,.12+.002*Math.sin(c*r+.02*f)][i%3];
}));
function build(path,fn){
 const api=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+path+'.wasm'))).exports;
 const positions=input.map((a,i)=>{
  const buf=new Float64Array(api.memory.buffer,api.buffer(i),3*n);
  buf.set(a);api.pattern342(i);
  const ratios=new Float64Array(api.memory.buffer,api.buffer(i)+8*(3*n+9*57+9+82),2*n);
  ratios.fill(.5);
  return buf;
 });
 return {positions,solve(){
  for(let f=0;f<2;f++){
   positions[f].set(input[f]);
   positions[f][514]+=.01;
   positions[f][800]-=.004;
  }
  api[fn]();
 }};
}
const list=[build('perf372/weave342','weave342')];
for(const mode of ['vector','strict'])for(const name of ['scalar376','weave342'])list.push(build('perf376/'+mode,name));
for(const case376 of list){
 case376.solve();
 for(let i=0;i<2;i++)assert.deepStrictEqual(case376.positions[i],list[0].positions[i]);
}
const ms=list.map(()=>[]);
for(let j=0;j<7;j++)for(let i=0;i<list.length;i++){
 const k=j%2?list.length-1-i:i;
 const t=performance.now();
 for(let rep=0;rep<16;rep++)list[k].solve();
 if(j)ms[k].push((performance.now()-t)/16);
}
console.log('Median ms per solve, 342, auto scalar/SIMD, strict scalar/SIMD',ms.map(a=>a.sort((x,y)=>x-y)[3]));
