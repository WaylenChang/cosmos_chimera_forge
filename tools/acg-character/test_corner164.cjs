// Unit test the actual generated integrator and its free corner mode with
// a prescribed pivot. Rendering cadence must not change a substep sequence.
const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js');
const code=fs.readFileSync(process.argv[2],'utf8');
function part(a,b) {
 const i=code.indexOf(a),j=code.indexOf(b,i+1);
 assert(i>=0 && j>i,a);
 return code.slice(i,j);
}
const make=Function('THREE',part('function solveFabric(', '// Drive the detailed pleats')+`
const V=THREE.Vector3,gravity154=new V(0,-1,0),free=[],R=11,C=14,W=57,N=41*W;
const index=(r,c)=>(7+r*3)*W+c*4;
const rest=[Array.from({length:N},(_,i)=>new V((i%W-56)*.006,(40-Math.floor(i/W))*.012,0))];
const sheets=Array.from({length:2},()=>Array.from({length:R+1},()=>Array.from({length:C+1},()=>({x:new V()}))));
`+part(' const bend164=', ' const hinge163=')+`
let tick=0;
function advance(steps,reset=false){
 const h=1/120;
 solveFabric({fixed:[],free:particles164,links:[],h,steps,reset,drag:5.76,
  support(){
   if(!reset)tick++;
   const x=tick<60?.12*(1-Math.cos(tick*Math.PI/30)):0;
   for(const sheet of sheets)for(const row of sheet)for(const q of row)q.x.set(x,0,0);
  },
  air:(q,v)=>v.setScalar(0),constrain(pass){bendMode164(reset,pass,h)}
 });
 if(reset)tick=0;
 return [...bend164.x.toArray(),...bend164.v.toArray(),...axis164.toArray()];
}
return advance;
`);
const run=block=>{
 const advance=make(THREE),rows=[];
 const start=advance(84,true);
 for(let k=0;k<120;k++){
  for(let i=0;i<4;i+=block)advance(block);
  const row=advance(0);
  assert.deepEqual(advance(0),row);
  assert(row.every(Number.isFinite));
  assert(Math.abs(Math.hypot(...row.slice(6))-1)<1e-12);
  rows.push(row);
 }
 assert.deepEqual(advance(84,true),start);
 return rows;
};
const trace=run(4);
assert.deepEqual(run(1),trace);
assert.deepEqual(run(2),trace);
const swing=Math.max(...trace.slice(14).map(q=>Math.abs(q[0])));
const tail=Math.abs(trace.at(-1)[0]);
assert(swing>.001 && tail<.001);
console.log({swing,tail});
