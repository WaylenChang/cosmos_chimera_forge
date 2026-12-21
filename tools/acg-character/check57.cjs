const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const crossings=require('./crossings57.cjs');
const tension=require('node:vm').runInNewContext(fs.readFileSync(path.join(__dirname,'tension56.js'),'utf8')+'\ntension56');
const pair=[0,1,2,3,4,5];
const sample=[0,0,0, 1,0,0, 0,1,0, .2,.2,-1, .2,.2,1, .4,.2,1];
assert.equal(crossings(sample,pair).length,1);
sample[11]=.2;
assert.equal(crossings(sample,pair).length,0);
const span=2337*3;
for(const clip of ['idle','walk','run'])for(const style of ['original','alternate']){
 const bytes=fs.readFileSync(path.join(process.argv[2],'chr_'+clip+'-'+style+'.bin'));
 const grid=new Float32Array(bytes.buffer,bytes.byteOffset,bytes.length/4);
 assert.equal(grid.length,span*4*({idle:16,walk:32,run:22})[clip]);
 let peak=0,hits=0,affected=0,total=0;
 const dst=new Float32Array(4*span);
 for(let k=0;k<grid.length;k+=span*2){
  const b=(k-4*span+grid.length)%grid.length,n=(k+4*span)%grid.length,m=(n+4*span)%grid.length;
  for(const u of [0,.25,.5,.75]){
   for(let f=0;f<2;f++){
    const a=dst.subarray(f*span);
    for(let j=0;j<span;j++){
     const i=j+f*span;
     const prev=grid[b+i],x=grid[k+i],y=grid[n+i],next=grid[m+i];
     a[j]=x+.5*u*(y-prev+u*(2*prev-5*x+4*y-next+u*(3*(x-y)+next-prev)));
    }
    tension(grid,a,k+f*span,n+f*span,u,2*span);
   }
   assert(dst.every(Number.isFinite));
   for(const start of [0,40*171])for(let i=start;i<start+171;i++)assert.equal(dst[i],dst[i+span]);
   const count=crossings(dst).length;
   hits+=count;peak=Math.max(peak,count);affected+=Number(count>0);total++;
  }
 }
 console.log(JSON.stringify({clip,style,total,affected,hits,peak}));
 if(hits)process.exitCode=1;
}
