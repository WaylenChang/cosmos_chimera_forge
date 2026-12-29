// One Wasm instance per independently moving garment, as in the mounted room.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const base=path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting');
const bytes=fs.readFileSync(path.join(base,'kernels416/grid416.wasm'));
const program=new WebAssembly.Module(bytes);
function owner(){
 const k=new WebAssembly.Instance(program,{env:{angle:Math.atan2}}).exports;
 return {k,map:(id,n,T=Float64Array)=>new T(k.memory.buffer,k.ptr415(id),n)};
}

function skirt(){
 const {k,map}=owner(),w=15,n=19*w;
 const p=map(0,6*n,Float32Array),skin=map(1,22*n,Float32Array);
 const hips=map(8,12),m=map(2,16);
 assert.throws(()=>k.waist416(0,n,w,.012,1),WebAssembly.RuntimeError);
 for(const args of [[0,3000,15],[-1,n,15],[0,128,64],[41900,n,15],[0,n,0],[0,n,4]]){
  assert.throws(()=>k.waist416(...args,.012,1),WebAssembly.RuntimeError);
 }
 for(let i=0;i<4;i++)m[5*i]=1;
 for(let i=0;i<2*n;i++){
  const v=[.096+(i%w-7)*.003,1.055-.014*Math.floor(i%n/w),.127+(i<n?0:-.002)];
  p.set(v,i*3);skin[11*i+4]=1;skin.set(v,11*i+8);
 }
 const rest=p.slice();
 function pose(y,z,init){
  hips.set([.096,.873,0,.096,y,z,-.096,.873,0,-.096,.49,.01]);
  p.set(rest);
  k.waist416(0,n,w,.012,init);
  assert(p.every(Number.isFinite));
  assert.deepEqual(p.slice(0,w*3),rest.slice(0,w*3));
  for(let i=0;i<n*3;i+=3){
   const gap=Math.hypot(...[0,1,2].map(a=>p[i+a]-p[i+a+n*3]));
   assert(Math.abs(gap-.002)<2e-7);
  }
  return p.slice();
 }
 const free=pose(.49,.01,1),raised=pose(1.005,.35,0);
 assert(raised[3*(n-7)+1]-free[3*(n-7)+1]>.12);
 assert.deepEqual(pose(.49,.01,0),free);
}
function sleeve(sign){
 const {k,map}=owner(),n=41*57;
 const q=map(5,6*n),pattern=map(6,6*n),joints=map(7,9);
 for(let f=0;f<2;f++)for(let i=0;i<n;i++){
  const a=Math.PI*Math.floor(i/57)/40,c=i%57;
  pattern.set([sign*(.16+.0046*c),1.32+(.075+.0014*c)*Math.cos(a),
               (f?-1:1)*.069*Math.sin(a)],3*(f*n+i));
 }
 const solve=(r,init)=>{
  joints.set([sign*.14,1.32,0,sign*.325,1.32,0,sign*(.325+.19*Math.cos(r)),1.32+.19*Math.sin(r),0]);
  q.set(pattern);
  k.silk416(init,0,0,sign);
  assert(q.every(Number.isFinite));
  for(const i of [0,n-57])assert.deepEqual(q.slice(3*i,3*(i+57)),q.slice(3*(n+i),3*(n+i+57)));
  return q.slice();
 };
 const first=solve(.15,1);
 for(const r of [0,.000001,.6,1.4,2.2,2.6])assert.notDeepEqual(solve(r,0),first);
 assert.deepEqual(solve(.15,0),first);
}
function materials(){
 let calls=0;
 const source=fs.readFileSync(path.join(__dirname,'style416.js'),'utf8');
 const apply=Function('CharacterStyle05','selectedSubject',source+'\nreturn style416;')({apply:()=>calls++},'amemori');
 const m={isMesh:true,geometry:{attributes:{}},material:{name:'Silk',version:0}};
 apply(m);apply(m);assert.equal(calls,1);
 m.material.version++;apply(m);
 m.geometry={attributes:{}};apply(m);
 m.material={...m.material};apply(m);
 m.parent={name:'Trim'};apply(m);
 m.name='Other';apply(m);
 assert.equal(calls,6);
}
skirt();sleeve(1);sleeve(-1);materials();
console.log('416 layout guards, waist pins, lining, thigh lift, release, both sleeve seams, bend, reset and material invalidation passed');
