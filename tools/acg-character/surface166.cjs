const THREE=require('./vendor/three.min.js'),V=THREE.Vector3;
const smooth26=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
const fs=require("fs"),assert=require("node:assert/strict");
const {results,tri,meshIds}=JSON.parse(fs.readFileSync(process.argv[2]));
const survey=fs.readFileSync(require('path').join(require('path').dirname(process.argv[2]),'../survey.js'),'utf8');
const detector=survey.slice(survey.indexOf(' const box='),survey.indexOf('  return panels=>'));
const inspect=Function('THREE','V','arms','tri',detector.replace(/  for\(const \[k,p\] of arms\)body.boneTransform[^;]+;/,'')+';return {inspect,root:surface()};');
// INSERT
const totals=[];
let peak=0;
for(const sample of results){
 const arms=new Map(sample.body.map(([id,...xyz])=>[id,new V(...xyz)]));
 const {inspect:test,root}=inspect(THREE,V,arms,tri);
 const hits=[],original=[];
 for(let i=0;i<4;i++){
  const panel=sample.panels[i],state=sample.material.find(m=>m.side===panel.side),f=i%2;
  assert(state);
  const points=panel.points.map(p=>new V(...p));
  const q={geo:{index:{array:meshIds[i][0]}},binding:{index:{array:meshIds[i][1]}},
    mesh:{geometry:{attributes:{position:{count:points.length,array:[],itemSize:3,getX:()=>0,getY:()=>0,getZ:()=>0}}},matrixWorld:new THREE.Matrix4(),boneTransform:(j,v)=>v.copy(points[j])}};
  original.push(test(root,q).length);
  const frame=state.grid??=(update(state).draw154);
  for(let j=0;j<2337;j++){
   const delta=frame[f][j].clone().sub(new V().fromArray(state.post[f],3*j));
   assert(points[j].distanceTo(new V().fromArray(state.post[f],3*j))<1e-5,'Panel order drift');
   peak=Math.max(peak,delta.length()*1000);
   points[j].add(delta);points[j+2337].add(delta);
  }
  hits.push(test(root,q).length);
 }
 totals.push([sample.motion,original,hits]);
 console.log(sample.motion,original.join('/'),hits.join('/'));
}
console.log('peak mm',peak);
if(process.argv[3]==='check'){assert(peak<1e-5);for(const [,a,b] of totals)assert.deepEqual(a,b)}
