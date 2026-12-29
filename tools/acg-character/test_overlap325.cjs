const assert=require('node:assert/strict'),fs=require('node:fs'),V=require('../../vendor/three.min.js').Vector3;
const {lap325,slide325}=Function(fs.readFileSync('overlap325.js','utf8')+';return {lap325,slide325}')();
for(const sign of [-1,1]){
 const pt=x=>new V(sign*x,0,0);
 const a=[pt(0),pt(.06)],b=[pt(.055),pt(.115)],axis=new V();
 const s={width:2,world:a,next:{world:b},ease325:[0,.002],floor325:[0,.003]};
 assert(Math.abs(lap325(a,b,1,0,2,axis)-.005)<1e-12);
 const delta=new V(sign*.001,.003,.006);
 slide325(s,1,delta,axis);
 assert(delta.length()>0&&delta.x===0&&delta.y===.003&&delta.z===.006);
 b.forEach(v=>v.x+=sign*.009);
 const gap=new V();slide325(s,1,gap,axis);
 assert(Math.abs(gap.x*sign-.007)<1e-12);
 const pinned=pt(.001);slide325(s,0,pinned,axis);assert.equal(pinned.x,sign*.001);
}
console.log('Signed overlap, rotated widths, free travel, gap direction and pinned row passed');
