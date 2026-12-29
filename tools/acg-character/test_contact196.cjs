const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const armContact=Function(fs.readFileSync(path.join(__dirname,process.env.ORDERED?'ordered197.js':'armContact196.js'),'utf8')+';return armContact196')();
for(const dir of process.argv.slice(2)){
 const {tri,meshIds,results}=JSON.parse(fs.readFileSync(path.join(dir,'bowShots/result.json')));
 const survey=fs.readFileSync(path.join(dir,'survey.js'),'utf8');
 const detector=survey.slice(survey.indexOf(' const box='),survey.indexOf('  return panels=>'));
 const inspect=Function('THREE','V','arms','tri',detector.replace(/  for\(const \[k,p\] of arms\)body.boneTransform[^;]+;/,'')+';return {inspect,root:surface()};');
 const arms=new Map(),record=[];
 const solvers=[];
 for(const sample of results){
  for(const [i,...p] of sample.body)arms.set(i,new V(...p));
  const {inspect:test,root}=inspect(THREE,V,arms,tri);
  for(let j=0;j<4;j+=2){
   const side=sample.panels[j].side;
   const data=sample.panels.slice(j,j+2).map(q=>q.points.map(p=>new V(...p)));
   const check=()=>data.map((face,f)=>test(root,{geo:{index:{array:meshIds[j+f][0]}},binding:{index:{array:meshIds[j+f][1]}},mesh:{geometry:{attributes:{position:{count:face.length,array:[],itemSize:3,getX:()=>0,getY:()=>0,getZ:()=>0}}},matrixWorld:new THREE.Matrix4(),boneTransform:(i,v)=>v.copy(face[i])}}).length);
   const before=check();
   const same=data.map(face=>face.map(v=>v.clone()));
   solvers[j]??=armContact(THREE,tri.filter(x=>x.label.startsWith(side)).map(x=>x.t),meshIds.slice(j,j+2),(i,v)=>v.copy(arms.get(i)),side);
   const start=performance.now(),left=solvers[j](data),ms=performance.now()-start;
   const after=check();
   if(before.some(Boolean)){
    const second=armContact(THREE,tri.filter(x=>x.label.startsWith(side)).map(x=>x.t),meshIds.slice(j,j+2),(i,v)=>v.copy(arms.get(i)),side);
    second(same);
    let drift=0;
    for(let f=0;f<2;f++)for(let i=0;i<data[f].length;i++)drift=Math.max(drift,same[f][i].distanceTo(data[f][i]));
    console.log("Tree initialization drift mm",drift*1000);
    if(process.env.ORDERED)assert.equal(drift,0);
   }
   let peak=0,drift=0;
   for(const [f,face] of data.entries()){
    const shifts=face.map((v,i)=>v.clone().sub(new V(...sample.panels[j+f].points[i])));
    for(const [i,v] of shifts.entries()){
     peak=Math.max(peak,v.length());drift=Math.max(drift,v.distanceTo(shifts[i%57]));
    }
   }
   assert(drift<1e-12);
   assert.equal(left,after[0]+after[1]);
   if(!before.some(Boolean))assert.equal(peak,0);
   if(before.some(Boolean)||after.some(Boolean))console.log(sample.motion,side,before,after,peak*1000);
   record.push(ms);
  }
 }
 console.log(dir,'median per arm',record.sort((a,b)=>a-b)[Math.floor(record.length/2)]);
}
