const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const {routes319,bend319}=Function('THREE','V',fs.readFileSync(__dirname+'/route319.js','utf8')+';return {routes319,bend319}')(THREE,V);
const hip=new V(.08,1,0),axis=new V(0,0,1),normal=new V(0,1,0);
const bones=Object.entries({Hips:[0,1,0],Spine:[0,1.2,0],LeftUpperLeg:[.08,1,0],RightUpperLeg:[-.08,1,0],LeftLowerLeg:[.08,1,.38],RightLowerLeg:[-.08,.62,0]}).map(([name,pos])=>({name,getWorldPosition:v=>v.set(...pos)}));
const view={meshes:[{mesh:{userData:{fittingOnlyLayer:'body'},skeleton:{bones}}}]};
const s={world:[new V(.08,1.12,0),new V(.08,1.055,.14)],width:1,n:2,next:true,fabric:{give:.08}};
routes319(view,[s]);assert(s.route319?.gain>0);
const pin=s.world[0].clone();
for(const gain of [.02,.5,1])for(const give of [0,.08]){
 s.fabric.give=give;
 s.route319={a:hip,axis,normal,gain};
 for(let k=0;k<500;k++){
  const origin=new V(.08,1+.16*k/500,.14),pitch=.014;
  const x=new V(Math.sin(k),Math.cos(k),.4).setLength(pitch).add(origin);
  const old=x.clone();
  bend319(s,1,x,origin,pitch);
  assert(Math.abs(x.distanceTo(origin)-pitch)<1e-12);
  assert(x.y>=old.y-1e-12);
 }
}
assert(s.world[0].equals(pin));
bones.find(b=>b.name==='LeftLowerLeg').getWorldPosition=v=>v.set(.08,.62,0);
routes319(view,[s]);assert.equal(s.route319,null);
console.log('Raised and lowered supports, fixed pin and 3000 segment lengths passed');
const free={...s,next:null};
bones.find(b=>b.name==='LeftLowerLeg').getWorldPosition=v=>v.set(.08,1,.38);
routes319(view,[s,free]);
assert(!free.route319);
const reference=s.world[1].clone();
for(let i=0;i<1000;i++){
 const p=reference.clone().add(new V(.014*Math.sin(i),.01*Math.cos(i),.005));
 const length=p.distanceTo(pin);
 bend319(s,1,p,pin,length);
 assert(Math.abs(p.distanceTo(pin)-length)<1e-12);
}
assert(s.world[0].equals(pin));
assert(s.world[1].equals(reference));
console.log('Open panel exclusion and 1000 material paths passed');
