// Reclassify the pinned 89 capture with the exact mounted triangle test.
// Reject drift against the original eight per-pose receipts.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js');
const folder=path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting');
const room=path.join(folder,'rain82silk90'),control=path.join(folder,'rain82silk89/hit89');
const read=p=>JSON.parse(fs.readFileSync(p));
assert.deepEqual(read(room+'/snap/served.json'),read(control+'/served.json'));
const data=read(room+'/snap/result.json').results,base=read(control+'/result.json').results;
const source=fs.readFileSync(room+'/contact.js','utf8');
const scan=new Function('THREE','v','V','ray','hit',source.slice(source.indexOf(' let separate'),source.indexOf(' for(const name of'))+'return scan();');
assert.equal(data.length,8);
assert.equal(base.length,data.length);
for(const [i,row] of data.entries()){
 const meshes=Object.entries(row.hits).map(([name,o])=>{
  const geometry={attributes:{position:new THREE.BufferAttribute(new Float64Array(o.world),3)},index:{array:new Uint32Array(data[0].hits[name].idx)}};
  return {mesh:{name,geometry,userData:{},visible:true,boneTransform:(_,v)=>v,matrixWorld:new THREE.Matrix4()}};
 });
 const hits=scan(THREE,{meshes},THREE.Vector3,new THREE.Ray(),new THREE.Vector3());
 const ref=base[i];
 assert.equal(ref.name,row.name);assert.equal(ref.t,row.t);
 for(const [k,v] of Object.entries(ref.hits)){
  if(k.split('|').every(part=>part.startsWith('Draped silk')))assert.equal(hits[k],v,k);
 }
 for(const [k,v] of Object.entries(hits)){
  if(k.startsWith('separate:'))ref.hits[k]=v;
  else assert.equal(ref.hits[k]||0,v,k);
 }
}
const file=room+'/snap/classified.json';
if(process.argv[2]==='--check')assert.deepEqual(read(file),base);
else if(process.argv.length===2)fs.writeFileSync(file,JSON.stringify(base));
else throw Error('Expected --check or no arguments');
console.log('Eight matched poses verified');
