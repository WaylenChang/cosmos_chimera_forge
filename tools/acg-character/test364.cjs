const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const V=THREE.Vector3,M=THREE.Matrix4,W=57,N=41*W;
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const candidate=process.argv.includes('--377')?'perf377':'perf375';
const current=process.argv.includes("--375")||candidate==='perf377';
const api=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+(current?candidate:'perf364')+'/strip329.wasm'))).exports;
function player(room,silk){
 const src=fs.readFileSync(root+room+'/studio.js','utf8');
 const start=src.indexOf(room==='perf364'?'const waistRows357=':'function sleevePanels(');
 const end=src.indexOf('function motion88(',start);
 const i=src.indexOf('  for(const [f,{position,refs,base}] of panels.entries())');
 const j=src.indexOf('\n   }\n  }',src.indexOf('position.setXYZ(j,',i))+10;
 assert(start>0&&end>start&&i>0&&j>i);
 const code=src.slice(start,end).replace('return sleeveMaterial(silk,panels,view);','return panels;');
 const loft=src.slice(src.lastIndexOf('function loft156('),src.indexOf('\n}',src.lastIndexOf('function loft156('))+2);
 const env={sleeveStats335:{rows:0,panels364:0,panels375:0}};
 return Function('THREE','window','cloth331','silk','V','W','N',[
 'const smooth26=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);',loft,code,
 'const panels=sleevePanels(silk,{}),sheets=[],u=new V(),d=new V(),air=new V(),wind=new V();',
 'const thickness172=silk.map(({source:{attributes:{position:p}}})=>Array.from({length:N},(_,i)=>new V().fromBufferAttribute(p,i).distanceTo(new V().fromBufferAttribute(p,i+N))+loft156(Math.floor(i/W),i%W)));',
 'return {env:window,panels,write(draw154,dirs172){',src.slice(i,j),'}}'
 ].join('\n'))(THREE,env,api,silk,V,W,N);
}
const sk=new THREE.Skeleton(Array.from({length:10},()=>new THREE.Bone()));
function fixture(){
 return Array.from({length:2},(_,f)=>{
  const mesh=new THREE.SkinnedMesh();mesh.skeleton=sk;
  mesh.bindMatrix.makeRotationZ(.18+f);mesh.bindMatrixInverse.copy(mesh.bindMatrix).invert();
  const geo=mesh.geometry;
  const position=new THREE.Float32BufferAttribute(Array.from({length:6*N},(_,i)=>Math.sin(.006*i+f)),3);
  geo.setAttribute('position',position);
  const ids=new Uint16Array(8*N),weights=new Float32Array(8*N);
  for(let i=0;i<2*N;i++){
   ids[4*i]=i%10;ids[4*i+2]=(i+1)%10;
   weights[4*i]=i/(2*N);weights[4*i+2]=1-weights[4*i];
  }
  geo.setAttribute('skinIndex',new THREE.BufferAttribute(ids,4));
  geo.setAttribute('skinWeight',new THREE.BufferAttribute(weights,4));
  return {mesh,geo,source:{attributes:{position:position.clone()}}};
 });
}
const a=player('release-326',fixture()),b=player(current?candidate:'perf364',fixture());
for(let t=0;t<7;t++){
 sk.bones.forEach((q,i)=>q.matrixWorld.makeRotationY(.07*i+.05*t).setPosition(.02*t,i*.01,.025));
 for(const player of [a,b]){
  const pose=current?new Map():{};for(const p of player.panels)p.read(pose);
 }
 for(let f=0;f<2;f++){
  const x=a.panels[f],y=b.panels[f];
  assert.deepStrictEqual(x.base,y.base);
  for(let i=0;i<2*N;i++){
   assert.deepStrictEqual(x.refs[i].m.elements,y.refs[i].m.elements);
   assert.deepStrictEqual(x.refs[i].inv.elements,y.refs[i].inv.elements);
  }
 }
 const draw=a.panels.map(p=>p.base.map(v=>v.clone().addScalar(.001)));
 const dirs=draw.map(face=>face.map((v,i)=>i?v.clone().normalize():new V()));
 a.write(draw,dirs);b.write(draw,dirs);
 for(let f=0;f<2;f++)assert.deepStrictEqual(a.panels[f].position.array,b.panels[f].position.array);
}
assert.equal(b.env.sleeveStats335[current?'panels375':'panels364'],14);
console.log(b.env.sleeveStats335);
