// Exercise the actual two dispatch paths, including a changed late mesh
// and destructive reuse of the documented position scratch between jobs.
const fs=require('node:fs'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js');
function load(name){
 const s=fs.readFileSync(__dirname+'/../../Art/_incoming/astraArt18/fitting/'+name+'/studio.js','utf8');
 const groups=s.slice(s.indexOf('function groups94('),s.indexOf('\n(()=>{',s.indexOf('function groups94(')));
 const batch=s.slice(s.indexOf('window.batch98=(()=>'),s.indexOf(';// Pipeline the live body'));
 return Function('THREE','window','crossOriginIsolated',groups+batch+';return [window.batch98,groups94]')(THREE,{},true);
}
const [base,groups]=load('release-326'),[trial,ids]=load(process.argv.includes('--394')?'perf394':'perf371');
const sk=new THREE.Skeleton([new THREE.Bone()]);
const parts=[2400,2100,2600,2900].map((n,j)=>{
 const m=new THREE.SkinnedMesh(),g=m.geometry;
 m.skeleton=sk;
 g.setAttribute('position',new THREE.Float32BufferAttribute(Array.from({length:3*n},(_,i)=>Math.sin(i+j)*.13),3));
 g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(new Uint16Array(4*n),4));
 g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(Array.from({length:4*n},(_,i)=>+(i%4===0)),4));
 g.setAttribute('normal',new THREE.Float32BufferAttribute(new Float32Array(3*n),3));
 const p=g.attributes.position;
 return {m,g,p,rest:p.array.slice(),normal:p.array.slice(),early:j%2===0,fade:.12,
 group:{top:.15,origin:new THREE.Vector3(.1,.2,.3),q:new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0),.09*j)}};
});
for(let j=0;j<12;j++){
 sk.bones[0].matrixWorld.makeRotationY(.07*j);
 parts[1].m.visible=j%3!==0;
 const finish=trial.accessories(parts,new Map(),ids,p=>p.early);
 assert.equal(typeof finish,'function');
 const capture=(api,r)=>api.data.slice(5*r.start,5*(r.start+r.piece.p.count));
 const early=trial.layout.parts.filter(r=>r.visible&&r.piece.early).map(r=>capture(trial,r));
 trial.data.fill(NaN,0,32768);
 parts[3].p.setY(22,j*.025);
 const late=finish().filter(r=>r.visible).map(r=>capture(trial,r));
 assert(base.accessories(parts,new Map(),groups));
 for(const r of base.layout.parts)if(r.visible){
  assert.deepStrictEqual((r.piece.early?early:late).shift(),capture(base,r));
  assert(r.piece.rest.every((x,i)=>x===r.piece.p.array[i]));
 }
 assert.equal(early.length+late.length,0);
}
assert.equal(trial.stats.matrixBatches,12);
console.log('12 exact accessory batches with scratch overwrite and changing visibility');
