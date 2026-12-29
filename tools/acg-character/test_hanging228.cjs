const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const V=THREE.Vector3,Q=THREE.Quaternion,src=fs.readFileSync(process.argv[2],'utf8');
function part(a,b){
 const i=src.indexOf(a),j=src.indexOf(b,i);
 assert(i>=0&&j>i);return src.slice(i,j);
}
const fabric=part('function clothStep174(','function skirtMaterial(');
const body=part('function hanging228(','function mount85(');
assert(!/chr_|\.clip|\.motion|bob88/.test(body));
const hanging=Function('THREE',fabric+body+'return hanging228;')(THREE);
function assembly(length,rate,limit){
 const group={origin:new V(),q:new Q(),length,rate,limit,tail:{joint:.45*length,pivot:new V(),q:new Q()}};
 const chain=hanging(group);
 return {group,chain};
}
let frames=0;
function tick(a,axis,t){
 const {group:g,chain:c}=a;
 c.advance(axis,t);
 const span=g.tail.joint;
 const first=axis.clone().applyQuaternion(g.q),second=first.clone().applyQuaternion(g.tail.q);
 assert(c.root.x.distanceTo(g.origin)<1e-10);
 assert(c.joint.x.distanceTo(g.origin.clone().addScaledVector(first,span))<1e-10);
 assert(c.end.x.distanceTo(c.joint.x.clone().addScaledVector(second,g.length-span))<1e-10);
 assert(first.angleTo(axis)<=Math.atan2(g.limit,g.length)+1e-9);
 assert(second.angleTo(first)<=Math.atan2(.36*g.limit,g.length-span)+1e-9);
 frames++;
}
for(const dims of [[.128,25,.022],[.076,25,.022],[.096,17,.034],[.21,20,.032]]){
 const a=assembly(...dims),b=assembly(...dims);
 const down=new V(0,-1,0),right=new V(1,0,0);
 tick(a,down,-1);assert(a.chain.end.x.distanceTo(new V(0,-dims[0],0))<1e-12);
 tick(a,right,-1);assert(a.chain.end.x.y<-.0001);
 tick(a,down,0);tick(b,down,-1);
 for(let i=0;i<24;i++){
  for(let j=1;j<=4;j++){
   b.group.origin.x=(4*i+j)*.0004;
   tick(b,down,1/120);
  }
  a.group.origin.x=(4*i+4)*.0004;
  tick(a,down,1/30);
  assert(a.chain.end.x.distanceTo(b.chain.end.x)<1e-10);
 }
 const end=a.chain.end.x.clone();
 tick(a,down,0);assert(a.chain.end.x.equals(end));
 const before=end.x-a.group.origin.x;
 assert(Math.abs(before)>1e-7);
 for(let i=0;i<120;i++)tick(a,down,1/30);
 assert(Math.abs(a.chain.end.x.x-a.group.origin.x)<1e-5);
 a.group.origin.set(1,2,3);tick(a,down,1/30);
 assert(a.chain.end.x.distanceTo(new V(1,2-dims[0],3))<1e-10);
}
console.log(frames,'gravity, bounds, length, partition, rest and teleport checks passed');
