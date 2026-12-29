// Exercise independent supports without the renderer.
const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const source=['swing85','cloth86'].map(n=>fs.readFileSync(__dirname+'/'+n+'.js','utf8')).join('\n');
const make=new Function('THREE','asset','smooth26',source+'\nreturn cloth86;');
const V=THREE.Vector3,M=THREE.Matrix4;
function trial(hz){
 const names=['UpperChest','Hips',...['Left','Right'].flatMap(s=>['UpperArm','LowerArm','UpperLeg'].map(b=>s+b))];
 const bones=names.map(name=>({name,matrixWorld:new M()}));
 const skeleton={bones,boneInverses:names.map(()=>new M())};
 const asset={outfit:new Map([['pack','original'],['middle','original']])};
 const sim=make(THREE,asset,(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b))({meshes:[{mesh:{isSkinnedMesh:true,skeleton}}]});
 sim.advance(-1);
 const [r,l]=sim.sides;
 assert.ok(r.load.y<0);
 assert.equal(sim.rail(.1,0,false).length(),0);
 assert.ok(sim.rail(-.1,60,false).length()<1e-12);
 for(let i=1;i<=hz;i++){
  const t=i/hz;
  for(const b of bones){
   b.matrixWorld.makeTranslation(t*t,0,b.name==='LeftLowerArm'||b.name==='LeftUpperLeg'?t*t:0);
  }
  sim.advance(1/hz);
 }
 assert.ok(l.wrist.x.z<-.002&&Math.abs(r.wrist.x.z)<1e-10);
 assert.ok(l.pleat.x.z<r.pleat.x.z);
 assert.ok(r.load.x<0&&r.load.y<0);
 const p=l.wrist.x.clone();
 asset.outfit.set('pack','off');sim.advance(0);
 asset.outfit.set('pack','original');sim.advance(0);
 assert.deepEqual(l.wrist.x,p);
 for(let i=0;i<hz;i++)sim.advance(1/hz);
 assert.ok(l.wrist.x.length()<1e-5);
 const panel=new THREE.BufferAttribute(new Float32Array(4674*3),3);
 for(let j=0;j<4674;j++)panel.setY(j,-.01*Math.floor(j%2337/57)); l.wrist.x.copy(new V(.008,0,0));sim.sleeve([panel,panel.clone()],1,new M());
 assert.equal(panel.getX(10*57+56),0);
 assert.equal(panel.getX(40*57+56),panel.getX(2337+40*57+56));
 assert.ok(panel.getX(40*57+56)>.005);
}
for(const hz of [24,30,60,120])trial(hz);
console.log('Gravity, local and root acceleration, anchors, lining, pack remount and settling passed');
