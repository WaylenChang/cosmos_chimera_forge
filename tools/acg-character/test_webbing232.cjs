const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const V=THREE.Vector3,src=fs.readFileSync(process.argv[2],'utf8');
function part(a,b){
 const i=src.indexOf(a),j=src.indexOf(b,i);
 assert(i>=0&&j>i);return src.slice(i,j);
}
const body=part('function webbing232(','// Two material spans');
assert(!/chr_|\.clip|\.motion|bob85|bob88/.test(body));
const asset={outfit:new Map([['pack','original']])};
const create=Function('THREE','asset','const waistPanels=()=>()=>{};'+part('function clothStep174(','function skirtMaterial(')+body+'return cloth86;')(THREE,asset);
const make=side=>{
 const p=new THREE.BufferAttribute(new Float64Array(854*3),3);
 const rows=Array.from({length:61},(_,j)=>{
  const ring=Array.from({length:14},(_,k)=>{
   const i=j*7+k%7+(k>=7?427:0),v=new V(side*.1+(k%7-3)*.003,1+j*.01,.14+(k>=7?.002:0));
   p.setXYZ(i,v.x,v.y,v.z);
   v.axis=new V(0,0,1);return {i,v,mix:(k%7)/6};
  });
  return {ring,n:new V(0,0,1),rails:[{active:j>0&&j<46,d:.001},{d:.002}]};
 });
 return {p,rows,side};
};
const bands=[make(-1),make(1)];
function pose(sim,time,dt){
 sim.advance(dt);
 for(const {p,rows,side} of bands){
  sim.fit(side,rows,p,new THREE.Matrix4().makeTranslation(-.05*time,0,0));
  const h=sim.sides[side>0?1:0];
  for(const [i,q] of h.strap.nodes.entries()){
   assert(q.shift.length()<=q.reach+1e-10);
   assert(Math.abs(q.shift.dot(q.normal))<1e-10);
   if(i>=20&&i<=44)assert(sim.rail(side,i-20,true).equals(q.shift));
   if(q.pin)assert(q.shift.length()<1e-12);
  }
 }
}
function compare(a,b){
 for(let i=0;i<47;i++)for(const s of [-1,1])assert(a.rail(s,i,false).distanceTo(b.rail(s,i,false))<1e-10);
}
const a=create(),b=create();
pose(a,0,-1);pose(b,0,-1);
assert(a.sides[0].load.y<0);
for(let i=1;i<=30;i++){
 pose(a,i/30,1/30);
 for(let j=1;j<=4;j++)pose(b,(4*i-4+j)/120,1/120);
 compare(a,b);
}
pose(a,1,0);compare(a,b);
asset.outfit.set('pack','off');a.advance(0);
asset.outfit.set('pack','original');pose(a,1,0);pose(b,1,-1);compare(a,b);
console.log('Both straps passed fixed ends, gravity, tangent, pad, clock and remount checks');
