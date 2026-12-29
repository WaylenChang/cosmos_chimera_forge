const assert=require('node:assert/strict'),fs=require('node:fs');
const V=require('../../vendor/three.min.js').Vector3;
const release=Function(fs.readFileSync('release324.js','utf8')+';return release324')();
function drive(a,b,slack=1,load=.002,normal=new V(0,1,0)){
 const nodes=[a,load,b].map((l,c)=>({r:1,c,x:new V(c,c,0),slip322:{load:l,normal}}));
 const f=new V();
 release(nodes,(_,c)=>c,nodes[1],slack,1,f,new V());
 assert(Math.abs(f.dot(normal))<1e-10);
 return f.x;
}
assert(drive(.002,0)>0);
assert.equal(drive(.002,0),-drive(0,.002));
assert.equal(drive(.002,.002),0);
assert.equal(drive(.002,0,0),0);
assert.equal(drive(.002,0,1,0),0);
assert.equal(drive(.002,0,1,.001,new V(1,0,0)),0);
console.log('Pressure, symmetry, tangency and unloading passed');
