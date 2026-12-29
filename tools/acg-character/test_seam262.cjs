const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const src=fs.readFileSync(process.argv[2],'utf8');
const a=src.indexOf('  // One shared degree of freedom'),b=src.indexOf('\n }',a);
assert(a>0&&b>a);
const apply=Function('draw154','pull166','W','N','push166',src.slice(a,b));
const V=THREE.Vector3,W=57,N=41*W;
for(const sign of [1,-1,0.35]){
 const grid=[0,1].map(()=>Array.from({length:N},(_,i)=>new V(.003*(i%W),.012*Math.floor(i/W),.015)));
 const pulls=[0,1].map(f=>grid[f].map((_,i)=>new V(.001*Math.sin(i),.003*Math.cos(i),.004).multiplyScalar(f?sign:1)));
 const before=grid.map(p=>p.map(x=>x.clone()));
 apply(grid,pulls,W,N,new V());
 for(let i=0;i<N;i++){
  const expected=pulls[0][i].clone().add(pulls[1][i]).multiplyScalar(.5);
  if(i<W)assert.deepStrictEqual(grid[0][i],grid[1][i]);
  for(let f=0;f<2;f++){
   const step=grid[f][i].clone().sub(before[f][i]);
   assert(step.distanceTo(i<W?expected:i<N-W?pulls[f][i]:new V())<1e-12);
  }
 }
}
console.log('Shared seam, opposing forces, unequal corrections, free and fixed rows passed');
