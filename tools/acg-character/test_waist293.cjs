const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(path.join(process.argv[2],'studio.js'),'utf8');
const start=code.indexOf(' function ring290('),end=code.indexOf(' const finishTrim=',start);
assert(start>0&&end>start);
const kernel=code.slice(start,end);
assert(!/chr_|\.clip|\.motion/.test(kernel));
const passes=Number(code.match(/cloth290\(surfaces,(\d+)\)/)[1]);
const solve=Function('V','surfaces',kernel+';return {cloth290,lining289,orient291,inner292}');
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
  return {world,pattern,width:w,guide,gap,length,innerCut:q.slice(n),n,part:info.part,
   t:{geo:{index:{array:info.indices}}},anchor:world.slice(0,w).map(x=>x.clone()),lining:pos.slice(n)};
 });
 const api=solve(V,pieces);
 api.cloth290(pieces,passes);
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
  samples[3].push(...lining);
  totals().forEach((x,c)=>assert(x<=before[c]+1e-12));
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
