// Verify the tube topology and ownership on the real GLB, independently of Chrome.
const T=require('../../vendor/three.min.js'),fs=require('node:fs'),assert=require('node:assert/strict');
const raw=fs.readFileSync('Art/_incoming/astraArt18/fitting/hang61walk65f/amemori_sumiha.glb');
const n=raw.readUInt32LE(12),glb=JSON.parse(raw.toString('utf8',20,20+n));
const code=['thigh66.js','walk66.js'].map(f=>fs.readFileSync(__dirname+'/'+f,'utf8')).join('\n');
const make=new Function('THREE','smooth26',code+'\nreturn walk65')(T,(a,b,x)=>T.MathUtils.smoothstep(x,a,b));
function attribute(i){
 const a=glb.accessors[i],v=glb.bufferViews[a.bufferView],offset=28+n+(v.byteOffset||0)+(a.byteOffset||0);
 const Type={5126:Float32Array,5125:Uint32Array,5123:Uint16Array,5121:Uint8Array}[a.componentType];
 const size=a.type==='SCALAR'?1:Number(a.type.at(-1));
 return new T.BufferAttribute(new Type(raw.buffer,raw.byteOffset+offset,size*a.count).slice(),size);
}
for(const style of [0,1]){
 const bones=glb.nodes.map(()=>new T.Bone());
 const meshes=['Fitting surface','Utility strap','Hip pocket','Pocket binding','Pocket flap','Clip'].map(name=>{
  const node=glb.nodes.find(m=>m.name===name),idx=node.extras.wardrobeMeshes?.[style]??node.mesh;
  const prim=glb.meshes[idx].primitives[0],geo=new T.BufferGeometry();
  for(const [key,id] of Object.entries({position:'POSITION',skinWeight:'WEIGHTS_0',skinIndex:'JOINTS_0'}))
   geo.setAttribute(key,attribute(prim.attributes[id]));
  geo.setIndex(attribute(prim.indices));
  const mesh=new T.SkinnedMesh(geo);mesh.userData={...node.extras,name};
  mesh.skeleton={bones:glb.skins[node.skin].joints.map(j=>bones[j])};
  return {mesh};
 });
 const strap=meshes[1].mesh,original=strap.geometry;
 const walk=make({meshes},'amemori_sumiha');walk.draw();
 const g=strap.geometry,p=g.attributes.position,index=g.index.array;
 const edges=new Map();
 for(let j=0;j<index.length;j+=3){
  const tri=Array.from(index.slice(j,j+3));
  for(let i=0;i<3;i++){
   const a=tri[i],b=tri[(i+1)%3],key=[Math.min(a,b),Math.max(a,b)].join('/');
   edges.set(key,(edges.get(key)||0)+1);
   const v=new T.Vector3().fromBufferAttribute(p,a);
   assert(v.distanceTo(new T.Vector3().fromBufferAttribute(p,b))<.04,'face across leg');
  }
 }
 assert([...edges.values()].every(x=>x===2));
 assert.equal(p.count-edges.size+index.length/3,0);
 const first=p.array.slice();walk.restore();assert.equal(strap.geometry,original);
 walk.draw();assert.deepEqual(strap.geometry.attributes.position.array,first);
 walk.dispose();assert.equal(strap.geometry,original);
 console.log('style',style,'closed annulus, local edges, replay and restoration OK');
}
