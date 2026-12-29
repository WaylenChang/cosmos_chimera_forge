const assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js');
const source=require('node:fs').readFileSync(__dirname+'/silk89.js','utf8');
const make=new Function('THREE','smooth26',source+'\nreturn sleeveBend89;')(
 THREE,(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b));
const V=THREE.Vector3,M=THREE.Matrix4,N=41*57;
function panel(sign,frame){
 const verts=[],weights=[],indices=[];
 for(let f=0;f<2;f++)for(let r=0;r<41;r++)for(let c=0;c<57;c++){
  const spread=Math.sin(Math.PI*r/40);
  const point=new V(.004*c*Math.min(1,r/10),-.009*r,sign*spread*.03+.003*f);
  const blend=(c%3)*.25;
  point.x-=.01*blend;
  verts.push(...point.toArray());weights.push(1-blend,blend,0,0);indices.push(0,1,0,0);
 }
 const attr=(x,k)=>new THREE.Float32BufferAttribute(x,k);
 const geo={attributes:{position:attr(verts,3),skinIndex:attr(indices,4),skinWeight:attr(weights,4)}};
 const bones=[{matrixWorld:frame},{matrixWorld:frame.clone().multiply(new M().makeTranslation(.01,0,0))}];
 const mesh={matrixWorld:new M(),bindMatrix:new M(),bindMatrixInverse:new M(),skeleton:{bones,boneInverses:[new M(),new M()]}};
 return {mesh,geo};
}
function trial(frame){
 const panels=[panel(1,frame),panel(-1,frame)];
 const solve=make(panels),positions=panels.map(p=>p.geo.attributes.position);
 const rest=positions.map(p=>p.array.slice());
 solve();
 const first=positions.map(p=>p.array.slice());
 for(const [j,p] of positions.entries()){
  const shift=i=>new V().fromBufferAttribute(p,i).sub(new V().fromArray(rest[j],3*i));
  assert.ok(shift(27).length()>.005);
  for(let i=0;i<N;i++){
   assert.ok(shift(i).distanceTo(shift(i+N))<1e-7);
   if(i%57>=52||i>=40*57||i%57<=10)assert.equal(shift(i).length(),0);
   if(i<57)assert.ok(new V().fromBufferAttribute(p,i).distanceTo(new V().fromBufferAttribute(positions[0],i))<1e-7);
  }
 }
 positions.forEach((p,i)=>p.array.set(rest[i]));
 solve();
 positions.forEach((p,i)=>assert.deepEqual(p.array,first[i]));
 return first;
}
const base=trial(new M()),turned=trial(new M().makeRotationY(.84).setPosition(1,2,-1));
base.forEach((p,j)=>p.forEach((x,k)=>assert.ok(Math.abs(x-turned[j][k])<1e-7)));
console.log('Crown closure, lining, hem, facing, repeated pose and rigid transform passed');
