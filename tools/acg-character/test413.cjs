// Unit checks against the built player, including mixed local and worker histories.
const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const room=__dirname+'/../../Art/_incoming/astraArt18/fitting/perf413/';
const source=fs.readFileSync(room+'studio.js','utf8');
function section(a,b){
 const i=source.indexOf(a),j=source.indexOf(b,i);
 assert(i>=0&&j>i);return source.slice(i,j);
}
const stats={compact:0,expanded:0,write:0};
const [layout,receive,write,save]=Function('THREE','transfer413',
 section('function sleeveLayout413','function buffers335')+
 section('function write391','function sleevePanels')+
 section('function checkpoint413','function waistThread413')+
 'return [sleeveLayout413,sleeveBatch413,write391,checkpoint413]')(THREE,stats);
const V=THREE.Vector3,n=2337;
const frames=Array.from({length:413},(_,i)=>{
 const m=new THREE.Matrix4().makeRotationX(.1*i).setPosition(.1,-.12*i,.04*i);
 return {m,inv:new THREE.Matrix3().setFromMatrix4(m).invert()};
});
const panels=[0,1].map(f=>({
 position:new THREE.BufferAttribute(Float32Array.from({length:6*n},(_,i)=>Math.sin(i+f)),3),
 refs:Array.from({length:2*n},(_,i)=>frames[(i*11+f)%frames.length])
}));
const faces=fn=>[0,1].map(f=>Array.from({length:n},(_,i)=>fn(i,f)));
const draw=faces((i,f)=>new V(i/31,Math.sin(i+f),f));
const dirs=faces((i,f)=>new V(f-i,.5,Math.cos(i)));
const thickness=faces((i,f)=>.01*(1+f+i/n));
const block=layout(panels,n);
const cfg={ids413:block.ids,transforms413:block.transforms,positions413:block.positions,thickness413:thickness};
const worker=receive(cfg,n);
for(let step=0;step<4;step++){
 for(const row of frames)row.m.elements[13]+=.006;
 const old=panels.map(p=>p.position.array.slice());
 const expected=panels.map(({position,refs},f)=>{
  const out=position.clone(),p=refs.slice(0,n).map((r,i)=>new V().fromBufferAttribute(position,i).applyMatrix4(r.m));
  write({position:out,refs,p},draw[f],dirs[f],thickness[f],new V(),new V(),new V());
  return out.array;
 });
 block.send(); worker.finish(draw,dirs);
 assert.deepEqual(panels.map(p=>p.position.array),old);
 block.publish();
 assert.deepEqual(panels.map(p=>p.position.array),expected);
}
assert.equal(stats.write,4*n*4);assert.equal(stats.compact,4*frames.length);
block.ids[0]=999999;assert.throws(()=>receive(cfg,n),/reference/);
assert.throws(()=>receive(cfg,n-1),/shape/);
const nodes=frames.map(({m},i)=>({x:new V(i,2,3),v:new V(1,i,3),end:new V(1,2,i),
 slip322:i%2?{u:new V().setFromMatrixPosition(m)}:null}));
const before=JSON.stringify(nodes),state=new Float64Array(12*nodes.length);
save(nodes,true,state);
for(const q of nodes)for(const v of [q.x,q.v,q.end,q.slip322?.u])v?.setScalar(-100);
save(nodes,false,state);
assert.equal(JSON.stringify(nodes),before);
assert.throws(()=>save(nodes,false,state.subarray(1)),/shape/);
console.log('Sleeve publication, 37392 vertices, compact transforms, invalid inputs and waist checkpoint passed.');
