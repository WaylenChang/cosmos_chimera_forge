const assert=require('node:assert/strict'),fs=require('node:fs'),T=require('../../vendor/three.min.js');
const seat=new Function('THREE',fs.readFileSync(__dirname+'/seat67.js','utf8')+'\nreturn seat67')(T);
const raw=fs.readFileSync('Art/_incoming/astraArt18/fitting/hang61walk66c/yeh_chengxi.glb');
const n=raw.readUInt32LE(12),g=JSON.parse(raw.toString('utf8',20,20+n));
for(const style of [0,1]){
 function posed(name){
  const m=g.nodes.find(a=>a.name===name),mesh=g.meshes[m.extras.wardrobeMeshes[style]];
  const a=g.accessors[mesh.primitives[0].attributes.POSITION],v=g.bufferViews[a.bufferView];
  const p=new T.BufferAttribute(new Float32Array(raw.buffer,raw.byteOffset+28+n+(v.byteOffset||0)+(a.byteOffset||0),3*a.count).slice(),3);
  for(let i=0;i<p.count;i++)p.setXYZ(i,p.getX(i)+.028,p.getY(i),p.getZ(i)+.023);
  const before=p.array.slice(),q=seat({userData:{name}},p);
  assert.deepEqual(p.array,before);
  return q;
 }
 const bag=posed('Satchel'),floor=bag.getY(0);
 for(let j=0;j<3;j++){
  const p=posed('Crystal'+(j?'.00'+j:''));
  const heights=Array.from({length:p.count},(_,i)=>p.getY(i));
  const gap=Math.min(...heights)-floor;
  console.log(style,j,'seat clearance mm',gap*1000);
  assert(gap>0&&gap<.0004);
  assert(Math.max(...heights)>bag.getY(72));
  for(let i=0;i<p.count;i++){
   const r=Math.hypot(p.getX(i)+.168525,p.getZ(i)-.1424);
   const h=Math.min(1,(p.getY(i)-floor)/(bag.getY(72)-floor));
   assert(r<(.0345+.004*h)*Math.cos(Math.PI/24));
  }
 }
}
