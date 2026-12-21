const fs=require('node:fs'),assert=require('node:assert/strict'),T=require('../../vendor/three.min.js');
const make=new Function('THREE','smooth26',fs.readFileSync(__dirname+'/walk65.js','utf8')+'\nreturn walk65')(T,(a,b,x)=>T.MathUtils.smoothstep(x,a,b));
for(const [role,name,slot] of [['roen','Monitor','outer'],['yeh_chengxi','Satchel','pack'],['amemori_sumiha','Pocket game shell','bottoms']]){
 const g=new T.BufferGeometry();
 const p=new T.Float32BufferAttribute([.16,1,.1,.17,1,.1,.16,1.01,.1],3);
 g.setAttribute('position',p);
 const mesh=new T.SkinnedMesh(g);mesh.userData={name,wardrobeSlot:slot};
 const layer=make({meshes:[{mesh}]},role);
 const original=p.array.slice();
 layer.draw();assert.notEqual(mesh.geometry,g);
 const first=mesh.geometry.attributes.position.array.slice();
 assert.notDeepEqual(first,original);
 layer.restore();assert.equal(mesh.geometry,g);assert.deepEqual(original,p.array);
 layer.draw();assert.deepEqual(mesh.geometry.attributes.position.array,first);
 layer.restore();
 p.setY(0,1.008);layer.draw();
 assert(Math.abs(mesh.geometry.attributes.position.getY(0)-first[1]-.008)<1e-6);
 layer.restore();mesh.visible=false;layer.draw();assert.equal(mesh.geometry,g);
 mesh.visible=true;layer.draw();layer.dispose();assert.equal(mesh.geometry,g);
 console.log(role,'restoration, replay, moving source and visibility OK');
}

{
 const g=new T.BufferGeometry();
 const mesh=new T.SkinnedMesh(g);
 mesh.userData={name:'Clasp',wardrobeSlot:'bottoms'};
 const target={m:mesh},view={meshes:[{mesh}]};
 make(view,'amemori_sumiha',[target]);
 const p=new T.Vector3(.16,1,.04);
 target.walkOffset(p,p.x,p.y,p.z);
 assert(Math.abs(p.x-.175)<1e-7);
 const display=make(view,'amemori_sumiha');
 display.draw();assert.equal(mesh.geometry,g);
 console.log('Clasp fitted before sleeve pressure only');
}
