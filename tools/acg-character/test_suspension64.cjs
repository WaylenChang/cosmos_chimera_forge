const assert=require('node:assert/strict'),fs=require('node:fs');
const T=require('../../vendor/three.min.js');
const build=new Function('THREE','smooth26',fs.readFileSync(__dirname+'/suspension64.js','utf8')+'\nreturn suspension64')(T,(a,b,t)=>T.MathUtils.smoothstep(t,a,b));
function sample(fps,sign,tilt=0){
 const g=new T.BufferGeometry(),bone=new T.Bone();
 g.setAttribute('position',new T.Float32BufferAttribute([.073,1.365,.126,.073,1.275,.126,.074,1.275,.126],3));
 g.setAttribute('skinIndex',new T.Uint16BufferAttribute(new Array(12).fill(0),4));
 g.setAttribute('skinWeight',new T.Float32BufferAttribute([1,0,0,0,1,0,0,0,1,0,0,0],4));
 const mesh=new T.SkinnedMesh(g);
 mesh.userData={name:'Cord',wardrobeSlot:'outer'};
 mesh.bind(new T.Skeleton([bone]));
 const updates=[],cleanup=[];
 const group=build([mesh],'roen',[],updates,cleanup).get('cord1');
 const step=updates[0],dt=1/fps;
 bone.rotation.z=tilt;bone.updateMatrixWorld();step(-1);
 for(let i=1;i<=fps;i++){
  bone.position.x=sign*i*dt;bone.updateMatrixWorld();step(dt);
 }
 const steady=group.angle.z;
 const p=mesh.geometry.attributes.position;
 assert(Math.abs(p.getX(0)-.073)<1e-6);
 const x=p.getX(1);step(0);assert.equal(x,p.getX(1));
 step(dt);const stop=group.angle.z;
 for(let i=0;i<fps*2;i++)step(dt);
 if(!tilt)assert(group.angle.length()<1e-6);
 step(-1);assert.equal(group.angle.length(),0);
 cleanup.reverse().forEach(f=>f());assert.equal(mesh.geometry,g);
 return {steady,stop};
}
for(const fps of [30,60,120]){
 const a=sample(fps,1),b=sample(fps,-1);
 assert(a.steady<0&&b.steady>0);
 assert(a.stop>a.steady&&b.stop<b.steady);
 assert(sample(fps,0,.5).steady<0);
 assert(Math.abs(a.steady+b.steady)<1e-7);
 console.log(fps,a);
}
