const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const room=process.argv[2],folder=path.join(room,'lower289');
const source=fs.readFileSync(path.join(room,'studio.js'),'utf8');
const load=p=>JSON.parse(z.gunzipSync(fs.readFileSync(p)));
const {tri,p}=load(path.join(folder,'skin303.json.gz'));
const assert=require('node:assert/strict');
const axis=new V(.3,-1,.2).normalize(),offset=new V(-.12,.75,.11);
const transform=v=>process.argv[4]==='rotate'?v.applyAxisAngle(axis,1.23).add(offset):v;
const read=(i,v)=>transform(v.fromArray(p[i]));
const helper=fs.readFileSync(path.join(__dirname,'contact304.js'),'utf8');
const probe=Function('THREE','V','triangles','read',source.slice(source.indexOf(' const points=new Map()',source.indexOf('function thigh301(')),source.indexOf(' return {\n  update(){for(const [i,v] of points)'))+helper+` function hits303(s){
  const ix=s.t.geo.index.array,point=i=>i<s.n?s.world[i]:s.lining[i-s.n];
  let count=0;
  for(let i=0;i<ix.length;i+=3){
   a=point(ix[i]);b=point(ix[i+1]);c=point(ix[i+2]);
   box.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(c);
   best=Infinity;visit(root);if(best!==Infinity)count++;
  }
  return count;
 }
`+';return {correct303,nearest303,hits303}')(THREE,V,tri,read);
const d=load(path.join(folder,'../../rain82cloth300/lower289/chr_interact_pickup/walls.json.gz'));
const sample=d.results[1];
const vec=a=>a.map(v=>transform(new V(...v)));
const surfaces=Object.entries(d.cuts).map(([name,q])=>{
 const n=q.rest.length/2,points=vec(sample.walls[name]),pattern=vec(q.rest.slice(0,n)),width=q.width;
 const world=points.slice(0,n),lining=points.slice(n),gap=world.map((v,i)=>v.distanceTo(lining[i]));
 return {name,part:q.part,width,n,pattern,world,lining,gap,length:pattern.map((v,i)=>i<width?0:v.distanceTo(pattern[i-width])),t:{geo:{index:{array:q.indices}}}};
});
Function('V','surfaces',source.slice(source.indexOf(' function ring290('),source.indexOf(' const finishTrim=')))(V,surfaces);
const active=surfaces.filter(s=>s.part==='Red skirt');
const count=()=>active.reduce((n,s)=>n+probe.hits303(s),0);
assert.equal(count(),122);
probe.correct303(active);
assert.equal(count(),0);
for(const s of active){
 const before=vec(sample.walls[s.name]),after=s.world.concat(s.lining);
 for(let i=0;i<s.n;i++){
  if(i<s.width)assert.deepEqual(before[i],after[i]);
  assert(Math.abs(after[i].distanceTo(after[i+s.n])-s.gap[i])<1e-12);
  if(i>=s.width)for(const j of [i,i+s.n]){
   assert(Math.abs(after[j].distanceTo(after[j-s.width])-before[j].distanceTo(before[j-s.width]))<1e-12);
  }
 }
 if(process.argv[4]==='rotate')after.forEach(v=>v.sub(offset).applyAxisAngle(axis,-1.23));
 sample.walls[s.name]=after.map(v=>v.toArray());
}
if(process.argv[3]==='output')console.log(JSON.stringify(sample.walls));
