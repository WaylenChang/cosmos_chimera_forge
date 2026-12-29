const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(path.join(process.argv[2],'studio.js'),'utf8');
const start=code.includes(' function project296(')?code.indexOf(' function project296('):code.indexOf(' function ring290('),end=code.indexOf(' const finishTrim=',start);
assert(start>0&&end>start);
const kernel=code.slice(start,end);
assert(!/chr_|\.clip|\.motion/.test(kernel));
const passes=Number(code.match(/cloth290\((?:surfaces|active),(\d+)\)/)[1]);
const solve=Function('V','surfaces',kernel+';return {tighten:typeof tighten307==="function"?tighten307:null,cloth290,lining289,orient291,inner292,relax:typeof relax305==="function"?relax305:null}');
const axis=new V(1,2,3).normalize(),offset=new V(1.4,-.7,.32);
function apply(p){return p.applyAxisAngle(axis,.78).add(offset)}
function simulate(rot,input,sample){
 const pieces=Object.entries(input.cuts).map(([name,info])=>{
  const w=info.width,n=info.rest.length/2;
  const q=info.rest.map(p=>new V(...p)),pos=sample.walls[name].map(p=>new V(...p));
  if(rot)pos.forEach(apply);
  const world=pos.slice(0,n),pattern=q.slice(0,n);
  const guide=world.map((p,i)=>pos[i+n].clone().sub(p).normalize());
  const gap=pattern.map((v,i)=>v.distanceTo(q[i+n]));
  const length=pattern.map((v,i)=>i<w?0:v.distanceTo(pattern[i-w]));
  return {world,start301:world.map(p=>p.clone()),pattern,width:w,guide,gap,length,innerCut:q.slice(n),n,part:info.part,
   t:{geo:{index:{array:info.indices}}},anchor:world.slice(0,w).map(x=>x.clone()),lining:pos.slice(n)};
 });
 const api=solve(V,pieces);
 api.cloth290(pieces,passes);
 if(api.relax&&code.includes("relax305(active,"))api.relax(pieces,Number(code.match(/relax305\(active,(\d+)\)/)[1]));
 const samples=[[],[],[],[]];
 for(const s of pieces){
  const {world,pattern,width:w,guide,gap,length,innerCut,n,lining}=s;
  if(s.next)assert.equal(s.next.prev,s);
  for(let i=0;i<n;i++){
   if(i<w)assert.deepEqual(world[i],s.anchor[i]);
   else assert(Math.abs(world[i].distanceTo(world[i-w])-length[i])<1e-12);
   lining[i].copy(world[i]).addScaledVector(guide[i],gap[i]);
  }
  api.lining289(world,lining,guide,innerCut,w,gap);
  samples[0].push(...world.map(p=>p.clone()));
  samples[1].push(...lining.map(p=>p.clone()));
  api.orient291(s);
  samples[2].push(...lining.map(p=>p.clone()));
  const totals=()=>Array.from({length:w},(_,c)=>{
   let residual=0;
   for(let i=w+c;i<n;i+=w)residual+=lining[i].distanceTo(lining[i-w])-innerCut[i].distanceTo(innerCut[i-w]);
   return Math.abs(residual);
  });
  const before=totals();
  api.inner292(s,6);
  totals().forEach((x,c)=>assert(x<=before[c]+1e-12));
  const across=()=>Math.max(...Array.from({length:n/w},(_,r)=>{
   let diff=0;
   for(let i=r*w+1;i<(r+1)*w;i++)diff+=lining[i].distanceTo(lining[i-1])-innerCut[i].distanceTo(innerCut[i-1]);
   return Math.abs(diff);
  }));
  const budget=Math.max(...totals()),widthBudget=across();
  api.orient291(s,true);
  assert(Math.max(...totals())<=budget+1e-12&&across()<=widthBudget+1e-12);
  if(code.includes('surface.frame305')){
   const frame=lining.map((v,i)=>v.clone().sub(world[i]).normalize());
   api.lining289(world,lining,frame,innerCut,w,gap);
   s.guide=frame;
   api.orient291(s);
   api.inner292(s,6);
   api.orient291(s,true);
   s.guide=guide;
  }
  if(api.tighten){
   const prior=totals();
   api.tighten(s);
   totals().forEach((x,c)=>assert(x<=prior[c]+1e-12));
  }
  samples[3].push(...lining);
  for(let i=0;i<n;i++)assert(Math.abs(world[i].distanceTo(lining[i])-gap[i])<1e-12);
 }
 return samples;
}
for(const clip of ['chr_run','chr_interact_pickup','chr_swim_move']){
 const data=JSON.parse(require('node:zlib').gunzipSync(fs.readFileSync(path.join(process.argv[2],'../rain82cloth288/lower289',clip,'walls.json.gz'))));
 for(const sample of data.results){
 const a=simulate(false,data,sample),b=simulate(true,data,sample);
let peak=0;
for(let k=0;k<a.length;k++){
 const errors=a[k].map((x,i)=>apply(x).distanceTo(b[k][i]));
 const high=Math.max(...errors);

 peak=Math.max(peak,high);
}
console.log(clip,sample.j,peak*1000);
if(peak>=1e-6)process.exitCode=1;
 }
}
