const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3,W=57,N=W*41;
const src=fs.readFileSync(path.join(__dirname,'transport181.js'),'utf8').replaceAll('\r\n','\n');
assert(fs.readFileSync(process.argv[2],'utf8').replaceAll('\r\n','\n').includes(src));
const make=Function('V','W','N','rest','draw154','clear',src+';return transport181;');
function check(turn,blocked){
 const rest=[0,1].map(f=>Array.from({length:N},(_,i)=>new V(.005*(i%W),.005*Math.floor(i/W),f)));
 const faces=rest.map(face=>face.map(p=>p.clone()));
 const axis=new V(1,2,3).normalize();
 for(const face of faces)for(const [i,p] of face.entries()){
  const r=Math.floor(i/W);
  if(face===faces[0]&&r>0&&r<=7)p.y*=.25;
  p.applyAxisAngle(axis,turn);
 }
 const copy=faces.map(face=>face.map(p=>p.clone()));
 const run=make(V,W,N,rest,faces,p=>{if(blocked)p.addScalar(.01)});
 if(blocked)faces[0][5*W].z+=.1;
 const prior=faces[0].map(p=>p.clone());
 run();
 for(const [f,face] of faces.entries())for(let c=0;c<W;c++){
  let length=0;
  for(let i=W+c;i<N;i+=W)length+=face[i].distanceTo(face[i-W]);
  if(blocked&&f===0&&c===0){
   for(let i=c;i<N;i+=W)assert(face[i].equals(prior[i]));
  }else assert(Math.abs(length-.2)<1e-9);
  for(const i of [c,N-W+c])assert(face[i].equals(copy[f][i]));
  if(!blocked&&f===0)assert(face[8*W+c].distanceTo(face[7*W+c])<.016);
 }
 assert.deepEqual(faces[1],copy[1]);
}
for(const turn of [0,.3,1,2.2,3.1])for(const blocked of [false,true])check(turn,blocked);
console.log('Transport invariants passed for 10 rotated, stretched and blocked sheets');
