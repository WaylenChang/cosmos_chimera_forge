const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const V=THREE.Vector3,M=THREE.Matrix4;
const cloth=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+'perf353/strip329.wasm'))).exports;
function build(room){
 const s=fs.readFileSync(root+room+'/studio.js','utf8');
 function part(a,b){
  const i=s.indexOf(a),j=s.indexOf(b,i);
  assert(i>=0&&j>i,a);return s.slice(i,j);
 }
 const code=part('window.batch98=(()=>{','\n})();')+'\n})();\n'+part('function groups94(','\n(()=>{')+
  part(room==='perf353'?'const trimStats353=':'function piping313(','// Relative tangential motion')+
  'const matrices=new Map(),blend=new M(),delta=new V(),u=new V();'+
  part(' function skin(piece,i){',' let outfit,pack86,drawn=false;')+
  'return {piping313,finish230,groups94,matrices}';
 const window={};
 return {...Function('window','crossOriginIsolated','THREE','M','V','cloth331',code)(window,true,THREE,M,V,cloth),window};
}
const a=build('release-326'),b=build('perf353');
function make(){
 const m=new THREE.SkinnedMesh(),g=m.geometry;
 m.skeleton=new THREE.Skeleton([new THREE.Bone(),new THREE.Bone()]);
 m.bindMatrix.makeRotationZ(.12);
 const points=[],ids=[],weights=[],ix=[];
 for(let i=0;i<144;i++){
  points.push(i%12*.01,-Math.floor(i/12)*.01,Math.sin(i)*.001);
  ids.push(0,1,0,0);weights.push(i/150,1-i/150,0,0);
  if(i>=12&&i%12)ix.push(i-13,i-12,i,i-13,i,i-1);
 }
 g.setIndex(ix);
 const p=new THREE.Float32BufferAttribute(points,3);
 g.setAttribute('position',p);g.setAttribute('normal',p.clone());
 g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(ids,4));
 g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(weights,4));
 return {m,g,p,rest:p.array.slice(),normal:p.array.slice(),group:{top:0,fabric:true,origin:new V(),q:new THREE.Quaternion()}};
}
const sets=[[make()],[make()]],timing=[0,0];
const pipes=sets.map(([piece],i)=>[a,b][i].piping313({t:{geo:piece.g},cut:piece.p,p:piece.p}));
for(let j=0;j<60;j++){
 for(const k of j%2?[0,1]:[1,0]){
  const engine=[a,b][k],batch=engine.window.batch98;
  const pieces=sets[k],piece=pieces[0],{m,g,p}=piece;
  m.skeleton.bones[1].matrixWorld.makeRotationX(j*.005);
  if(j===30)g.attributes.skinWeight.needsUpdate=true;
  engine.matrices.clear();
  assert(batch.accessories(pieces,engine.matrices,engine.groups94));
  for(let i=0;i<p.count;i++){
   p.setZ(i,.003*Math.sin(i+j));
   pipes[k].points[i].fromBufferAttribute(p,i);
  }
  const begin=performance.now();
  engine.finish230(piece,batch.layout.parts[0]);
  pipes[k].fit();
  timing[k]+=performance.now()-begin;
 }
 assert.deepStrictEqual(sets[0][0].p.array,sets[1][0].p.array);
 assert.deepStrictEqual(pipes[0].points,pipes[1].points);
 for(let i=0;i<144;i++)assert.deepStrictEqual(a.groups94(sets[0][0])[i].forward.elements,b.groups94(sets[1][0])[i].forward.elements);
}
console.log(timing,b.window.trimStats353);
assert.equal(b.window.trimStats353.fallback,0);
