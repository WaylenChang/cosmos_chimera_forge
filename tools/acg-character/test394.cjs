const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const source=fs.readFileSync(__dirname+'/../../Art/_incoming/astraArt18/fitting/perf394/studio.js','utf8');
const i=source.indexOf('function stage394('),j=source.indexOf('function groups94(');
assert(i>0&&j>i);
const {stage394,publish394,normals94}=Function('THREE',source.slice(i,j)+'return {stage394,publish394,normals94}')(THREE);
function mount(){
 const g=new THREE.SphereGeometry(.42,28,21),p=g.attributes.position,n=g.attributes.normal;
 return {piece:{m:{name:'trim'},g,p,rest:p.array.slice(),normal:n.array.slice()}};
}
const a=mount(),b=mount(),p=b.piece.p,n=b.piece.g.attributes.normal,original=p.array,oldNormal=n.array;
for(let t=0;t<28;t++){
 const apply=({piece:{p,g}})=>{
  for(let k=0;k<p.array.length;k++)p.array[k]=Math.cos(k*.64+t)*.13;
  p.needsUpdate=true;normals94(g);
 };
 const saved=b.piece;
 saved.rest.set(p.array);saved.normal.set(n.array);
 apply(a);stage394(b,apply);
 assert.equal(p.array,original);assert.equal(n.array,oldNormal);
 assert.deepEqual(p.array,saved.rest);assert.deepEqual(n.array,saved.normal);
 assert.throws(()=>stage394(b,apply),/Duplicate/);
 if(t===2){p.array[3]+=.1;assert.throws(()=>publish394(b),/changed/);p.array[3]=saved.rest[3]}
 publish394(b);
 assert.deepEqual(p.array,a.piece.p.array);assert.deepEqual(n.array,a.piece.g.attributes.normal.array);
 assert.equal(p.version,a.piece.p.version);assert.equal(n.version,a.piece.g.attributes.normal.version);
 assert.throws(()=>publish394(b),/Missing/);
}
assert.throws(()=>stage394(b,()=>{throw Error('interrupted')}),/interrupted/);
assert.equal(p.array,original);assert.equal(n.array,oldNormal);
console.log('28 matched position and normal streams, exact publication and interruption guards');
