const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const src=fs.readFileSync(__dirname+'/slide321.js','utf8');
assert(!src.includes('chr_'));
function fixture(side){
 const world=[],lining=[];
 for(let r=0;r<19;r++)for(let c=0;c<15;c++){
  const a=r*.24;
  world.push(new V(c*.002,-.065*Math.sin(a),side*.065*(1-Math.cos(a))));
  lining.push(world.at(-1).clone().add(new V(0,.001,0)));
 }
 const peer={pull321:new V(0,-1,0),edge321:0,world:world.map(v=>v.clone()),pattern:world.map(v=>v.clone())}; return {pull321:new V(0,-1,0),edge321:0,world,lining,pattern:peer.pattern,n:285,width:15,next:peer,prev:peer,route319:{axis:new V(0,0,side),gain:1}};
}
for(const side of [-1,1])for(const mode of ['clear','open','unloaded','hit','flip','opposed','warp','blocked']){
 const s=fixture(side),base=fixture(side);
 if(mode==='open')s.next=false;
 if(mode==='unloaded')s.route319=null;
 let calls=0;
 function state318({world,lining}){
  const length=(p,c)=>p.reduce((n,v,i)=>n+(i>=15&&i%15===c?v.distanceTo(p[i-15]):0),0);
  const warp=Math.abs(length(world,7)-length(base.world,7));
  const bad=calls++>0;
  return {x:world.map(v=>v.clone()),y:lining.map(v=>v.clone()),warp:bad&&mode==='warp'?1:warp,hits:+(bad&&mode==='hit'),flip:+(bad&&mode==='flip'),opposed:+(bad&&mode==='opposed')};
 }
 const run=Function('THREE','V','thigh','state318',src+';return slide321')(THREE,V,{intersects:()=>mode==='blocked',nearest303:()=>({normal:new V(0,1,0),depth:-.002})},state318);
 run(s);
 for(let i=0;i<s.n;i++){
  if(i<15||mode!=='clear'){
   assert(s.world[i].equals(base.world[i]));
   assert(s.lining[i].equals(base.lining[i]));
  }
  assert(Math.abs(s.world[i].distanceTo(s.lining[i])-.001)<1e-12);
  if(i%15)assert(Math.abs(s.world[i].distanceTo(s.world[i-1])-.002)<1e-12);
 }
 if(mode==='clear'){
  assert(s.world.at(-1).y<base.world.at(-1).y);
  assert(state318(s).warp<=.00005);
 }
}
console.log('Bilateral slide, pins, gauge, width and fallback tests passed');



const ring=Array.from({length:6},(_,i)=>{
 const s=fixture(1);
 for(const face of [s.world,s.lining,s.pattern])for(const p of face)p.x+=.03*i;
 delete s.pull321;delete s.edge321;
 return s;
});
for(let i=0;i<ring.length;i++){
 ring[i].next=ring[(i+1)%ring.length];
 ring[i].prev=ring[(i+ring.length-1)%ring.length];
}
const spread=Function('THREE','V','thigh','state318',src+';return spread321')(THREE,V,
 {intersects:()=>false,nearest303:()=>null},
 s=>({x:s.world.map(v=>v.clone()),y:s.lining.map(v=>v.clone()),warp:0,hits:0,flip:0,opposed:0}));
spread(ring);
for(const s of ring){
 const d=s.world.at(-1).distanceTo(s.next.world[270]);
 const rest=s.pattern.at(-1).distanceTo(s.next.pattern[270]);
 assert(Math.abs(d-rest)<=.00180001);
 assert(s.world[0].equals(s.pattern[0]));
}
assert(ring.some(s=>s.world[277].y<s.pattern[277].y));
console.log('Closed ring and final edge budget passed');
