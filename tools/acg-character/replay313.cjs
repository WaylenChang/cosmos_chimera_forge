// Isolate the new width pass on saved post-skinning 309 surfaces.
// Does not re-integrate the motion or re-evaluate contact.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const {cut313,limit313,balance313}=Function('THREE',fs.readFileSync(path.join(__dirname,'cut313.js'),'utf8')+';return {cut313,limit313,balance313}')(THREE);
const folder=path.join(process.argv[2],'lower289');
for(const clip of fs.readdirSync(folder).filter(s=>s.startsWith('chr_'))){
 const data=JSON.parse(require('node:zlib').gunzipSync(fs.readFileSync(path.join(folder,clip,'walls.json.gz'))));
 let peak=0,before=0,pin=0,warp=0;
 for(const row of data.results)for(const [name,c] of Object.entries(data.cuts)){
  const fabric=cut313(c.part,/^(Pennant|Prayer_slip)/.test(name));
  if(fabric.give)continue;
  const width=c.width,n=c.rest.length/2;
  const q=c.rest.map(p=>new V(...p)),pattern=q.slice(0,n),innerCut=q.slice(n);
  const length=pattern.map((p,i)=>i<width?0:p.distanceTo(pattern[i-width]));
  const input=row.walls[name].map(p=>new V(...p));
  const world=input.slice(0,n).map(p=>p.clone());
  const s={world,pattern,innerCut,width,n,length,fabric};
  balance313(s);
  const lining=s.lining=world.map((p,i)=>p.clone().add(input[i+n].clone().sub(input[i])));
  limit313(s,true);
  for(let c=0;c<width;c++){
   pin=Math.max(pin,world[c].distanceTo(input[c]));
   let error=0;
   for(let i=c+width;i<n;i+=width)error+=world[i].distanceTo(world[i-width])-length[i];
   warp=Math.max(warp,Math.abs(error));
  }
  for(const f of [0,1])for(let r=0;r<n;r+=width){
   let a=0,b=0;
   for(let i=r+1;i<r+width;i++){
    const rest=q[f*n+i].distanceTo(q[f*n+i-1]),x=f?lining:world;
    a+=input[f*n+i].distanceTo(input[f*n+i-1])-rest;
    b+=x[i].distanceTo(x[i-1])-rest;
   }
   before=Math.max(before,a);peak=Math.max(peak,b);
  }
 }
 console.log(clip,data.results.length,'before/after extension, pin shift, warp mm', [before,peak,pin,warp].map(x=>(x*1000).toFixed(6)));
 assert(peak<1e-6);
}
