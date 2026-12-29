// Run the 416 invariants against the actual new kernel as well as release
// and extreme-bend cases. Reuse the original test pattern unchanged.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const file=path.join(__dirname,'test416.cjs');
let code=fs.readFileSync(file,'utf8');
for(const [oldName,current] of [
 ['kernels416/grid416.wasm','kernels419/grid419.wasm'],
 ['k.waist416','k.waist419'],['k.silk416','k.silk419'],
 ['w,.012,init);','w,.012,init,-1);'],
 ['416 layout guards','419 layout guards']
]){
 assert(code.includes(oldName));
 code=code.replaceAll(oldName,current);
}
code=code.replace('assert(q.every(Number.isFinite));',`
 assert(q.every(Number.isFinite));
 const inward=new Float64Array(k.memory.buffer,k.inward419(1,-1),6*n);
 for(let j=0;j<inward.length;j+=3)
  assert(Math.abs(Math.hypot(inward[j],inward[j+1],inward[j+2])-1)<1e-8);
`);
code=code.replace('assert.deepEqual(pose(.49,.01,0),free);',`
 assert.deepEqual(pose(.49,.01,0),free);
 const advance=(y,z,dt)=>{
  hips.set([.096,.873,0,.096,y,z,-.096,.873,0,-.096,.49,.01]);
  p.set(rest);
  k.waist419(0,n,w,.012,0,dt);
  assert(p.every(Number.isFinite));
  assert.deepEqual(p.slice(0,w*3),rest.slice(0,w*3));
  return p.slice();
 };
 assert.deepEqual(advance(1.005,.35,1/30),raised);
 const first=advance(.49,.01,1/30);
 assert.deepEqual(advance(.49,.01,0),first);
 for(let i=0;i<32;i++)advance(.49,.01,1/30);
 const last=advance(.49,.01,1/30);
 assert(last[3*(n-7)+1]<first[3*(n-7)+1]);
 assert.deepEqual(advance(.49,.01,-1),free);
`);
Function('require','__dirname',code)(require,__dirname);
