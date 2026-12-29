const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function player(id){
 const text=fs.readFileSync(root+id+'/studio.js','utf8');
 const start=text.indexOf('window.chest102='),end=text.indexOf('\n})();',start);
 assert(start>0&&end>start);
 const window={};
 Function('window','THREE','crossOriginIsolated','Worker','URL','Blob',text.slice(start,end+6))(
  window,THREE,true,undefined,{createObjectURL:()=>'',revokeObjectURL(){}},class{constructor(parts){source=parts.join('')}});
 return window.chest102;
}
const ref=player('release-326'),test=player('perf381');
const V=THREE.Vector3,M=THREE.Matrix4,mesh=new THREE.SkinnedMesh();
mesh.skeleton=new THREE.Skeleton([new THREE.Bone()]);
const p=new THREE.Float32BufferAttribute([.05,1.30,.08,.12,1.30,.08,.05,1.40,.08],3);
mesh.geometry.setAttribute('position',p);
mesh.geometry.setAttribute('skinWeight',new THREE.Float32BufferAttribute([1,0,0,0,1,0,0,0,1,0,0,0],4));
mesh.geometry.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(new Uint16Array(12),4));
new THREE.Group().add(mesh);
const cloth=[{m:mesh,used:new Set([0,1,2]),faces:[[0,1,2]]}];
function run(api){
 const map=new Float32Array(360*680);
 assert(api.start(cloth,new Map(),new M(),()=>'Balloon sleeve'));assert(!api.start(cloth,new Map(),new M(),()=>'Balloon sleeve'));
 api.ready();
 const rays=[false,true].map(skip=>api.query(new V(.06,1.31,.09),new V(.06,1.31,0),new V(0,0,1),skip,1));
 api.finish(map);
 assert.equal(api.stats.faces,1);assert(map.some(v=>v>0));
 return {map,rays};
}

const body=new THREE.SkinnedMesh(),size=147624;
const sk=body.skeleton=new THREE.Skeleton([new THREE.Bone(),new THREE.Bone()]);
const pos=new THREE.Float32BufferAttribute(new Float32Array(3*size),3);
const weight=new THREE.Float32BufferAttribute(new Float32Array(4*size),4);
const index=new THREE.Uint16BufferAttribute(new Uint16Array(4*size),4);
body.geometry.setAttribute('position',pos);
body.geometry.setAttribute('skinIndex',index);
body.geometry.setAttribute('skinWeight',weight);
const ids=[0,98,size-1,13245];
for(const i of ids){pos.setXYZ(i,.12,.78,.1);weight.setX(i,1)}
const bones=[new M(),new M().makeTranslation(.01,.04,0)];
function field(api,m,arm,lining,pose){
 const dst=new Float32Array(arm?42*44:80*52);
 assert(api.field(dst,m,new M(),m===body?bones:[new M()],lining?null:ids,arm,1,lining,pose));
 return dst;
}
let previous;
for(let t=0;t<32;t++){
 p.setZ(0,.08+t*.001);pos.setX(0,.21+t*.002);
 if(t===3){index.setX(0,1);index.needsUpdate=true}
 if(t===5){weight.setX(0,.95);weight.needsUpdate=true}
 if(t===7){body.geometry.setAttribute('skinWeight',weight.clone())}
 if(t===9){mesh.geometry.attributes.skinWeight.needsUpdate=true}
 if(t===11){mesh.geometry.setAttribute('skinIndex',mesh.geometry.attributes.skinIndex.clone())}
 if(t===15){ids.reverse();bones[1].makeTranslation(.03,0,.01)}
 if(t===16){body.geometry.attributes.skinIndex.array=index.array.slice();body.geometry.attributes.skinIndex.setX(0,0)}
 const a=run(ref),b=run(test);
 assert.deepStrictEqual(a,b);
 assert(a.rays[0]>.07&&a.rays[0]<.12&&a.rays[1]===1);
 const actual=field(test,body,false,false);
 assert.deepStrictEqual(actual,field(ref,body,false,false));
 if(previous)assert.notDeepStrictEqual(previous,actual);
 previous=actual;
 const pose={};
 for(let k=0;k<3;k++)assert.deepStrictEqual(field(test,mesh,false,true,pose),field(ref,mesh,false,true));
 pos.setY(0,1.23);
 assert.deepStrictEqual(field(test,body,true,false),field(ref,body,true,false));
 pos.setY(0,.78);
}
assert.equal(test.stats.reusedBody,59);
assert.equal(test.stats.reusedChest,29);
assert.equal(test.stats.reusedPose,64);
console.log(test.stats);
