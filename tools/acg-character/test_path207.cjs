const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3,W=57,N=W*41;
const smooth26=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
function factory(folder){
 const source=fs.readFileSync(path.join(folder,'studio.js'),'utf8');
 function part(a,b){
  const i=source.indexOf(a),j=source.indexOf(b,i);
  assert(i>=0&&j>i);
  return source.slice(i,j);
 }
 return Function('THREE','V','W','N','smooth26','rest','draw154','panels','joints','segments',
   part('function sleevePaths(','// Restore grain length')+
   part('function weave158(','function sleeveMaterial(')+
   part(' const planes162=',' function bridge(x,f,i)')+
   part(' let ready=false; const ',' const bend164=')+
   'routed162=true;return {paths,planes162,weave};');
}
const make=[factory(process.argv[2]),factory(process.argv[3])];
const rest=[0,1].map(f=>Array.from({length:N},(_,i)=>{
 const r=Math.floor(i/W);
 return new V((i%W-28)*.005,1.36-r*.006,(f?1:-1)*.054*Math.sin(Math.PI*r/40));
}));
const m=new THREE.Matrix4();
const panels=rest.map(face=>({refs:face.map(()=>({m}))}));
const joints=[[-.14,1.30,0],[0,1.30,0],[.12,1.34,.03]].map(a=>({at:new V(...a)}));
const segments=[0,1].map(i=>{
 const origin=joints[i].at,axis=joints[i+1].at.clone().sub(origin);
 return {i,origin,axis,inv:1/axis.lengthSq()};
});
let seed=103;
function jitter(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed/4294967296-.5)*.009}
const initial=rest.map(face=>face.map(p=>p.clone().add(new V(jitter(),jitter(),jitter()))));
const runs=make.map(build=>{
 const points=initial.map(face=>face.map(v=>v.clone()));
 const {paths,planes162,weave}=build(THREE,V,W,N,smooth26,rest,points,panels,joints,segments);
 for(let f=0;f<2;f++)for(let i=0;i<N;i++){
  const plane=planes162[f][i];
  plane.set(0,0,f?1:-1);plane.bound=i<W*6?.002:-1;
 }
 if(paths.toString().includes("line207"))weave("line207",true);
 return {points,paths};
});
const selection=Array.from({length:W},(_,i)=>i%3===1);
for(const [hinge,mask] of [[false,null],[true,selection],[true,null],[false,null]]){
 for(const r of runs)r.paths(hinge,mask);
 for(let f=0;f<2;f++)for(let i=0;i<N;i++){
  const p=runs[0].points[f][i],q=runs[1].points[f][i];
  assert(p.equals(q),'Mismatch at '+[f,i,p.distanceTo(q)]);
 }
 console.log('Exact',hinge,!!mask,N*2);
}
