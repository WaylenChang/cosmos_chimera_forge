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
function area(p){
 let sum=0;
 function tri(a,b,c){
  const x=p[b]-p[a],y=p[b+1]-p[a+1],z=p[b+2]-p[a+2],u=p[c]-p[a],v=p[c+1]-p[a+1],w=p[c+2]-p[a+2];
  sum+=Math.sqrt((y*w-z*v)**2+(z*u-x*w)**2+(x*v-y*u)**2);
 }
 for(let f=0;f<2;f++)for(let r=0;r<40;r++)for(let c=0;c<56;c++){
  const i=f*span+r*171+c*3;
  tri(i,i+171,i+3);tri(i+174,i+3,i+171);
 }
 return sum/2;
}
for(const clip of ['run'])for(const style of ['original','alternate']){
 const bytes=fs.readFileSync(path.join(process.argv[2],'chr_'+clip+'-'+style+'.bin'));
 const grid=new Float32Array(bytes.buffer,bytes.byteOffset,bytes.length/4);
 assert.equal(grid.length,span*4*({idle:16,walk:32,run:88})[clip]);
 const rest=fs.readFileSync(path.join(process.argv[2],'../tailor53/final',style+'.bin'));
 const sheet=new Float32Array(rest.buffer,rest.byteOffset,rest.length/4);
 let areaError=0,peak=0,hits=0,affected=0,total=0;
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
   areaError=Math.max(areaError,Math.abs(area(dst)/area(sheet.subarray(k%(span*4)))-1));
   const h=crossings(dst),count=h.length;if(h.length)console.log(k/(2*span),u,count,h[0].map(j=>[Math.floor(j/2337),Math.floor(j%2337/57),j%57].join('/')).join('-'));
   hits+=count;peak=Math.max(peak,count);affected+=Number(count>0);total++;
  }
 }
 console.log(JSON.stringify({clip,style,total,affected,hits,peak,areaError}));
 if(hits||!(areaError<.0025))process.exitCode=1;
}


