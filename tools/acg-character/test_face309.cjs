const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),assert=require('node:assert/strict');
const V=require('../../vendor/three.min.js').Vector3,root=process.argv[2];
const code=fs.readFileSync(path.join(root,'studio.js'),'utf8');
const extra=fs.readFileSync(path.join(__dirname,'face309.js'),'utf8');
const kernel=code.slice(code.indexOf(' function tighten307('),code.indexOf(' function relax305('));
const api=Function('V',kernel.replace('for(let pass=0;pass<3;pass++)for(let r=0;r<x.length;r++){','return;for(let pass=0;pass<3;pass++)for(let r=0;r<x.length;r++){')+extra+';return {orient291,face309,tighten307}')(V);
const axis=new V(.7,.3,-.9).normalize(),offset=new V(-1.3,2,.4);
const move=v=>v.clone().applyAxisAngle(axis,.82).add(offset);
const folder=path.join(root,'lower289');
function solve(s,raw){
 api.orient291(s,false);
 api.face309(s);
 if(s.lining.some((p,i)=>p.distanceTo(raw[i])>1e-10))api.tighten307(s);
}
for(const clip of fs.readdirSync(folder)){
 const file=path.join(folder,clip,'walls.json.gz');if(!fs.existsSync(file))continue;
 const data=JSON.parse(z.gunzipSync(fs.readFileSync(file)));
 for(const sample of data.results){
  for(const [name,info] of Object.entries(data.cuts)){
   const n=info.rest.length/2,width=info.width,raw=sample.walls[name].map(p=>new V(...p));
   const q=info.rest.map(p=>new V(...p)),world=raw.slice(0,n),lining=raw.slice(n).map(x=>x.clone());
   const gap=world.map((v,i)=>v.distanceTo(lining[i]));
   const s={world,lining,width,gap,pattern:q.slice(0,n),innerCut:q.slice(n),t:{geo:{index:{array:info.indices}}}};
   solve(s,raw.slice(n));
   const rotated={...s,world:world.map(move),lining:raw.slice(n).map(move),fans:null};
   solve(rotated,raw.slice(n).map(move));
   let peak=0;
   for(let i=0;i<n;i++){
    assert(move(lining[i]).distanceTo(rotated.lining[i])<1e-8);
    assert(Math.abs(lining[i].distanceTo(world[i])-gap[i])<1e-12);
    if(i<width)assert.deepEqual(lining[i],raw[i+n]);
    peak=Math.max(peak,lining[i].distanceTo(raw[i+n]));
   }
   if(peak>1e-10)console.log(JSON.stringify([clip,sample.j,name,peak,lining.map(v=>v.toArray())]));
  }
 }
}
