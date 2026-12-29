const assert=require('node:assert/strict'),fs=require('node:fs');
const V=require('../../vendor/three.min.js').Vector3;
const code=fs.readFileSync(__dirname+'/unfold320.js','utf8');
assert(!code.includes('chr_'));
function panel(){
 const world=[],lining=[],fans=Array.from({length:16},()=>[]);
 for(let i=0;i<16;i++){
  world.push(new V(i%4*.01,Math.floor(i/4)*.01,0));
  lining.push(world[i].clone().add(new V(0,0,i===5||i===6?-.0001:.0001)));
  if(i%4<3&&i<12){
   for(const f of [{i,j:i+1,k:i+4,sign:1},{i:i+1,j:i+5,k:i+4,sign:1}]){
    for(const k of [f.i,f.j,f.k])fans[k].push(f);
   }
  }
 }
 return {world,lining,fans,n:16,width:4,pattern:world.map(p=>p.clone()),innerCut:world.map(p=>p.clone().setZ(.0001)),gap:Array(16).fill(.0001),next:true};
}
for(const mode of ['clear','blocked','rollback','open']){
 const s=panel(),ref=panel();
 if(mode==='open')s.next=false;
 let calls=0;
 const solve=Function('V','thigh',code+';return unfold320')(V,{intersects:()=>++calls===1?mode==='blocked':mode==='rollback'});
 solve(s);
 for(let i=0;i<s.n;i++){
  assert(Math.abs(s.world[i].distanceTo(s.lining[i])-.0001)<1e-12);
  if(i<4||mode!=='clear'){
   assert(s.world[i].equals(ref.world[i]));
   assert(s.lining[i].equals(ref.lining[i]));
  }
 }
 if(mode==='clear'||mode==='rollback')assert.equal(calls,2);
 if(mode==='clear')assert(s.lining.some((p,i)=>!p.equals(ref.lining[i])));
}
console.log('Pinned row, gauge, contact exclusion, rollback and open panel passed');
