const assert=require('node:assert/strict'),fs=require('node:fs');
const T=require('../../vendor/three.min.js'),V=T.Vector3;
const version=process.argv[2]||'115';const code=Number(version)>=118?require('child_process').execFileSync('python',['-B','-c','from fold118 import solver;print(solver('+Number(version)+'))'],{cwd:__dirname,encoding:'utf8'}):fs.readFileSync(__dirname+'/finish'+version+'.js','utf8');
const {pleats115,finish115}=new Function('THREE','smooth26',code+'\nreturn {pleats115,finish115}')(T,(a,b,x)=>T.MathUtils.smoothstep(x,a,b));
const W=57,N=W*41;
const I=new T.Matrix4();
function test(yaw,z,load=0){
 const frame=new T.Matrix4().makeRotationY(yaw).setPosition(.6,0,-1),back=frame.clone().invert();
 const pleat={visible:true,userData:{name:'Knife pleat'},skeleton:{bones:[{name:'Hips',matrixWorld:frame}],boneInverses:[I]},matrixWorld:frame,geometry:{attributes:{position:new T.Float64BufferAttribute([.2,.9,.16],3)}},boneTransform:(i,p)=>p};
 const skirt=pleats115({meshes:[{mesh:pleat}]});
 skirt.update();
 const silk=[],panels=[];
 for(const s of [1,-1]){
  const raw=[],p=[],base=[];
  for(let i=0;i<N*2;i++){
   const r=Math.floor(i%N/W),c=i%W;
   raw.push(.2+.004*(c-40),1.2-r*.01,z+s*(.01*Math.sin(Math.PI*r/40)-(i>=N?.001:0)));
   if(i<N){p.push(new V());base.push(new V())}
  }
  const rest=new T.Float64BufferAttribute(raw,3),position=rest.clone();
  silk.push({source:{attributes:{position:rest}}});
  if(load)for(let j=0;j<2*N;j++){
   const r=Math.floor(j%N/W);
   if(r>10)position.setY(j,1.1-.003*(r-10));
  }
  const refs=Array(2*N).fill({m:frame,inv:new T.Matrix3().setFromMatrix4(back)});
  panels.push({p,base,refs,position,initial:position.clone(),path:Array.from({length:W},()=>new V()),read(){
   for(let i=0;i<N;i++)base[i].copy(p[i].fromBufferAttribute(position,i).applyMatrix4(frame));
  }});
 }
 const solve=finish115(silk,panels);
 solve(skirt,{drop:v=>v.set(load,-.35,0).transformDirection(frame)});
 const points=[];
 for(const [i,panel] of panels.entries()){
  const read=j=>new V().fromBufferAttribute(panel.position,j);
  for(let j=0;j<N;j++){
   const x=read(j),orig=new V().fromBufferAttribute(panel.initial,j);
   if(j<11*W||j%W<=14)assert.ok(x.distanceTo(orig)<1e-10);
   if(j>=40*W)assert.ok(x.distanceTo(new V().fromBufferAttribute(panels[0].position,j))<1e-9);
   assert.ok(Math.abs(x.distanceTo(read(j+N))-.001)<1e-9);
   if(z>.2&&!load)assert.ok(x.distanceTo(orig)<1e-9);
   points.push(x);
  }
  if(z<.2)assert.ok(read(N-1).z>z+.01);
 }
 return points;
}
test(0,.62);
const a=test(0,.1),b=test(.93,.1);
a.forEach((v,i)=>assert.ok(v.distanceTo(b[i])<1e-8));
if(Number(version)>=117){
 const right=test(0,.62,.04),left=test(0,.62,-.04);
 assert.ok(right[N-1].y<.9&&left[N-1].y<.9);
 assert.ok(right[N-1].x>left[N-1].x+.02);
}
console.log('Clearance, unloaded shape, support, seam, lining and yaw passed');
