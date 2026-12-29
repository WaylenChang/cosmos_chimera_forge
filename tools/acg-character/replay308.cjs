const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const [room,clip,step,mode]=process.argv.slice(2);
const folder=path.join(room,'lower289',clip);
const source=fs.readFileSync(path.join(room,'studio.js'),'utf8');
const load=name=>JSON.parse(z.gunzipSync(fs.readFileSync(path.join(folder,name+'.json.gz'))));
const {skin:{tri,p},yarns}=load('input'+step),d=load('walls');
assert.equal(require('node:crypto').createHash('sha256').update(source).digest('hex'),d.served['studio.js']);
const ref=d.results.find(s=>s.j===+step),vectors=n=>Array.from({length:n},()=>new V());
const axis=new V(.3,-1,.2).normalize(),offset=new V(-.12,.75,.11);
const transform=v=>mode==='rotate'?v.applyAxisAngle(axis,1.23).add(offset):v;
const read=(i,v)=>transform(v.fromArray(p[i]));
function slice(a,b,after=''){
 const i=source.indexOf(a,source.indexOf(after)),j=source.indexOf(b,i);
 assert(i>=0&&j>i);return source.slice(i,j);
}
const thigh=Function('THREE','V','triangles','read',slice(' const points=new Map()','function skirtFinish(','function thigh301(').trimEnd().slice(0,-1))(THREE,V,tri,read);
const kernel=slice(' function project296(',' const finishTrim=')+slice('  const panels=surfaces.filter(s=>!s.tube);','  for(const surface of panels){\n   const {t,n,p,refs,world,move,lining}');
assert(!/chr_|\.clip|\.motion/.test(kernel));
const solutions=JSON.parse(fs.readFileSync(0,'utf8'));
for(const opt of solutions){
 const panels=Object.entries(yarns).map(([name,[pos,rays]])=>{
  const q=d.cuts[name],n=pos.length,width=q.width;
  const raw=q.rest.map(a=>new V(...a)),pattern=raw.slice(0,n),innerCut=raw.slice(n);
  const world=pos.map(a=>transform(new V(...a))),guide=rays.map(a=>new V(...a));
  if(mode==='rotate')guide.forEach(v=>v.applyAxisAngle(axis,1.23));
  return {name,part:q.part,width,n,pattern,world,lining:vectors(n),guide,innerCut,
   gap:pattern.map((v,i)=>v.distanceTo(innerCut[i])),
   length:pattern.map((v,i)=>i<width?0:v.distanceTo(pattern[i-width])),
   t:{geo:{index:{array:q.indices}}}};
 });
 let code=kernel;
 if(opt){
  const helper=fs.readFileSync(path.join(__dirname,'tension308.js'),'utf8');
  code=helper+kernel.replace('  relax305(panels,12);',opt.after?'  relax305(panels,12);tension308(panels,opt);':'  tension308(panels,opt);relax305(panels,12);');
 }
 Function('V','surfaces','vectors','thigh','opt',code)(V,panels,vectors,thigh,opt);
 let peak=0;
 const walls={},hits=[];
 for(const s of panels){
  if(thigh.intersects(s))hits.push(s.name);
  walls[s.name]=s.world.concat(s.lining).map((v,i)=>{
   if(mode==='rotate')v.sub(offset).applyAxisAngle(axis,-1.23);
   peak=Math.max(peak,v.distanceTo(new V(...ref.walls[s.name][i])));
   return v.toArray();
  });
 }
 if(!opt)assert(peak<.000002,'Mounted replay drift '+peak);
 console.log(JSON.stringify({walls,hits,peak,opt}));
}
