const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const mount=Function('THREE',fs.readFileSync(path.join(__dirname,'hardware314.js'),'utf8')+';return mount314')(THREE);
const position=arr=>new THREE.BufferAttribute(Float64Array.from(arr),3);
const parts=[[0,0,0,1,0,0,0,1,0],[.1,.2,.1,.3,.1,.1,.2,.2,.1]].map(arr=>{
 const cut=position(arr);
 const f=new THREE.Matrix4().makeRotationY(1.3).setPosition(1,2,3);
 return {cut,p:position(arr),refs:Array.from({length:3},()=>({f}))};
});
const fit=mount(parts);
const initial=fit().flat().map(v=>v.clone());
for(let i=0;i<6;i++){
 const {cut,refs}=parts[Math.floor(i/3)];
 assert(initial[i].distanceTo(new V().fromBufferAttribute(cut,i%3).applyMatrix4(refs[0].f))<1e-10);
}
parts[0].p.setXYZ(1,1.6,.1,0);
const result=fit().flat();
for(let i=0;i<6;i++)for(let j=0;j<i;j++)
 assert(Math.abs(initial[i].distanceTo(initial[j])-result[i].distanceTo(result[j]))<1e-10);
console.log('Rigid rotation and all 15 cross-part distances passed');
