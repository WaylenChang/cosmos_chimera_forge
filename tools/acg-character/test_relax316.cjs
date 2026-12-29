const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const solve=Function('THREE',fs.readFileSync(__dirname+'/relax316.js','utf8')+';return relax316')(THREE);
for(const kind of ['clear','blocked','fallback','elastic','rotated']){
 const q=[new V(),new V(.03,0,0),new V(0,-.2,0),new V(.03,-.2,0)];
 const b=q.map(p=>p.clone().add(new V(0,0,.002)));
 const spin=[new V(0,0,-.1),new V(0,0,.1)];
 const twist=p=>p.map((v,i)=>v.clone().sub(q[i%2]).applyAxisAngle(new V(0,0,1),spin[i%2].z).add(q[i%2]));
 const x=twist(q),y=twist(b);
 if(kind==='rotated'){
  const axis=new V(2,1,3).normalize();
  for(const p of [...x,...y,...q,...b])p.applyAxisAngle(axis,1).add(new V(1,2,3));
  spin.forEach(v=>v.applyAxisAngle(axis,1));
 }
 const s={world:x,lining:y,pattern:q,innerCut:b,width:2,n:4,fabric:{give:kind==='elastic'},t:{geo:{index:{array:[0,1,2,2,1,3]}}}};
 const before=JSON.stringify(s);
 let calls=0;
 solve(s,spin,()=>kind==='blocked'||(kind==='fallback'&&calls++>0));
 if(['clear','rotated'].includes(kind)){
  for(let i=0;i<4;i++){
   assert(x[i].distanceTo(q[i])<1e-12);
   assert(y[i].distanceTo(b[i])<1e-12);
  }
 }else assert.equal(JSON.stringify(s),before);
}
console.log('Paired rigid rotation, collision fallback and compliant support passed');
