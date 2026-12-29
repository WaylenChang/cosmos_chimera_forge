const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const bytes=fs.readFileSync(root+'release-326/amemori_sumiha.glb');
const end=20+bytes.readUInt32LE(12),g=JSON.parse(bytes.subarray(20,end));
function stream(id){
 const a=g.accessors[id],v=g.bufferViews[a.bufferView],n={SCALAR:1,VEC3:3,VEC4:4}[a.type];
 const T={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];
 assert(!v.byteStride||v.byteStride===n*T.BYTES_PER_ELEMENT);
 return new T(bytes.buffer,bytes.byteOffset+end+8+(v.byteOffset||0)+(a.byteOffset||0),a.count*n);
}
const mesh=new THREE.SkinnedMesh(),p=g.meshes.flatMap(m=>m.primitives).find(p=>g.accessors[p.attributes.POSITION].count===147624);
for(const [key,id,n] of [['position','POSITION',3],['skinIndex','JOINTS_0',4],['skinWeight','WEIGHTS_0',4]])
 mesh.geometry.setAttribute(key,new THREE.BufferAttribute(stream(p.attributes[id]),n));
const {position,skinIndex,skinWeight}=mesh.geometry.attributes;
const legs=g.skins[0].joints.map(j=>g.nodes[j].name.includes('UpperLeg'));
mesh.skeleton=new THREE.Skeleton(legs.map(()=>new THREE.Bone()));
const hip=[],mask=[],tri=stream(p.indices),points=new Set();
for(let i=0;i<position.count;i++){
 if(position.getY(i)>.505&&position.getY(i)<1.04)hip.push(i);
 let k=4*i;
 for(let h=k+1;h<4*i+4;h++)if(skinWeight.array[h]>skinWeight.array[k])k=h;
 mask.push(legs[skinIndex.array[k]]);
}
for(let j=0;j<tri.length;j+=3)if(mask[tri[j]]||mask[tri[j+1]]||mask[tri[j+2]])
 for(let k=0;k<3;k++)points.add(tri[j+k]);
const ids=Uint32Array.from(points),overlap=hip.filter(i=>points.has(i)).length;
assert.deepEqual([hip.length,ids.length,overlap],[45294,26943,25886]);
module.exports={mesh,position,skinIndex,skinWeight,legs,hip,ids,overlap};
