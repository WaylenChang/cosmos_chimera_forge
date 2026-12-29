// Compare actual 326 and 382 support loops across both sides of the hand gate.
const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const V=THREE.Vector3,M=THREE.Matrix4;
function load(room){
 const src=fs.readFileSync(root+room+'/studio.js','utf8');
 const a=src.indexOf('function support73('),b=src.indexOf('\n}',a);
 assert(a>=0&&b>a);
 return Function('THREE','window',src.slice(a,b+2).replace('return {update,fit,support,','return {field,lining,hands,update,fit,support,')+';return support73')(THREE,{});
}
const sk=new THREE.Skeleton(Array.from({length:100},()=>new THREE.Bone()));
sk.bones[0].name='Hips';sk.bones[1].name='Chest';
function garment(n,w,name){
 const m=new THREE.SkinnedMesh(),g=m.geometry;
 m.skeleton=sk;m.name=name;
 const xyz=[],ids=[],weights=[];
 for(let i=0;i<n;i++){
  const col=i%w,angle=Math.PI*2*col/w,r=.16+.035*Math.sin(i*.025);
  const y=1.071-.012*Math.floor(i%(n/2)/w);
  xyz.push(r*Math.sin(angle),y,r*Math.cos(angle));
  ids.push(0,2,0,0);weights.push(i%2?.6:1,i%2?.4:0,0,0);
 }
 g.setAttribute('position',new THREE.Float32BufferAttribute(xyz,3));
 g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(weights,4));
 g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(ids,4));
 g.userData.cut156=g.attributes.position.clone();
 return m;
}
const body=garment(570,15,'skin');body.userData.fittingOnlyLayer='body';
const view={meshes:[{mesh:body}]};
const make=['release-326','perf382'].map(load);
let changed=0,count=0,contact=0;
for(const [mode,side] of [['legs',1],['arm',1],['arm',-1]]){
 const pair=make.map(fn=>fn(view,mode,side));
 const cases=mode==='legs'?[[570,15,'Red',.009],[570,15,'Outer',.024],[1458,27,'Apron',.035],[80,4,'Pennant',.025],[56,7,'Plain',.02]]:[[4674,57,'Silk',.014]];
 for(let t=0;t<12;t++){
  sk.bones[2].matrixWorld.makeRotationY(t*.04);
  for(const [i,sign] of [[21,1],[93,-1]])sk.bones[i].matrixWorld.makeTranslation(-sign*.37,t===0?0:-.36+t*.001,.025);
  for(const api of pair){
   api.update();api.field.fill(.2+t*.001);api.lining.fill(.19);
   if(api.hands.length)contact++;
  }
  for(const [n,w,name,gap] of cases){
   const [x,y]=pair.map(api=>{
    const m=garment(n,w,name),p=m.geometry.attributes.position;
    if(mode==='arm')m.matrixWorld.makeTranslation(.06*side,.18,0);
    return [api.fit(m,p,gap),p.array];
   });
   assert.deepStrictEqual(y,x);
   changed+=Number(x[0]);count++;
  }
 }
}
assert(changed>40&&contact>0);
console.log({count,changed,contact});
