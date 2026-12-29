const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(path.join(process.argv[2],'studio.js'),'utf8');
const src=code.slice(code.indexOf('function thigh301('),code.indexOf('function skirtFinish('));
assert(src.length>500&&!/chr_|\.clip|\.motion/.test(src));
const g={attributes:{
 position:new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,0,1,0],3),
 skinIndex:{array:new Uint16Array(12)},skinWeight:{array:[1,0,0,0,1,0,0,0,1,0,0,0]}
}};
const mesh={userData:{fittingOnlyLayer:'body'},geometry:{fittingSource:g},matrixWorld:new THREE.Matrix4(),
 skeleton:{bones:[{name:'RightUpperLeg'}]},boneTransform:(i,v)=>v};
const init=Function('THREE','window',src+';return thigh301')(THREE,{armSurface196:x=>{
 assert.equal(x,g);return Array.from({length:9},()=>[0,1,2]).flat();
}});
const probe=init({meshes:[{mesh}]});
const points=z=>[new V(0,0,z),new V(.1,0,z+.5),new V(0,.1,z+.5)];
const s={n:3,t:{geo:{index:{array:[0,1,2,3,4,5]}}},world:points(.2),lining:points(-.2)};
probe.update();assert(probe.intersects(s));
mesh.matrixWorld.makeTranslation(0,0,1);
probe.update();assert(!probe.intersects(s));
s.world=points(.8);assert(probe.intersects(s));
s.world=points(1.2);assert(!probe.intersects(s));
s.t.geo.index.array=[0,1,3];assert(probe.intersects(s));
console.log('Moving thigh, outer shell, lining and connecting face checked');
