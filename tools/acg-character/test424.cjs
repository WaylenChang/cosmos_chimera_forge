// Run the original contact/lining checks on the newly compiled instance.
// The integrated panels and tip mode are inputs at every draw.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const version='424';
const kernelFile='kernels'+version+'/grid'+version+'.wasm';
const text=fs.readFileSync(path.join(__dirname,'test419.cjs'),'utf8');
const src=text.replaceAll('kernels419/grid419.wasm',kernelFile)
              .replace('419 layout guards',version+' layout guards')
              .replace("Function('require','__dirname',code)","Function('require','__dirname',code.replace('k.silk419(init,0,0,sign);','for(let f=0;f<2;f++)for(let j=0;j<16;j++){const i=3*(n*f+57*j);q.set(pattern.slice(i,i+3).map(x=>x+0),3*(57+16*f+j))}k.silk419(init,0,0,sign,1);'))");
assert(src!==text);
Function('require','__dirname',src)(require,__dirname);

const file=path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/',kernelFile);
const k=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(file)),{env:{angle:Math.atan2}}).exports;
const map=(id,n)=>new Float64Array(k.memory.buffer,k.ptr415(id),n);
const n=41*57;
const live=map(5,6*n),rest=map(6,6*n),arm=map(7,9);
arm.set([.14,1.32,0,.325,1.32,0,.515,1.32,0]);
for(let f=0;f<2;f++)for(let i=0;i<n;i++){
 const angle=Math.PI*Math.floor(i/57)/40,c=i%57;
 rest.set([.16+.0046*c,1.32+(.075+.0017*c)*Math.cos(angle),(f?-1:1)*.069*Math.sin(angle)],3*(n*f+i));
}
function advance(init,bend=0,tilt=0){
 for(let f=0;f<2;f++){
  for(let r=7;r<41;r++)for(let c=0;c<57;c++){
   const k=3*(n*f+r*57+c);
   live[k]=rest[k];live[k+1]=rest[k+1];
   live[k+2]=rest[k+2]+bend*Math.sin(Math.PI*(r-7)/33)*c/56;
  }
  live.set([0,-Math.cos(tilt),Math.sin(tilt)],3*n*f);
 }
 for(let f=0;f<2;f++)for(let j=0;j<16;j++){
  const i=3*(n*f+57*j);
  live.set(rest.slice(i,i+3).map(x=>x+0),3*(57+16*f+j));
 }
 k.silk419(init,0,0,1,.95);
 for(let f=0;f<2;f++)for(let j=0;j<16;j++){
  const i=3*(n*f+57*j);
  assert.deepEqual(live.slice(i,i+3),rest.slice(i,i+3).map(x=>x+0));
 }
 assert(live.every(Number.isFinite));
 for(const row of [0,40])assert.deepEqual(live.slice(171*row,171*(row+1)),live.slice(3*n+171*row,3*n+171*(row+1)));
 return live.slice();
}
const control=advance(1);
assert.notDeepEqual(advance(0,.085),control,'Lost interior curvature at fixed seam');
assert.notDeepEqual(advance(0,0,.8),control,'Lost inertial tip');
assert.deepEqual(advance(0),control,'Previous display leaked into the current step');
console.log('Independent interior curvature, tip response and identical redraw passed');

// A reset can follow many moving steps on the same already-mounted mesh.
// It must recover the supported 419 shape without changing cut or pins.
const oldFile=path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/kernels419/grid419.wasm');
const controlKernel=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(oldFile)),{env:{angle:Math.atan2}}).exports;
function skirtFit(kernel,kneeHeight){
 const w=15,n=w*19;
 const field=(id,count,T=Float64Array)=>new T(kernel.memory.buffer,kernel.ptr415(id),count);
 const p=field(0,6*n,Float32Array),skin=field(1,22*n,Float32Array);
 const hips=field(8,12),matrix=field(2,16);
 for(let i=0;i<4;i++)matrix[5*i]=1;
 for(let i=0;i<2*n;i++){
  const row=Math.floor(i%n/w);
  const v=[.096+(i%w-7)*.003,1.055-.014*row,.127+(i<n?0:-.002)];
  p.set(v,i*3);
  skin[11*i+4]=1;
  skin.set(v,11*i+8);
 }
 const cut=p.slice();
 return (init,fit)=>{
  hips.set([.096,.873,0,.096,kneeHeight,.35,-.096,.873,0,-.096,.49,.01]);
  p.set(cut);
  for(let i=0;i<2*n;i++)p[3*i]+=.002*Math.floor(i%n/w);
  kernel.waist419(0,n,w,.012,init,1/30,fit);
  assert.deepEqual(p.slice(0,3*w),cut.slice(0,3*w));
  assert(p.every(Number.isFinite));
  return p.slice();
 };
}
const loaded=skirtFit(k,.945);
assert.deepEqual(loaded(1,1),loaded(0,0),'Fully loaded fabric slid into its support');
const priorFit=skirtFit(controlKernel,.65),currentFit=skirtFit(k,.65);
const supported=priorFit(1,1);
assert.deepEqual(currentFit(1,1),supported);
const slip=currentFit(0,0);
assert.notDeepEqual(slip,supported,'Free tangent response lost');
assert.deepEqual(currentFit(0,1),supported,'Reset leaked a prior sliding offset');
assert.deepEqual(currentFit(0,0),slip,'Failed to release a previously supported panel');
console.log('Re-fitted pleat and subsequent tangential release passed');
