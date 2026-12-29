const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const {cut313,limit313,balance313}=Function('THREE',fs.readFileSync(path.join(__dirname,'cut313.js'),'utf8')+';return {cut313,limit313,balance313}')(THREE);
const cuts=JSON.parse(require('node:zlib').gunzipSync(fs.readFileSync(path.join(process.argv[2],'lower289/chr_run/walls.json.gz')))).cuts;
let tested=0,peak=0,drift=0;
for(const [name,c] of Object.entries(cuts)){
 const fabric=cut313(c.part,/^(Pennant|Prayer_slip)/.test(name));
 const width=c.width,n=c.rest.length/2;
 const q=c.rest.map(p=>new V(...p)),pattern=q.slice(0,n),innerCut=q.slice(n);
 const length=pattern.map((p,i)=>i<width?0:p.distanceTo(pattern[i-width]));
 const axis=new V(1,2,-3).normalize(),rotate=p=>p.applyAxisAngle(axis,.7).add(new V(.3,.1,-.2));
 function solve(rot){
  const world=pattern.map(p=>new V(p.x*1.4,p.y,p.z*1.4));
  if(rot)world.forEach(rotate);
  const s={world,pattern,innerCut,width,n,length,fabric};
  balance313(s);
  const lining=s.lining=world.map((p,i)=>p.clone().add(innerCut[i].clone().sub(pattern[i]).applyAxisAngle(axis,rot?.7:0)));
  limit313(s,true);
  for(let i=0;i<n;i++){
   assert(Math.abs(world[i].distanceTo(lining[i])-pattern[i].distanceTo(innerCut[i]))<1e-10);
   if(fabric.give){if(!rot)assert.equal(world[i].x,1.4*pattern[i].x);continue}
   if(i%width)for(const [x,y] of [[world,pattern],[lining,innerCut]])peak=Math.max(peak,x[i].distanceTo(x[i-1])-y[i].distanceTo(y[i-1]));
  }
  return world;
 }
 const a=solve(false),b=solve(true);
 for(let i=0;i<n;i++)drift=Math.max(drift,rotate(a[i]).distanceTo(b[i]));
 tested++;
}
console.log({tested,peakExtensionMM:peak*1000,rigidTransformErrorMM:drift*1000});
assert.equal(tested,45);assert(peak<1e-7);assert(drift<1e-8);
