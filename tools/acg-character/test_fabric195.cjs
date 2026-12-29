const fs=require('node:fs'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const src=fs.readFileSync(process.argv[2],'utf8');
function section(start,end){
 const a=src.indexOf(start),b=src.indexOf(end,a+start.length);
 assert(a>=0&&b>a,start);
 return src.slice(a,b);
}
const fabric=section('function clothStep174(','function skirtMaterial(');
const solve=Function('THREE',fabric+';return solveFabric')(THREE);
const skirt=section('function skirtMaterial(','function sleevePaths(');
const silk=section('function sleeveMaterial(','function motion88(');
for(const material of [silk,skirt]){
 assert.equal(material.match(/solveFabric\(\{/g).length,1);
 assert.equal(material.match(/clothStep174\(dt,/g).length,1);
 assert.doesNotMatch(material,/chr_|\.clip\b|\.motion\b/);
}
assert.doesNotMatch(src,/sleeve33\(|cloth\.drop\(swing\)|function turnEdge\(|physics97\.sleeve\(/);
function simulate(dt,moving){
 const anchor={pin:true,start:new V(),end:new V(),x:new V()};
 const q={pin:false,x:new V(0,-.25,0),last:new V(),v:new V()};
 const links=moving?[{a:anchor,b:q,len:.25,gain:1}]:[];
 let t=0;
 for(const steps of dt){
  anchor.start.copy(anchor.x);t+=steps;
  anchor.end.set(moving?t*.001:0,0,0);
  solve({fixed:[anchor],free:[q],links,steps,h:1/120,reset:false,drag:0,
   air:(q,out)=>out.setScalar(0),support:()=>{},constrain:()=>{}});
  if(moving)assert(Math.abs(q.x.distanceTo(anchor.x)-.25)<1e-12);
 }
 return q;
}
const fall=simulate([1],false),gravityStep=9.81/(120+1.5); // implicit linear drag
assert(Math.abs(fall.x.y+.25+gravityStep/120)<1e-13);
assert(Math.abs(fall.v.y+gravityStep)<1e-13);
const a=simulate(Array(30).fill(4),true),b=simulate(Array(120).fill(1),true);
assert(a.x.distanceTo(b.x)<1e-10&&a.v.distanceTo(b.v)<1e-10);
assert(a.x.x>0&&Math.abs(a.x.x-.12)>.00001);
if(src.includes('const rearStation=')){
 const build=section(' const fixed=[],free=[],links=[];\n const index=(r,c)=>',' const a=new V(),b=new V(),d=new V(),u=new V(),air=new V()');
 const rest=[0,1].map(f=>Array.from({length:2337},(_,i)=>new V(i%57*.005,-Math.floor(i/57)*.006,.02*f)));
 const grid=Function('V','rest','const W=57,C=14;'+section(' const startRow=7,R=',' const rest=silk.map(')+build+';return {sheets,fixed,free,links}')(V,rest);
 const {sheets,fixed,free,links}=grid;
 if(src.includes('const mean223=')){
  const all=fixed.concat(free),area=all.reduce((total,q)=>total+q.area,0);
  assert(Math.abs(area-2*56*.005*33*.006)<1e-12);
  assert(fixed.every(q=>q.inv===0));
  assert(free.every(q=>q.inv>0&&Math.abs(q.inv*q.area-area/all.length)<1e-12));
  const interior=sheets[0][5][7],hem=sheets[0][11][7];
  assert(Math.abs(interior.area-hem.area)<1e-12);
  assert(Math.abs(sheets[0][5][14].area*2-interior.area)<1e-12);
  const start=src.indexOf(' const u220='),end=src.indexOf(' function damp214(',start);
  assert(start>0&&end>start);
  const hinge=Function('V',src.slice(start,end)+'return hinge220;')(V);
  const pts=[interior,hem,sheets[0][5][14]];
  pts.forEach((q,i)=>{q.x.set(i*.02,i===1?.01:0,0);q.v.set(-q.x.y,q.x.x,0);});
  const initial=pts.map(q=>q.v.clone());
  hinge(...pts,.9,true);
  pts.forEach((q,i)=>assert(q.v.distanceTo(initial[i])<1e-12));
  pts[2].v.y+=.1;
  const sum=f=>pts.reduce((s,q)=>s.addScaledVector(f(q),q.area),new V());
  const moment=()=>sum(q=>q.x.clone().cross(q.v));
  const linear=()=>sum(q=>q.v);
  const energy=()=>pts.reduce((e,q)=>e+q.area*q.v.lengthSq(),0);
  const w=moment(),p=linear(),e=energy(),com=sum(q=>q.x);
  hinge(...pts,.8,true);
  assert(w.distanceTo(moment())<1e-12&&p.distanceTo(linear())<1e-12&&energy()<e);
  hinge(...pts,.2,false);
  assert(com.distanceTo(sum(q=>q.x))<1e-12);
  console.log('Area, shared hem mass, rigid spin and weighted momentum passed');
 }
 assert.equal(fixed.length,38);
 assert.equal(free.length,307);
 assert.equal(new Set([...fixed,...free]).size,345);
 for(let c=0;c<=14;c++)assert.equal(sheets[0][11][c],sheets[1][11][c]);
 for(const s of sheets)for(let r=0;r<=11;r++){
  const p=s[r][0];
  assert.equal(p.pin,r<=4);
  if(!p.pin)assert(links.some(({a,b})=>a===p||b===p));
 }
 assert(!src.includes('rearReturn()'));
}
console.log('Shared integration, support, gravity, time partition and sleeve topology passed');
