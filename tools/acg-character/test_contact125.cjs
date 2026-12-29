const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js');
const source=fs.readFileSync(__dirname+'/contact125.js','utf8');
const [skirt,correct]=new Function('THREE','smooth26',source+'\nreturn [skirt125,contact125]')(THREE,(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b));
const V=THREE.Vector3,W=57,N=41*W;
const points=[];
for(let row=0;row<21;row++)for(let j=0;j<128;j++){
 const a=j*Math.PI/64;
 points.push(.24*Math.sin(a),.6+.02*row,.24*Math.cos(a));
}
const mesh={name:'Knife pleat',userData:{},visible:true,matrixWorld:new THREE.Matrix4(),
 geometry:{attributes:{position:new THREE.Float64BufferAttribute(points,3)}},boneTransform:(i,v)=>v};
const support=skirt({meshes:[{mesh}]});
const d=new V();
support.update();
support.contact(new V(.21,.72,0),d);
assert.ok(d.x>.01&&d.x<=.023&&d.y===0&&Math.abs(d.z)<1e-6);
for(const p of [new V(.3,.7,0),new V(.2,1.3,0)]){
 support.contact(p,d);assert.equal(d.length(),0);
}
const panels=[-1,1].map(side=>{
 const raw=[];
 for(let i=0;i<N*2;i++){
  const r=Math.floor(i%N/W),c=i%W;
  raw.push(.2+.01*Math.sin(r/5),1-.007*r,.003*(c-30)+side*.004*(1-r/40)+(i>=N?.001:0));
 }
 const position=new THREE.Float64BufferAttribute(raw,3);
 const base=Array.from({length:N},()=>new V()),p=base.map(()=>new V());
 const refs=Array(2*N).fill({m:new THREE.Matrix4(),inv:new THREE.Matrix3()});
 return {base,p,raw,refs,position,read(){for(let i=0;i<N;i++)p[i].copy(base[i].fromBufferAttribute(position,i))}};
});
const apply=correct(panels.map(({position})=>({source:{attributes:{position}}})),panels);
for(const target of [support,null,support]){
 if(target&&target===support&&!mesh.visible)support.update();
 for(const panel of panels)panel.position.array.set(panel.raw);
 apply(target);
 for(const {position,raw} of panels)for(let i=0;i<N;i++){
  const a=new V().fromBufferAttribute(position,i),b=new V().fromBufferAttribute(position,i+N),p=new V().fromArray(raw,3*i);
  assert.ok(Math.abs(a.distanceTo(b)-.001)<1e-10);
  if(i%W<=14||i<11*W||!mesh.visible||!target)assert.ok(a.equals(p));
  if(i>=40*W)assert.ok(a.equals(new V().fromBufferAttribute(panels[0].position,i)));
  if(i===40*W+52&&mesh.visible&&target)assert.ok(a.x>p.x+.005);
  assert.equal(a.y,p.y);
 }
 mesh.visible=false;
}
console.log('Pressure direction, release, support, seam, thickness and vertical motion passed');
