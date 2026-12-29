const assert=require('node:assert/strict'),fs=require('node:fs');
const V=require('../../vendor/three.min.js').Vector3;
const hinge=Function('V',fs.readFileSync(__dirname+'/hinge220.js','utf8')+'return hinge220')(V);
const sum=(pts,f)=>pts.reduce((p,q)=>p.add(f(q)),new V());
const energy=pts=>pts.reduce((s,p)=>s+p.v.lengthSq(),0);
const spin=pts=>sum(pts,p=>p.x.clone().cross(p.v));
const angle=([a,b,d])=>b.x.clone().sub(a.x).angleTo(d.x.clone().sub(b.x));
let count=0;
for(const theta of [0,.001,.45,1.3,2.8])for(const scale of [.01,.04,.1])for(const pin of [0,1,4,5]){
 const pts=[new V(-scale,0,0),new V(),new V(.032*Math.cos(theta),.032*Math.sin(theta),0)].map((x,i)=>({x,pin:pin&(1<<i),v:new V(.2,.03,.07).cross(x).addScalar(.83)}));
 const before=pts.map(p=>p.v.clone());
 hinge(...pts,.7,true);
 pts.forEach((p,i)=>assert(p.v.distanceTo(before[i])<1e-10));
 pts[1].v.y+=.03;
 const e=energy(pts),m=sum(pts,p=>p.v),w=spin(pts);
 hinge(...pts,.7,true);
 if(!pin){
  assert(energy(pts)<=e+1e-12);
  assert(m.distanceTo(sum(pts,p=>p.v))<1e-10);
  assert(w.distanceTo(spin(pts))<1e-10);
 }
 const anchors=pts.map(p=>p.x.clone());
 hinge(...pts,.2,false);
 assert(theta?angle(pts)<theta:angle(pts)<1e-7,JSON.stringify([theta,scale,pin,angle(pts)]));
 pts.forEach((p,i)=>{if(p.pin)assert(p.x.equals(anchors[i])&&p.v.distanceTo(before[i])<1e-10)});
 count++;
}
console.log(count,'angular bend, rigid rotation, momentum, anchor and energy tests passed');
