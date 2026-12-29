const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const wasm=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+'perf351/strip329.wasm'))).exports;
const env={};
function build(room){
 const src=fs.readFileSync(root+room+'/studio.js','utf8');
 const a=src.indexOf(' function clothStep174('),b=src.indexOf('function waistPanels(');
 const code=src.slice(a,room==='perf351'?src.indexOf('const module330='):b)+src.slice(b,src.indexOf('// Project each material path',b));
 return Function('THREE','cloth331','window','skirtFinish',code.replace('  ready=true;\n  for(const q of nodes)q.shift','  window.states.push(nodes);ready=true;\n  for(const q of nodes)q.shift')+'return waistPanels()')(THREE,wasm,env,()=>()=>{});
}
function piece(part,offset){
 const m=new THREE.SkinnedMesh(),pos=[],weights=[],ids=[];
 m.name=part;m.userData.studyPart=part;
 m.skeleton=new THREE.Skeleton([new THREE.Bone(),new THREE.Bone()]);
 for(let j=0;j<10;j++)for(let i=0;i<32;i++){
  const t=(i+.3)*Math.PI/16;
  pos.push(Math.sin(t)*(.1+offset+j*.009),1.071-j*.03,Math.cos(t)*(.1+offset+j*.009));
  weights.push(j/10,1-j/10,0,0);ids.push(0,1,0,0);
 }
 const geo=m.geometry;
 geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
 geo.setAttribute('skinWeight',new THREE.Float32BufferAttribute(weights,4));
 geo.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(ids,4));
 return {m,geo,source:geo.clone()};
}
const engines=['release-326','perf351'].map(build);
const sets=engines.map(()=>[piece('Red skirt',0),piece('Over skirt',.012),piece('Apron',.017)]);
const times=[0,0],initial=[0,0],frames=[];
for(let j=0;j<120;j++){
 for(const k of j%2?[0,1]:[1,0]){
  const targets=sets[k];
  for(const {m,geo,source} of targets){
   geo.attributes.position.array.set(source.attributes.position.array);
   m.skeleton.bones[0].matrixWorld.makeRotationX(.035*Math.sin(j));
   m.skeleton.bones[1].matrixWorld.makeTranslation(.01*j,.008*Math.sin(j),0);
  }
  env.states=[];
  const legs={frame318(){},slide318(q,t,gap,base){
   if(q.c%4!==0)return;
   q.x.z+=.00005*t;q.loaded318=true;
   if(q.slip322){
    q.slip322.normal.set(0,0,1);q.slip322.load+=.00005;
    if(base)q.slip322.base.copy(base.velocity322);
   }
  }};
  const begin=performance.now();
  engines[k](targets,j<30?[0,1/30,1/60,.017,1/30][j%5]:1/30,legs);
  (j>=30?times:initial)[k]+=performance.now()-begin;
  frames[k]=env.states.flatMap(group=>group.flatMap(q=>[...q.x.toArray(),...q.v.toArray(),...(q.slip322?.u.toArray()||[])]));
 }
 assert(frames[0].length>10000);
 assert.deepStrictEqual(frames[0],frames[1]);
 for(let i=0;i<3;i++)assert.deepStrictEqual(sets[0][i].geo.attributes.position.array,sets[1][i].geo.attributes.position.array);
}
console.log({initial,times,stats:env.waistStats351});
assert.equal(env.waistStats351.shared,240);
