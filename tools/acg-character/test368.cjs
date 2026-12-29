const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const V=THREE.Vector3,root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const large=process.argv.includes('--370');
const wasm=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+'perf368/strip329.wasm'))).exports;
function prepared(name){
 const src=fs.readFileSync(root+name+'/studio.js','utf8');
 function block(a,b){
  const start=src.indexOf(a),end=src.indexOf(b,start);
  assert(start>=0&&end>start);return src.slice(start,end);
 }
 const code=(name!=='release-326'?block('function skin341(','function skirt56('):'')+
  block(name==='perf370'?'const leg370=':'function thigh301(view){','function mount314(');
 const env={armSurface196:g=>g.index.array};
 return {make:Function('THREE','window','cloth331',code+';return thigh301')(THREE,env,wasm),env};
}
const [base,trial]=['release-326',large?'perf370':'perf368'].map(prepared);
let seed=368;
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296-.5);
function rig(side){
 const body=new THREE.SkinnedMesh(),g=body.geometry;
 body.userData.fittingOnlyLayer='body';
 const bones=[new THREE.Bone(),new THREE.Bone()];
 bones[0].name='LeftUpperLeg';bones[1].name='RightUpperLeg';
 body.skeleton=new THREE.Skeleton(bones);
 const pos=[],weights=[],ids=[],ix=[];
 for(let i=0;i<720;i++){
  pos.push(rand()*.26,.8+rand()*.25,rand()*.25);
  const k=(i%9)/10;
  weights.push(k,1-k,0,0);ids.push(0,1,0,0);ix.push(i);
 }
 ix.push(0,1,2,0,1,2);
 if(large)while(ix.length<53304*3)ix.push(0,1,2);
 g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
 g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(ids,4));
 g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(weights,4));g.setIndex(ix);
 body.matrixWorld.makeRotationY(side*.03);
 const view={meshes:[{mesh:body}]};
 return {body,bones,control:base.make(view),candidate:trial.make(view)};
}
const rigs=[rig(-1),rig(1)];
const n=285,indices=new Uint16Array(6*n);
for(let i=0;i<indices.length;i++)indices[i]=i%(2*n);
const wall=()=>Array.from({length:n},()=>new V(rand()*.3,.8+rand()*.29,rand()*.3));
const s={world:wall(),lining:wall(),n,t:{geo:{index:{array:indices}}}};
let total=0,miss=0;
for(let frame=0;frame<(large?3:30);frame++){
 const {control,candidate,bones,body}=rigs[frame%2];
 for(const [i,bone] of bones.entries())bone.matrixWorld.makeRotationZ(i*.07+frame*.003).setPosition(.01*rand(),0,.02*rand());
 body.geometry.attributes.position.setZ(1,.02*rand());
 control.update();candidate.update();
 for(let f=0;f<3;f++){
  const face={...s,world:f===1?s.world.map(v=>v.clone().addScalar(2)):s.world,
    lining:f===2||f===1?s.lining.map(v=>v.clone().addScalar(1)):s.lining};
  const hits=control.count317(face);
  assert.equal(candidate.count317(face),hits);
  assert.equal(candidate.intersects(face),control.intersects(face));
  total+=hits;if(!hits)miss++;
 }
 if(frame%3)for(let k=0;k<9;k++){
  const point=s.world[frame+k];
  assert.deepStrictEqual(candidate.nearest303(point,.025),control.nearest303(point,.025));
 }
}
const stats=trial.env.thighStats368;
assert(total>0&&miss>=(large?3:30)&&stats.trees===(large?2:20)&&stats.builds===(large?3:30)&&stats.checks===(large?18:180)&&stats.slow===0);
console.log({total,miss,stats});
