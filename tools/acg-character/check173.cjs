const fs=require('node:fs'),THREE=require('./vendor/three.min.js'),V=THREE.Vector3;
const {results,meshIds}=JSON.parse(fs.readFileSync(process.argv[2]));
// INSERT
const rows=[];
for(const sample of results){
 for(const [j,{points}] of sample.panels.entries()){
  const geo={index:{array:meshIds[j][0]}},binding={index:{array:meshIds[j][1]}};
  const source={attributes:{position:new THREE.BufferAttribute(Float64Array.from(sample.source[j]),3)}};
  const q={geo,binding,source};
  measureWalls(q,points.map(p=>new V(...p)));
  rows.push({motion:sample.motion,panel:j,...wallStats.get(q)});
 }
}
console.log(JSON.stringify(rows));
